// 找出两张图的位置差。取边缘（不看颜色），逐个试缩放和平移，挑最吻合的；由粗到细三轮：
//   72 像素：范围大，几千种摆法全试；220 像素：在上一轮附近细调；640 像素：再细调，并估到不足一个像素。
// 纯画布计算，不用外部库。返回第二张要缩放 s、平移 dx、dy（占宽、高的比例），score 是吻合度，base 是不动时的吻合度。
self.ggAlign = (A, B, levels = 3) => {
  const range = (a, b, n) => Array.from({ length: n }, (_, i) => a + (b - a) * i / (n - 1));
  const fit = (N, scales, r, at, st) => {
    const k = N / Math.max(A.width, A.height), W = Math.round(A.width * k), H = Math.round(A.height * k), m = Math.ceil(N / 24);
    const cv = self.document ? Object.assign(document.createElement("canvas"), { width: W, height: H }) : new OffscreenCanvas(W, H);
    const c = cv.getContext("2d", { willReadFrequently: true });
    const edge = (img, s) => {
      c.fillStyle = "#808080"; c.fillRect(0, 0, W, H); c.imageSmoothingQuality = "high";
      c.drawImage(img, (W - W * s) / 2, (H - H * s) / 2, W * s, H * s);
      const d = c.getImageData(0, 0, W, H).data, g = new Float32Array(W * H), e = new Float32Array(W * H * 2);
      for (let i = 0; i < g.length; i++) g[i] = .3 * d[i * 4] + .59 * d[i * 4 + 1] + .11 * d[i * 4 + 2];
      for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y * W + x; e[i * 2] = g[i + 1] - g[i - 1]; e[i * 2 + 1] = g[i + W] - g[i - W]; }
      return e;
    };
    const a = edge(A, 1);
    const corr = (b, dx, dy) => {
      let ab = 0, aa = 0, bb = 0;
      for (let y = Math.max(m, m + dy); y < Math.min(H - m, H - m + dy); y += st) for (let x = Math.max(m, m + dx) + (y / st & 1); x < Math.min(W - m, W - m + dx); x += st) {
        const i = (y * W + x) * 2, j = ((y - dy) * W + x - dx) * 2;
        ab += a[i] * b[j] + a[i + 1] * b[j + 1]; aa += a[i] * a[i] + a[i + 1] * a[i + 1]; bb += b[j] * b[j] + b[j + 1] * b[j + 1];
      }
      return ab / Math.sqrt(aa * bb + 1e-6);
    };
    const X = Math.round(at.dx * W), Y = Math.round(at.dy * H); let best = { score: -1 };
    for (const s of scales) { const b = edge(B, s);
      for (let dy = Y - r; dy <= Y + r; dy++) for (let dx = X - r; dx <= X + r; dx++) { const v = corr(b, dx, dy); if (v > best.score) best = { score: v, s, x: dx, y: dy, b }; } }
    // 用左右、上下相邻两点的分数估出不足一个像素的部分
    const sub = (l, o, h) => { const q = l - 2 * o + h; return q < 0 ? Math.max(-.5, Math.min(.5, (l - h) / (2 * q))) : 0; }, { b, x, y, score } = best;
    return { score, s: best.s, dx: (x + sub(corr(b, x - 1, y), score, corr(b, x + 1, y))) / W, dy: (y + sub(corr(b, x, y - 1), score, corr(b, x, y + 1))) / H, base: at.base ?? corr(edge(B, 1), 0, 0) };
  };
  const rough = fit(72, range(.86, 1.16, 16), 10, { dx: 0, dy: 0 }, 2);
  if (rough.score < .6 || rough.score - rough.base < .015) return { ...rough, s: 1, dx: 0, dy: 0, score: Math.max(rough.score, rough.base) };
  let r = rough;
  if (levels > 1) r = fit(220, range(r.s - .015, r.s + .015, 7), 3, r, 2);
  if (levels > 2) r = fit(640, range(r.s - .004, r.s + .004, 9), 3, r, 5);
  return { ...r, score: rough.score, base: rough.base };
};

// 找出两张图差得多的地方，最多三块，变化最多的在前；位置都是占宽、高的比例。
// qa、qb 是各自要比的那块（左、上、右、下，占宽高的比例）。
self.ggDiff = (A, B, qa = [0, 0, 1, 1], qb = [0, 0, 1, 1]) => {
  const w0 = A.width * (qa[2] - qa[0]), h0 = A.height * (qa[3] - qa[1]), k = Math.min(1, 192 / Math.max(w0, h0)),
    W = Math.max(8, Math.round(w0 * k)), H = Math.max(8, Math.round(h0 * k)), n = W * H;
  const read = (img, q) => {
    const cv = self.document ? Object.assign(document.createElement("canvas"), { width: W, height: H }) : new OffscreenCanvas(W, H), c = cv.getContext("2d", { willReadFrequently: true });
    c.fillStyle = "#808080"; c.fillRect(0, 0, W, H); c.imageSmoothingQuality = "high";
    c.drawImage(img, img.width * q[0], img.height * q[1], img.width * (q[2] - q[0]), img.height * (q[3] - q[1]), 0, 0, W, H);
    return c.getImageData(0, 0, W, H).data;
  };
  const a = read(A, qa), b = read(B, qb);
  // 整体偏色、偏亮不算：先减掉每个颜色差的中位数
  const mid = v => Float32Array.from(v).sort()[v.length >> 1], off = [0, 1, 2].map(c => mid(Array.from({ length: n }, (_, i) => b[i * 4 + c] - a[i * 4 + c])));
  // 每格和对面 3×3 格里最像的比，差一两个像素没对齐的边缘就不算；两个方向取大的
  const one = (p, q, s) => { const o = new Float32Array(n);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let m = 1e9;
      for (let v = Math.max(0, y - 1); v <= Math.min(H - 1, y + 1); v++) for (let u = Math.max(0, x - 1); u <= Math.min(W - 1, x + 1); u++) {
        const i = (y * W + x) * 4, j = (v * W + u) * 4, d = Math.abs(q[j] - p[i] - s * off[0]) * .3 + Math.abs(q[j + 1] - p[i + 1] - s * off[1]) * .5 + Math.abs(q[j + 2] - p[i + 2] - s * off[2]) * .2;
        if (d < m) m = d; }
      o[y * W + x] = m; }
    return o; };
  const f = one(a, b, 1), g = one(b, a, -1), d = f.map((v, i) => Math.max(v, g[i]));
  const s = Float32Array.from(d).sort(), T = Math.max(14, s[n >> 1] * 3 + 6, s[Math.floor(n * .995)] * .4); // 有很明显的变化时，只看明显的，压缩留下的轻微差别不算
  // 相隔不远的连成一块（半径随图的大小），再按变化总量排序
  const R = Math.max(2, Math.round(Math.max(W, H) / 40)), on = new Uint8Array(n);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (d[y * W + x] > T) for (let v = Math.max(0, y - R); v <= Math.min(H - 1, y + R); v++) on.fill(1, v * W + Math.max(0, x - R), v * W + Math.min(W - 1, x + R) + 1);
  const out = [];
  for (let i = 0; i < n; i++) { if (!on[i]) continue;
    const r = { x0: W, y0: H, x1: 0, y1: 0, sum: 0, num: 0, px: new Float32Array(W), py: new Float32Array(H) }, st = [i]; on[i] = 0;
    while (st.length) { const j = st.pop(), x = j % W, y = (j / W) | 0;
      if (d[j] > T) { r.sum += d[j]; r.num++; r.px[x] += d[j]; r.py[y] += d[j]; if (x < r.x0) r.x0 = x; if (x > r.x1) r.x1 = x; if (y < r.y0) r.y0 = y; if (y > r.y1) r.y1 = y; }
      if (x && on[j - 1]) on[j - 1] = 0, st.push(j - 1); if (x < W - 1 && on[j + 1]) on[j + 1] = 0, st.push(j + 1);
      if (y && on[j - W]) on[j - W] = 0, st.push(j - W); if (y < H - 1 && on[j + W]) on[j + W] = 0, st.push(j + W); }
    // 贴着边的细条是没对齐、没裁净的边，不算
    const thin = (lo, hi, L) => hi - lo < L * .03 && (lo < 3 || hi > L - 4);
    if (r.num > 3 && !thin(r.x0, r.x1, W) && !thin(r.y0, r.y1, H)) out.push(r); }
  // 零星的点会把框撑大：横、竖各去掉两头 4% 的变化量。cx 是变化量的中点
  const at = (p, sum, q) => { let t = 0, i = 0; while (i < p.length - 1 && (t += p[i]) < sum * q) i++; return i; };
  // 中心靠着边的多半是水印、字幕，排后面
  const rim = (v, L, m) => v < L * m || v > L * (1 - m);
  for (const r of out) r.top = r.sum * (rim(at(r.py, r.sum, .5), H, .13) || rim(at(r.px, r.sum, .5), W, .1) ? .12 : 1);
  out.sort((p, q) => q.top - p.top);
  const top = out.filter((r, i) => i < 3 && r.top > out[0].top * .25);
  return top.map(r => ({ x0: at(r.px, r.sum, .04) / W, x1: (at(r.px, r.sum, .96) + 1) / W, y0: at(r.py, r.sum, .04) / H, y1: (at(r.py, r.sum, .96) + 1) / H, cx: (at(r.px, r.sum, .5) + .5) / W }));
};

// 保留站内消息格式。WASM 加载或运算失败时仍能使用上面的纯 JS 算法。
if (!self.document) {
  const kernels = new Map();
  let loaded = false;
  async function compute({ a, b, qa, qb, manual }) {
    if (!loaded) {
      try {
        importScripts("./compare/engine.js");
        loaded = true;
      } catch { /* 静态资源缺失或浏览器禁用脚本导入 */ }
    }
    if (loaded) {
      for (const path of ["./compare/simd.wasm", "./compare/scalar.wasm"]) {
        try {
          if (!kernels.has(path)) kernels.set(path, loadKernel(path));
          if (!kernels.get(path)) continue;
          const create = await kernels.get(path);
          const wasm = create();
          return qa ? rustDiff(wasm, a, b, qa, qb, manual) : rustAlign(wasm, a, b);
        } catch {
          // 不支持 SIMD 的设备不必为本页的每一张图重复请求。
          kernels.set(path, null);
        }
      }
    }
    return qa ? manual || ggDiff(a, b, qa, qb) : ggAlign(a, b);
  }
  self.onmessage = async ({data}) => {
    let r = null;
    try { r = await compute(data); }
    catch { /* 无法读像素时保留手动对比 */ }
    finally { data.a.close(); data.b.close(); }
    postMessage({id:data.id, r});
  };
}
