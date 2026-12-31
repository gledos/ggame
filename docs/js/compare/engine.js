// 每次调用独占一个 WASM 实例。尺寸和索引限制在分配前检查。
function checkSize(wasm, w, h, align) {
  const max = align ? wasm.align_limit() : wasm.diff_limit();
  const min = align ? 3 : 1;
  if (!Number.isInteger(w) || !Number.isInteger(h) || Math.min(w, h) < min || Math.max(w, h) > max || (!align && w * h > 65536))
    throw RangeError("内核尺寸越界 " + w + "×" + h + "，长边上限 " + max);
}
function rustAlign(wasm, A, B) {
  const range = (a, b, n) => Array.from({ length: n }, (_, i) => a + ((b - a) * i) / (n - 1));
  const fit = (N, scales, r, at, st) => {
    const k = N / Math.max(A.width, A.height),
      W = Math.round(A.width * k),
      H = Math.round(A.height * k),
      m = Math.ceil(N / 24);
    checkSize(wasm, W, H, true);
    if (st < 1 || st > 5 || m < 1 || m > 30 || scales.some((s) => !(s >= 0.75 && s <= 1.25))) throw RangeError("对齐搜索参数超出内核范围");
    const cv = new OffscreenCanvas(W, H);
    const c = cv.getContext("2d", { willReadFrequently: true });

    const ptr = wasm.reserve(W * H, 1);
    if (!ptr) throw Error("对齐内存不足");
    const input = new Uint8Array(wasm.memory.buffer, ptr, W * H * 4);
    // 每轮只读两次画布，后续缩放从第二张图的灰度工作区取样。
    c.imageSmoothingQuality = "high";
    for (const img of [A, B]) {
      c.fillStyle = "#808080";
      c.fillRect(0, 0, W, H);
      c.drawImage(img, 0, 0, W, H);
      input.set(c.getImageData(0, 0, W, H).data);
      if (img === A) wasm.edge(W, H, 0);
      else wasm.grayscale(W, H);
    }
    const candidate = (s) => {
      wasm.scaled_edge(W, H, s);
      return 1;
    };
    const corr = (b, x, y) => wasm.dot(W, H, m, st, b, x, y);
    const X = Math.round(at.dx * W),
      Y = Math.round(at.dy * H);
    let best = { score: -1 };
    if (Math.max(Math.abs(X), Math.abs(Y)) + r + 1 >= wasm.align_limit()) throw RangeError("位移超出内核范围");
    // 候选梯度会被覆盖，每轮先保留最佳位置的四邻分数。
    for (const s of scales) {
      const b = candidate(s);
      for (let dy = Y - r; dy <= Y + r; dy++)
        for (let dx = X - r; dx <= X + r; dx++) {
          const v = corr(b, dx, dy);
          if (v > best.score) best = { score: v, s, x: dx, y: dy, b };
        }
      if (best.s === s) {
        const { x, y } = best;
        best.left = corr(b, x - 1, y);
        best.right = corr(b, x + 1, y);
        best.up = corr(b, x, y - 1);
        best.down = corr(b, x, y + 1);
      }
    }
    // 用左右、上下相邻两点的分数估出不足一个像素的部分
    const sub = (l, o, h) => {
        const q = l - 2 * o + h;
        return q < 0 ? Math.max(-0.5, Math.min(0.5, (l - h) / (2 * q))) : 0;
      },
      { x, y, score } = best;
    return {
      score,
      s: best.s,
      dx: (x + sub(best.left, score, best.right)) / W,
      dy: (y + sub(best.up, score, best.down)) / H,
      base: at.base ?? corr(candidate(1), 0, 0),
    };
  };
  const rough = fit(72, range(0.86, 1.16, 16), 10, { dx: 0, dy: 0 }, 2);
  if (rough.score < 0.6 || rough.score - rough.base < 0.015)
    return { ...rough, s: 1, dx: 0, dy: 0, score: Math.max(rough.score, rough.base) };
  let r = rough;
  r = fit(220, range(r.s - 0.015, r.s + 0.015, 7), 3, r, 2);
  r = fit(640, range(r.s - 0.004, r.s + 0.004, 9), 3, r, 5);
  return { ...r, score: rough.score, base: rough.base };
}

// 找出两张图差得多的地方，最多三块，变化最多的在前；位置都是占宽、高的比例。
// qa、qb 是各自要比的那块（左、上、右、下，占宽高的比例）。
function rustDiff(wasm, A, B, qa, qb, manual) {
  const w0 = A.width * (qa[2] - qa[0]),
    h0 = A.height * (qa[3] - qa[1]),
    k = Math.min(1, 192 / Math.max(w0, h0)),
    W = Math.max(8, Math.round(w0 * k)),
    H = Math.max(8, Math.round(h0 * k)),
    n = W * H;
  checkSize(wasm, W, H, false);
  const read = (img, q) => {
    const cv = new OffscreenCanvas(W, H),
      c = cv.getContext("2d", { willReadFrequently: true });
    c.fillStyle = "#808080";
    c.fillRect(0, 0, W, H);
    c.imageSmoothingQuality = "high";
    c.drawImage(img, img.width * q[0], img.height * q[1], img.width * (q[2] - q[0]), img.height * (q[3] - q[1]), 0, 0, W, H);
    return c.getImageData(0, 0, W, H).data;
  };
  const a = read(A, qa),
    b = read(B, qb);

  const style = (r) => ({ ...r, colors: [colorFor(a, r), colorFor(b, r)] });
  if (manual?.length)
    return manual.map((box) => {
      const points = [];
      for (let y = Math.floor(box.y0 * H); y < Math.ceil(box.y1 * H); y++)
        for (let x = Math.floor(box.x0 * W); x < Math.ceil(box.x1 * W); x++) points.push(y * W + x);
      const { colors } = style({ ...box, points });
      return { ...box, colors };
    });
  const ptr = wasm.reserve(n, 0);
  if (!ptr) throw Error("差分内存不足");
  new Uint8Array(wasm.memory.buffer, ptr, a.length).set(a);
  new Uint8Array(wasm.memory.buffer, ptr + a.length, b.length).set(b);
  const d = new Float32Array(wasm.memory.buffer, wasm.diff(W, H), n);
  return regions(d, a, b, W, H).map(style);
}

function regions(d, a, b, W, H) {
  const n = d.length;
  const T = selectChanges(d, a, b, W, H);
  const R = Math.max(2, Math.round(Math.max(W, H) / 40)),
    on = new Uint8Array(n);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (d[y * W + x] > T)
        for (let v = Math.max(0, y - R); v <= Math.min(H - 1, y + R); v++)
          on.fill(1, v * W + Math.max(0, x - R), v * W + Math.min(W - 1, x + R) + 1);
  const out = [];
  for (let i = 0; i < n; i++) {
    if (!on[i]) continue;
    const r = {
        x0: W,
        y0: H,
        x1: 0,
        y1: 0,
        points: [],
        sum: 0,
        num: 0,
        px: new Float32Array(W),
        py: new Float32Array(H),
      },
      st = [i];
    on[i] = 0;
    while (st.length) {
      const j = st.pop(),
        x = j % W,
        y = (j / W) | 0;
      if (d[j] > T) {
        r.points.push(j);
        r.sum += d[j];
        r.num++;
        r.px[x] += d[j];
        r.py[y] += d[j];
        if (x < r.x0) r.x0 = x;
        if (x > r.x1) r.x1 = x;
        if (y < r.y0) r.y0 = y;
        if (y > r.y1) r.y1 = y;
      }
      if (x && on[j - 1]) ((on[j - 1] = 0), st.push(j - 1));
      if (x < W - 1 && on[j + 1]) ((on[j + 1] = 0), st.push(j + 1));
      if (y && on[j - W]) ((on[j - W] = 0), st.push(j - W));
      if (y < H - 1 && on[j + W]) ((on[j + W] = 0), st.push(j + W));
    }
    // 贴着边的细条是没对齐、没裁净的边，不算
    const thin = (lo, hi, L) => hi - lo < L * 0.03 && (lo < 3 || hi > L - 4);
    if (r.num > 3 && !thin(r.x0, r.x1, W) && !thin(r.y0, r.y1, H)) out.push(r);
  }
  // 零星的点会把框撑大：横、竖各去掉两头 4% 的变化量。cx 是变化量的中点
  const at = (p, sum, q) => {
    let t = 0,
      i = 0;
    while (i < p.length - 1 && (t += p[i]) < sum * q) i++;
    return i;
  };
  for (const r of out) r.top = rankRegion(r, W, H);
  out.sort((p, q) => q.top - p.top);
  const top = out.filter((r, i) => i < 3 && r.top > out[0].top * 0.25);
  return top.map((r) => ({
    points: Uint16Array.from(r.points),
    W,
    H,
    x0: at(r.px, r.sum, 0.04) / W,
    x1: (at(r.px, r.sum, 0.96) + 1) / W,
    y0: at(r.py, r.sum, 0.04) / H,
    y1: (at(r.py, r.sum, 0.96) + 1) / H,
    cx: (at(r.px, r.sum, 0.5) + 0.5) / W,
  }));
}

// 在亮度变化占主导的画面，文字和框线可能比小块改色更突出。
// 取局部平均色度差，抑制单像素错位。色度只作补充，不丢失黑白图的亮度信息。
function selectChanges(d, a, b, W, H) {
  const n = d.length,
    core = [],
    chroma = new Float32Array(n);
  for (let y = 1; y < H - 1; y++)
    for (let x = 1; x < W - 1; x++) {
      const i = y * W + x;
      let u = 0,
        v = 0;
      for (let j = i - W; j <= i + W; j += W)
        for (let k = (j - 1) * 4; k <= (j + 1) * 4; k += 4) {
          const g = a[k + 1] - b[k + 1];
          u += a[k] - b[k] - g;
          v += a[k + 2] - b[k + 2] - g;
        }
      chroma[i] = Math.hypot(u, v) / 9;
      if (x > W * 0.12 && x < W * 0.88 && y > H * 0.14 && y < H * 0.86) core.push(d[i]);
    }
  const values = Float32Array.from(core).sort();
  const q = (p) => values[Math.floor(values.length * p)];
  const floor = Math.max(14, q(0.5) * 3 + 6, q(0.995) * 0.4);
  // 大面积高反差替图、纯色像素画保留整片变化。
  if (q(0.95) > 100 || q(0.5) === 0) return floor;
  const noisy = q(0.95) > floor * 0.75 || q(0.995) < 40;
  for (let i = 0; i < n; i++) {
    const x = ((i % W) + 0.5) / W,
      y = (Math.floor(i / W) + 0.5) / H;
    const rim = x < 0.1 || x > 0.9 || y < 0.12 || y > 0.88;
    const change = Math.min(d[i] * 1.7, chroma[i]);
    d[i] = Math.max(d[i] * (noisy ? 0.66 : 1), change * 1.15) * (rim ? 0.52 : 1);
  }
  return Math.max(floor, noisy ? q(0.98) * 1.14 : 0);
}

function rankRegion(r, W, H) {
  const w = r.x1 - r.x0 + 1,
    h = r.y1 - r.y0 + 1;
  const x = (r.x0 + r.x1 + 1) / 2 / W,
    y = (r.y0 + r.y1 + 1) / 2 / H;
  const edge = x < 0.12 || x > 0.88 || y < 0.14 || y > 0.86;
  const strip = w > h * 4 || h > w * 5;
  const density = r.num / (w * h);
  // 疏散文字、长线和底部横条只有在没有其它可信候选时才可能胜出。
  if ((edge && strip) || density < 0.04 || w * h > W * H * 0.68) return 0;
  return r.sum * Math.sqrt(density) * (edge ? 0.05 : 1) * (strip ? 0.12 : 1) * (y > 0.73 && w > W * 0.28 ? 0.12 : 1);
}

// 在差分使用的两张缩略图上选色，主线程不读跨域像素。
function colorFor(rgba, r) {
  const linear = (x) => (x <= 10 ? x / 3294.6 : ((x / 255 + 0.055) / 1.055) ** 2.4);
  const lum = (r, g, b) => 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b);
  // Expressive 主色、第三色的亮暗色阶。混合底色用反向明度的外描边。
  const colors = [0xd0bcfe, 0xcff991, 0xe9ddff, 0x37265d, 0x213600, 0x4d3d75, 0x324f00].map((x) => [x >> 16, (x >> 8) & 255, x & 255]);
  const samples = [];
  const step = Math.max(1, Math.floor(r.points.length / 512));
  for (let j = 0; j < r.points.length; j += step) {
    const i = r.points[j] * 4,
      a = rgba[i],
      b = rgba[i + 1],
      d = rgba[i + 2];
    samples.push([a, b, d, lum(a, b, d)]);
  }
  let max = -1,
    best;
  for (const [a, b, d] of colors) {
    const l = lum(a, b, d);
    let total = 0;
    for (const [x, y, z, v] of samples) {
      const contrast = (0.05 + Math.max(l, v)) / (0.05 + Math.min(l, v));
      const hue = Math.hypot(a - b - (x - y), d - b - (z - y));
      total += Math.min(6, contrast) + Math.min(1.6, hue / 95);
    }
    if (total > max) {
      max = total;
      best = { ink: "rgb(" + [a, b, d].join(",") + ")", rim: l > 0.4 ? "#100c1b" : "#f0ffd5" };
    }
  }
  return best;
}

async function loadKernel(name) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 3500);
  try {
    const r = await fetch(name, { signal: controller.signal });
    if (!r.ok) throw Error(name + " HTTP " + r.status);
    const module = await WebAssembly.compile(await r.arrayBuffer());
    const exports = new Set(WebAssembly.Module.exports(module).map((e) => e.name));
    for (const key of ["memory", "reserve", "align_limit", "diff_limit", "edge", "grayscale", "scaled_edge", "dot", "diff"]) {
      if (!exports.has(key)) throw Error(name + " 缺失接口 " + key);
    }
    return () => new WebAssembly.Instance(module, { env: { sqrt: Math.sqrt } }).exports;
  } finally {
    clearTimeout(timeout);
  }
}
