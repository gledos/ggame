import { Alea, createNoise2D } from "./search-noise.js";
let image;
async function loadImage() {
  const art = new Image();
  art.crossOrigin = "anonymous"; // 要读像素
  for (const ext of ["jxl", "jpg"]) {
    art.src = "https://media.gledos.science/ggame/banner/birch." + ext;
    try {
      await art.decode();
      return art;
    } catch (error) {
      if (ext === "jpg") {
        image = null;
        throw error;
      }
    }
  }
}

async function mount(entry, signal, artwork) {
  const art = artwork ?? await (image ??= loadImage());
  if (signal.aborted) return;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const reduced = () => motion.matches || document.documentElement.hasAttribute("data-gg-reduce");
  const canvas = entry.querySelector("canvas") || document.createElement("canvas");
  const g = canvas.getContext("2d");
  if (!g) return;
  canvas.setAttribute("aria-hidden", "true");
  const rand = Alea(76105), N = createNoise2D(Alea(574)), { sin, cos } = Math, W = 1350, H = W * 9 / 16;
  const make = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
  let t = 0, b = 0, last = 0, id, top = 293, scale, burst = [];
  let base, body, leg, head;
  function setup() {
    base = make(W, Math.ceil(H));
    const bg = base.getContext("2d", { willReadFrequently: true });
    bg.drawImage(art, 0, 0, W, H);
    function piece(x, y, w, h, px, py, points) {
      const path = new Path2D("M" + points + "Z"), layer = make(w, h), l = layer.getContext("2d");
      l.translate(-x, -y);
      l.clip(path);
      l.drawImage(art, 0, 0, W, H);
      const data = bg.getImageData(x, y, w, h), p = data.data, m = l.getImageData(0, 0, w, h).data, cols = w;
      let todo = [];
      for (let i = 0; i < m.length; i += 4) if (m[i + 3]) todo.push(i);
      while (todo.length) {
        const left = [], done = [];
        for (const i of todo) {
          let n = 0, a = 0, b2 = 0, c = 0;
          for (let j of [i - 4, i + 4, i - cols * 4, i + cols * 4]) if (m[j + 3] === 0) {
            n++;
            a += p[j];
            b2 += p[j + 1];
            c += p[j + 2];
          }
          if (n) {
            p[i] = a / n;
            p[i + 1] = b2 / n;
            p[i + 2] = c / n;
            done.push(i);
          } else left.push(i);
        }
        for (let i of done) m[i + 3] = 0;
        if (!done.length) break;
        todo = left;
      }
      bg.putImageData(data, x, y);
      return (angle, dx = 0, dy = 0) => {
        g.save();
        g.translate(px + dx, py + dy);
        g.rotate(angle);
        g.drawImage(layer, x - px, y - py, w, h);
        g.restore();
      };
    }
    body = piece(791, 445, 112, 105, 877, 533, "801 517 819 510 837 505 835 500 830 498 826 471 849 457 874 454 885 489 878 493 892 529 861 542 850 518 824 523 801 529");
    leg = piece(872, 517, 56, 76, 887, 536, "880 533 895 531 918 563 920 583 905 588 893 561 882 544");
    head = piece(931, 469, 62, 65, 966, 518, "938 487 956 475 984 478 987 513 965 527 940 517");
  }
  const seeds = Array.from({ length: 58 }, () => [rand() * 1480, rand() * H, rand(), rand() * 6.28]);
  function seed(x, y, s, a) {
    g.save();
    g.translate(x, y);
    g.rotate(a);
    g.scale(s, s);
    g.strokeStyle = "#fffef1";
    g.lineWidth = 1.55;
    g.beginPath();
    g.moveTo(0, 10);
    g.lineTo(0, 0);
    for (let j = -2; j <= 2; j++) {
      g.moveTo(0, 0);
      g.lineTo(j * 3, -6 + j * j * 0.8);
    }
    g.stroke();
    g.restore();
  }
  function draw() {
    const wind = 1;
    g.setTransform(scale, 0, 0, scale, 0, -top * scale);
    g.drawImage(base, 0, 0, W, H);
    let balance = sin(t * 1.75) * 0.72 + sin(t * 3.5) * 0.14 + 0.12 * sin(t * 0.77);
    leg(-0.14 - 0.172 * balance);
    body(0.063 + 0.077 * balance);
    head(0.06 + 0.098 * sin(t * 1.24 - 0.6), 0, 0.84 * sin(t * 2));
    for (let [x, y, w, h] of [[164, 506, 60, 169], [445, 502, 69, 193], [1220, 455, 60, 200], [1286, 456, 27, 133], [804, 440, 20, 60]]) {
      let sway = (sin(b * 2.2 + x) * 0.55 + N(x, b * 0.48) * 0.8) * wind * w * 0.092;
      for (let j = 0; j < h; j += 6) {
        let shift = sway * (1 - j / h) ** 1.55;
        const edge = w * 0.32;
        for (const [left, width, offset, stretch] of [[x - w, edge, 0, shift], [x - w + edge, 2 * (w - edge), shift, 0], [x + w - edge, edge, shift, -shift]]) {
          g.drawImage(art, left * art.width / W, (y + j) * art.height / H, width * art.width / W, 6.25 * art.height / H, left + offset, y + j, width + stretch + 0.28, 6.25);
        }
      }
    }
    {
      g.save();
      g.globalCompositeOperation = "source-over";
      for (let j = 0; j < 8; j++) {
        g.save();
        g.translate(546 + j * 122 + 32 * N(j, t * 0.14), 0);
        g.transform(1, 0, -0.52, 1, 0, 0);
        let w = 28 + 40 * cos(j) ** 2, a = g.createLinearGradient(-w, 0, w, 0);
        a.addColorStop(0, "#fff6bd00");
        a.addColorStop(0.5, "#fff7c9");
        a.addColorStop(1, "#fff6bd00");
        g.fillStyle = a;
        g.globalAlpha = 0.094 + 0.064 * sin(t * 0.87 + j);
        g.fillRect(-w, 0, w * 2, H);
        g.restore();
      }
      for (let [x, y] of [[584, 658], [391, 573], [1080, 619], [1158, 507], [684, 395], [760, 713], [53, 654]]) {
        g.save();
        g.translate(x + N(x, t * 0.25) * 45, y);
        g.scale(1, 0.32);
        let a = g.createRadialGradient(0, 0, 0, 0, 0, 133);
        a.addColorStop(0, "#ffe764");
        a.addColorStop(1, "#fff4a700");
        g.fillStyle = a;
        g.globalAlpha = 0.23 + 0.17 * sin(x + t * 1.64);
        g.fillRect(-133, -133, 266, 266);
        g.restore();
      }
      g.restore();
    }
    {
      for (let [x, y, s, a] of seeds) {
        let X = (x + b * (23 + s * 48)) % 1480 - 60, Y = (y + H + 17 * sin(a + b * 1.3) - b * s * 11 % H + H) % H;
        g.globalAlpha = 0.49 + 0.35 * sin(a + t * 1.42);
        if (s > 0.75) seed(X, Y, s * 0.91, -0.85 + 0.54 * sin(b * 2 + a));
        else {
          g.fillStyle = "#fffbd3";
          g.fillRect(X, Y, s * 3 + 1, s * 3 + 1);
        }
      }
      burst = burst.filter((p) => t - p.t < 4);
      for (let p of burst) {
        let a = t - p.t;
        g.globalAlpha = 1 - a / 4;
        seed(p.x + p.v * a + 9 * a * a, p.y - p.h * (1 - Math.exp(-a)) + 13 * sin(a * 2 + p.v), p.s, a + p.v);
      }
      g.globalAlpha = 1;
    }
  }
  let next = 0, visible = false;
  const step = 1e3 / 60;
  function frame(now) {
    if (!next) next = last = now;
    if (now + 0.6 >= next) {
      t += Math.min(0.067, (now - last) / 1e3);
      b = t;
      last = now;
      next += step * Math.max(1, Math.floor((now + 0.6 - next) / step) + 1);
      draw();
    }
    id = requestAnimationFrame(frame);
  }
  function update() {
    cancelAnimationFrame(id);
    next = 0;
    if (signal.aborted || !visible || document.hidden) return;
    const width = Math.round(Math.min(1600, canvas.clientWidth * devicePixelRatio));
    if (!width) return;
    canvas.width = width;
    canvas.height = Math.round(width / 3.1);
    scale = width / W;
    if (reduced()) {
      g.setTransform(scale, 0, 0, scale, 0, -top * scale);
      g.drawImage(art, 0, 0, W, H);
    } else {
      if (!base) setup();
      frame(performance.now());
    }
  }
  const size = new ResizeObserver(update);
  const intersection = new IntersectionObserver(([item]) => {
    visible = item.isIntersecting;
    update();
  });
  // 关闭时保留最后一帧。再打开时直接在原画布上继续绘制。
  if (artwork) artwork.after(canvas);
  else if (!canvas.parentElement) entry.prepend(canvas);
  visible = !artwork;
  update();
  size.observe(canvas);
  intersection.observe(canvas);
  document.addEventListener("visibilitychange", update, { signal });
  motion.addEventListener("change", update, { signal });
  signal.addEventListener("abort", () => {
    cancelAnimationFrame(id);
    size.disconnect();
    intersection.disconnect();
  }, { once: true });
  const flowers = [[164, 563], [181, 537], [422, 535], [471, 542], [804, 456], [1211, 496], [1233, 573], [1282, 490]];
  const cooldown = flowers.map(() => -1);
  const target = entry.closest(".blog-post") || entry;
  target.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse" || reduced()) return;
    const rect = canvas.getBoundingClientRect(), k = W / rect.width;
    const x = (e.clientX - rect.left) * k, y = top + (e.clientY - rect.top) * k;
    flowers.forEach(([cx, cy], i) => {
      if (t < cooldown[i] || Math.hypot(cx - x, cy - y) > 66) return;
      cooldown[i] = t + 1.35;
      for (let j = 0; j < 9; j++) burst.push({ x: cx + rand() * 12 - 6, y: cy + rand() * 10 - 5, v: rand() * 83 - 34 + Math.max(-30, Math.min(30, e.movementX || 0)), h: rand() * 110 + 35, s: rand() * 0.54 + 0.58, t });
    });
    burst = burst.slice(-84);
  }, { signal });
}
export {
  mount
};
