#![no_std]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    core::arch::wasm32::unreachable()
}

#[cfg(target_feature = "simd128")]
use core::arch::wasm32::*;

type Pixel = [u8; 4];
type Gradient = [f32; 2];
// 只有一个 Worker 串行访问。工作区从模块初始内存之后开始，不覆盖栈或静态数据。
// 对齐时一个像素占 20 字节，分别为原地转换的灰度和两张梯度图。
// 差分阶段复用工作区，每像素存两份 RGBA 和一个 f32。
static mut START: usize = 0;
static mut CAPACITY: usize = 0;
const ALIGN_LIMIT: usize = 640;
const DIFF_LIMIT: usize = 192;

#[no_mangle]
pub extern "C" fn align_limit() -> usize {
    ALIGN_LIMIT
}

#[no_mangle]
pub extern "C" fn diff_limit() -> usize {
    DIFF_LIMIT
}

const PAGE: usize = 65536;

#[no_mangle]
pub unsafe fn reserve(n: usize, align: bool) -> usize {
    use core::arch::wasm32::{memory_grow, memory_size};
    assert!(
        n > 0
            && n <= if align {
                ALIGN_LIMIT * ALIGN_LIMIT
            } else {
                DIFF_LIMIT * DIFF_LIMIT
            }
    );
    let current = memory_size::<0>();
    if START == 0 {
        START = current * PAGE;
    }
    let need = n * if align { 20 } else { 12 };
    let end = (START + need).div_ceil(PAGE);
    if end > current && memory_grow::<0>(end - current) == usize::MAX {
        return 0;
    }
    CAPACITY = end * PAGE - START;
    START
}

unsafe fn gradient(n: usize, slot: usize) -> *mut Gradient {
    assert!(n <= ALIGN_LIMIT * ALIGN_LIMIT && slot < 2 && n * 20 <= CAPACITY);
    (START + n * (4 + 8 * slot)) as *mut Gradient
}

#[no_mangle]
pub unsafe fn edge(w: usize, h: usize, slot: usize) {
    assert!(w <= ALIGN_LIMIT && h <= ALIGN_LIMIT && w > 2 && h > 2);
    let n = w * h;
    let target = gradient(n, slot);
    // 每次先读完 4 字节 RGBA 再写回 4 字节灰度，不保留重叠的引用。
    grayscale(w, h);
    let gray = core::slice::from_raw_parts(START as *const f32, n);
    let dst = core::slice::from_raw_parts_mut(target, n);
    dst[..w].fill([0.; 2]);
    dst[n - w..].fill([0.; 2]);
    for y in 1..h - 1 {
        let row = y * w;
        dst[row] = [0.; 2];
        dst[row + w - 1] = [0.; 2];
        let mut i = row + 1;
        #[cfg(target_feature = "simd128")]
        while i + 4 <= row + w - 1 {
            let load = |j: usize| v128_load(gray.as_ptr().add(j).cast());
            let x = f32x4_sub(load(i + 1), load(i - 1));
            let y = f32x4_sub(load(i + w), load(i - w));
            v128_store(
                dst.as_mut_ptr().add(i).cast(),
                i32x4_shuffle::<0, 4, 1, 5>(x, y),
            );
            v128_store(
                dst.as_mut_ptr().add(i + 2).cast(),
                i32x4_shuffle::<2, 6, 3, 7>(x, y),
            );
            i += 4;
        }
        while i < row + w - 1 {
            dst[i] = [gray[i + 1] - gray[i - 1], gray[i + w] - gray[i - w]];
            i += 1;
        }
    }
}

#[cfg(target_feature = "simd128")]
fn sum(v: v128) -> f64 {
    f64x2_extract_lane::<0>(v) + f64x2_extract_lane::<1>(v)
}
#[cfg(not(target_feature = "simd128"))]
fn sum(v: f64) -> f64 {
    v
}

#[no_mangle]
pub unsafe fn dot(w: i32, h: i32, m: i32, st: i32, slot: usize, dx: i32, dy: i32) -> f64 {
    assert!(
        (1..=ALIGN_LIMIT as i32).contains(&w)
            && (1..=ALIGN_LIMIT as i32).contains(&h)
            && (1..=30).contains(&m)
            && (1..=5).contains(&st)
            && dx.unsigned_abs() < ALIGN_LIMIT as u32
            && dy.unsigned_abs() < ALIGN_LIMIT as u32
    );
    let a = gradient((w * h) as usize, 0);
    let b = gradient((w * h) as usize, slot);
    #[cfg(target_feature = "simd128")]
    let zero = f64x2_splat(0.);
    #[cfg(not(target_feature = "simd128"))]
    let zero = 0f64;
    let (mut ab, mut aa, mut bb) = (zero, zero, zero);
    let mut y = m + dy.max(0);
    while y < h - m + dy.min(0) {
        let mut x = m + dx.max(0) + (y / st & 1);
        while x < w - m + dx.min(0) {
            // 取交集后，两图的坐标都在有效区域内。
            let p = a.add((y * w + x) as usize);
            let q = b.add(((y - dy) * w + x - dx) as usize);
            #[cfg(target_feature = "simd128")]
            {
                let u = f64x2_promote_low_f32x4(v128_load64_zero(p.cast()));
                let v = f64x2_promote_low_f32x4(v128_load64_zero(q.cast()));
                ab = f64x2_add(ab, f64x2_mul(u, v));
                aa = f64x2_add(aa, f64x2_mul(u, u));
                bb = f64x2_add(bb, f64x2_mul(v, v));
            }
            #[cfg(not(target_feature = "simd128"))]
            {
                let [u, v] = (*p).map(f64::from);
                let [s, t] = (*q).map(f64::from);
                ab += u * s + v * t;
                aa += u * u + v * v;
                bb += s * s + t * t;
            }
            x += st;
        }
        y += st;
    }
    sum(ab) / sqrt(sum(aa) * sum(bb) + 1e-6)
}

// 颜色偏移是整数，用直方图取与站内相同的上中位数。
#[no_mangle]
pub unsafe fn diff(w: usize, h: usize) -> *const f32 {
    assert!(w > 0 && h > 0 && w <= DIFF_LIMIT && h <= DIFF_LIMIT);
    let n = w * h;
    assert!(12 * n <= CAPACITY);
    let a = core::slice::from_raw_parts(START as *const Pixel, n);
    let b = core::slice::from_raw_parts((START + 4 * n) as *const Pixel, n);
    let values = core::slice::from_raw_parts_mut((START + 8 * n) as *mut f32, n);
    let mut hist = [[0usize; 511]; 3];
    for (p, q) in a.iter().zip(b) {
        for c in 0..3 {
            hist[c][255 + q[c] as usize - p[c] as usize] += 1;
        }
    }
    let offsets = hist.map(|bins| {
        let mut total = 0;
        bins.iter()
            .position(|v| {
                total += v;
                total > n / 2
            })
            .unwrap() as i32
            - 255
    });
    let distance = |p: Pixel, q: Pixel| {
        let d = |c: usize| (q[c] as i32 - p[c] as i32 - offsets[c]).abs() as f64;
        0.3 * d(0) + 0.5 * d(1) + 0.2 * d(2)
    };
    for y in 0..h {
        for x in 0..w {
            let i = y * w + x;
            let (mut f, mut g) = (1e9f64, 1e9f64);
            for v in y.saturating_sub(1)..(y + 2).min(h) {
                for u in x.saturating_sub(1)..(x + 2).min(w) {
                    let j = v * w + u;
                    let p = distance(a[i], b[j]);
                    let q = distance(a[j], b[i]);
                    if p < f {
                        f = p
                    }
                    if q < g {
                        g = q
                    }
                }
            }
            values[i] = f.max(g) as f32;
        }
    }
    values.as_ptr()
}
extern "C" {
    fn sqrt(x: f64) -> f64;
}

// 将本轮候选图的灰度保留在输入区。每个比例仅需要三行插值结果。
#[no_mangle]
pub unsafe fn grayscale(w: usize, h: usize) {
    assert!(w <= ALIGN_LIMIT && h <= ALIGN_LIMIT && w > 2 && h > 2 && w * h * 20 <= CAPACITY);
    for i in 0..w * h {
        let p = (START as *const Pixel).add(i).read();
        let v = 0.3 * p[0] as f64 + 0.59 * p[1] as f64 + 0.11 * p[2] as f64;
        (START as *mut f32).add(i).write(v as f32);
    }
}

#[no_mangle]
pub unsafe fn scaled_edge(w: usize, h: usize, scale: f64) {
    assert!(
        w <= ALIGN_LIMIT && h <= ALIGN_LIMIT && w > 2 && h > 2 && (0.75..=1.25).contains(&scale)
    );
    let dst = core::slice::from_raw_parts_mut(gradient(w * h, 1), w * h);
    let src = core::slice::from_raw_parts(START as *const f32, w * h);
    let axis = |i: usize, len: usize| {
        let t = ((i as f64 + 0.5) - len as f64 * 0.5) / scale + (len as f64 - 1.) * 0.5;
        let x = t.max(0.).min((len - 1) as f64);
        (
            x as usize,
            (x - x as usize as f64) as f32,
            t >= -0.5 && t < len as f64 - 0.5,
        )
    };
    let mut cols = [(0, 0f32, false); ALIGN_LIMIT];
    for (x, c) in cols[..w].iter_mut().enumerate() {
        *c = axis(x, w)
    }
    let mut lines = [[0f32; ALIGN_LIMIT]; 3];
    dst[..w].fill([0.; 2]);
    dst[(h - 1) * w..].fill([0.; 2]);
    for y in 0..h {
        let (j, dy, ok) = axis(y, h);
        let a = &src[j * w..(j + 1) * w];
        let k = (j + 1).min(h - 1);
        let b = &src[k * w..(k + 1) * w];
        for x in 0..w {
            let (i, dx, inside) = cols[x];
            let ii = (i + 1).min(w - 1);
            lines[y % 3][x] = if inside && ok {
                let top = a[i] + (a[ii] - a[i]) * dx;
                let bot = b[i] + (b[ii] - b[i]) * dx;
                top + (bot - top) * dy
            } else {
                128.
            };
        }
        if y < 2 {
            continue;
        }
        let (p, q, r) = (&lines[(y - 2) % 3], &lines[(y - 1) % 3], &lines[y % 3]);
        let row = &mut dst[(y - 1) * w..y * w];
        row[0] = [0.; 2];
        row[w - 1] = [0.; 2];
        for x in 1..w - 1 {
            row[x] = [q[x + 1] - q[x - 1], r[x] - p[x]];
        }
    }
}
