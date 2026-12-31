// 沿外缘顺时针走，孔洞方向相反。两个像素只在角上相遇时优先右转，避免把它们连起来。
function contour(r, w, h, rectangle = false) {
  const path = new Path2D();
  if (rectangle) {
    path.rect(r.x0 * w, r.y0 * h, (r.x1 - r.x0) * w, (r.y1 - r.y0) * h);
    return path;
  }
  const stride = r.W + 1,
    edges = new Map(),
    mask = new Uint8Array(r.W * r.H);
  const add = (from, to) => {
    if (!edges.has(from)) edges.set(from, []);
    edges.get(from).push(to);
  };
  for (const i of r.points) mask[i] = 1;
  for (const i of r.points) {
    const x = i % r.W,
      a = i + Math.floor(i / r.W),
      b = a + 1,
      c = b + stride,
      d = a + stride;
    if (!mask[i - r.W]) add(a, b);
    if (x === r.W - 1 || !mask[i + 1]) add(b, c);
    if (!mask[i + r.W]) add(c, d);
    if (!x || !mask[i - 1]) add(d, a);
  }
  for (const start of edges.keys())
    while (edges.has(start)) {
      let v = start,
        prev,
        ring = [];
      do {
        ring.push([((v % stride) * w) / r.W, (Math.floor(v / stride) * h) / r.H]);
        const next = edges.get(v);
        const turn = (v - prev) * stride;
        const right = Math.abs(turn) === stride ? turn : -Math.sign(turn);
        const i = next.length > 1 && next[1] - v === right ? 1 : 0;
        if (next.length === 1) edges.delete(v);
        prev = v;
        v = next.splice(i, 1)[0];
      } while (v !== start);
      // 短环少做平滑，保留细小变化。以相邻中点作端点，连接成切线连续的曲线。
      const n = ring.length;
      for (let pass = 0; pass < (n < 8 ? 0 : n < 16 ? 1 : 3); pass++) {
        ring = ring.map(([x, y], i) => {
          const [a, b] = ring[(i + n - 1) % n],
            [c, d] = ring[(i + 1) % n];
          return [(a + 2 * x + c) / 4, (b + 2 * y + d) / 4];
        });
      }
      path.moveTo((ring[n - 1][0] + ring[0][0]) / 2, (ring[n - 1][1] + ring[0][1]) / 2);
      ring.forEach(([x, y], i) => {
        const [a, b] = ring[(i + 1) % n];
        path.quadraticCurveTo(x, y, (x + a) / 2, (y + b) / 2);
      });
      path.closePath();
    }
  return path;
}
// 仅在绘制较大自动选区时滤掉孤立亮点，保留小目标和像素画。
function drawRegion(r, canvases, w, h, pixel) {
  if (!pixel && r.points?.length > 50) {
    const hits = new Set(r.points);
    const points = r.points.filter((i) => {
      let count = 0;
      for (let y = -2; y <= 2; y++)
        for (let x = -2; x <= 2; x++) {
          if ((i % r.W) + x >= 0 && (i % r.W) + x < r.W && hits.has(i + y * r.W + x) && ++count >= 5) return true;
        }
      return false;
    });
    if (points.length >= r.points.length * 0.7) r = { ...r, points };
  }
  const k = Math.max(w, h) / 510;
  const outline = contour(r, w, h, !r.points);
  for (const [side, canvas] of canvases.entries()) {
    const ctx = canvas.getContext("2d"),
      { ink, rim } = r.colors[side];
    ctx.save();
    ctx.fillStyle = ink;
    ctx.filter = "blur(" + 4 * k + "px)";
    ctx.fill(outline, "evenodd");
    ctx.filter = "none";
    ctx.globalCompositeOperation = "destination-out";
    ctx.fill(outline, "evenodd");
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = 0.19;
    ctx.fill(outline, "evenodd");
    ctx.lineCap = "round";
    ctx.globalAlpha = 0.78;
    ctx.lineWidth = 3.8 * k;
    ctx.strokeStyle = rim;
    ctx.stroke(outline);
    ctx.globalAlpha = 1;
    ctx.lineWidth = 2.1 * k;
    ctx.strokeStyle = ink;
    ctx.stroke(outline);
    ctx.restore();
  }
}

// 两层与滑块同尺寸，滑动时只改变裁切和透明度。
export function highlights(list, figure, pixel) {
  const { width, height } = figure.getBoundingClientRect();
  const scale = Math.min(devicePixelRatio, 1200 / Math.max(width, height));
  const w = Math.max(1, Math.round(width * scale)),
    h = Math.max(1, Math.round(height * scale));
  const canvases = ["left", "right"].map((side) => {
    const layer = document.createElement("canvas");
    layer.width = w;
    layer.height = h;
    layer.className = "spot glow " + side;
    layer.setAttribute("aria-hidden", "true");
    return layer;
  });
  for (const r of list) drawRegion(r, canvases, w, h, pixel);
  return canvases;
}
