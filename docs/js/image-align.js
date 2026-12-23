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

// 在后台线程里用：收两张位图，回结果
if (!self.document) onmessage = e => { const { id, a, b } = e.data; let r; try { r = ggAlign(a, b); } catch (x) { r = null; } a.close(); b.close(); postMessage({ id, r }); };
