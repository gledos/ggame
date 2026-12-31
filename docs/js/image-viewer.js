// 图片查看器：点正文里的图片打开。主题灯箱已停用，未接手的图片保留原图链接。
// - 图片放大到接近整个窗口（像素画按整数倍放大）；长截图按宽度显示，上下滚动。
// - 表格里同一行的修改前、后两张图成一组：滑块、并排、切换。两张位置或大小略有出入时自动对齐（image-align.js，后台线程）。
// - 滑块会先在差得最多的地方扫两次，看不到差异时圈出位置（guide）。
// - 图片太小、放大后会糊的，给「AI 增强」：在读者自己的显卡上用 WebSR 算（js/vendor/，点了才下载）；不支持 WebGL2 的设备不显示。
// - 透明又偏暗的图垫浅色底板。
// 正文里图片的大小、占位和对照表的样子由 scripts/sitebuild/image_layout.py 在构建时写好；样式都在 css/images.css。
// 键盘：←→ 换组（按 Tab 选中滑块时移动滑块），↑↓ 在切换模式里换前后，Esc 关闭。存档回放时不运行，图片照原链接打开。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive") || !window.HTMLDialogElement) return;
  const asset = path => new URL(path, window.__md_scope || location).href;
  let mode = "side",
    chosen = false,
    ai = false;
  const el = (t, c, x) => {
    const e = document.createElement(t);
    if (c) e.className = c;
    if (x != null) e.textContent = x;
    return e;
  };

  // ── 找出对照图：表格同一行有两格以上、每格恰好一张图，表头写着不同的版本 ──
  let groups = [];
  const split = s => {
    const m = s.trim().match(/^(.*?)[（(]([^（()）]+)[)）]$/);
    return m ? [m[1], m[2]] : ["", s.trim()];
  };
  function item(a, label) {
    const i = a.firstElementChild;
    return { a, i, label, w: +i.getAttribute("width") || i.naturalWidth || 400, h: +i.getAttribute("height") || i.naturalHeight || 300 };
  }
  function scan() {
    groups = [];
    const used = new Set();
    for (const tr of document.querySelectorAll("article table tbody tr")) {
      const cells = [...tr.cells].map((td, n) => [td.querySelectorAll("a.glightbox:has(> img)"), n]).filter(x => x[0].length === 1);
      if (cells.length < 2) continue;
      const th = tr.closest("table").tHead?.rows[0]?.cells,
        heads = cells.map(([, n]) =>
          th?.[n]?.querySelector(".gg-ver")
            ? [
                [...th[n].childNodes]
                  .filter(x => x.nodeType === 3)
                  .map(x => x.data)
                  .join("")
                  .trim(),
                th[n].querySelector(".gg-ver").textContent,
              ]
            : split(th?.[n]?.cloneNode(true).innerText.replace(/\[\d+\]$/, "") || ""),
        );
      if (new Set(heads.map(h => h[1])).size < heads.length) continue;
      const names = [...new Set(heads.map(h => h[0]).filter(Boolean))];
      const g = { name: names.join(" → "), items: cells.map(([l], n) => item(l[0], heads[n][1])) };
      g.items.forEach(x => used.add(x.a));
      g.el = g.items[0].a;
      groups.push(g);
    }
    for (const a of document.querySelectorAll("article a.glightbox"))
      if (!used.has(a) && a.firstElementChild?.matches("img") && a.firstElementChild.checkVisibility()) groups.push({ name: "", items: [item(a, "")], el: a });
    groups.sort((x, y) => (x.el.compareDocumentPosition(y.el) & 4 ? -1 : 1));
  }
  // 原图真实宽度（条目里 width 是显示宽度，不是原图宽度）
  const nat = x => [x.i.naturalWidth || x.w, x.i.naturalHeight || x.h];

  // ── 超分辨率（WebGL2 库 65 KB，模型 35 KB，点了才下载）──
  const cache = new Map();
  let lib,
    queue = Promise.resolve();
  const loadLib = () =>
    (lib ??= new Promise((ok, no) => {
      const s = el("script");
      s.src = asset("js/vendor/websr-webgl-0.1.0.js");
      s.onload = () => ok(window.WebSRWebGL.default || window.WebSRWebGL);
      s.onerror = no;
      document.head.append(s);
    }));
  // 一个画布里放一份模型，反复用来增强一块块图。out 是 2 倍大小的普通画布
  let engine;
  const loadEngine = () =>
    (engine ??= (async () => {
      const G = await loadLib(),
        buf = await (await fetch(asset("js/vendor/websr-cnn-s.bin"))).arrayBuffer(),
        c = el("canvas"),
        gl = G.initWebGL(c);
      if (!gl || !G.supportsNetwork("websr/cnn-s", gl)) throw Error("这台设备不支持");
      c.addEventListener("webglcontextlost", () => {
        engine = null;
      }); // 显卡重置过，下次重新建
      return { c, gl, net: new G({ canvas: c, gl, network_name: "websr/cnn-s", weights: G.parseBinaryWeights(buf) }) };
    })().catch(e => {
      engine = null;
      throw e;
    }));
  const PAD = 12; // 每块上下多算几行，拼起来没有接缝
  function block(bmp, y, h) {
    // 增强原图第 y 行起的 h 行
    const job = queue.then(async () => {
      const { c, gl, net } = await loadEngine(),
        W = bmp.width,
        y0 = Math.max(0, y - PAD),
        h0 = Math.min(bmp.height, y + h + PAD) - y0;
      const part = await createImageBitmap(bmp, 0, y0, W, h0);
      await net.render(part);
      if (gl.isContextLost() || c.width !== W * 2 || c.height !== h0 * 2) throw Error("显卡没能处理这张图");
      const o = el("canvas");
      o.width = W * 2;
      o.height = h * 2;
      const x = o.getContext("2d");
      x.drawImage(c, 0, (y0 - y) * 2);
      x.globalCompositeOperation = "destination-in";
      x.imageSmoothingQuality = "high";
      x.drawImage(part, 0, (y0 - y) * 2, W * 2, h0 * 2); // 模型会丢掉透明通道，用原图的补回来
      part.close();
      await new Promise(r => setTimeout(r));
      return o; // 让出一下，页面不卡
    });
    queue = job.catch(() => {});
    return job;
  }
  async function enhance(img) {
    // 整张一次算完，对照图用
    const src = img.currentSrc || img.src;
    if (!cache.has(src)) {
      const job = (async () => {
        const b = await bmp(img),
          o = await block(b, 0, b.height);
        b.close();
        return URL.createObjectURL(await new Promise(r => o.toBlob(r)));
      })();
      cache.set(src, job);
      job.catch(() => cache.delete(src));
    }
    return cache.get(src);
  }
  // ── 短暂提示：样式就是站内的「已复制」通知条（MD3 Snackbar），4 秒后消失。once：同一句只提醒一次 ──
  const bar4 = el("div", "md-dialog note"),
    told = new Set();
  bar4.setAttribute("role", "status");
  bar4.append(el("div", "md-dialog__inner"));
  let gone;
  const hush = () => {
    clearTimeout(gone);
    bar4.classList.remove("md-dialog--active");
    gone = setTimeout(() => {
      bar4.firstChild.textContent = "";
    }, 400);
  };
  function say(t, once) {
    if (once && told.has(t)) return;
    told.add(t);
    clearTimeout(gone);
    bar4.firstChild.textContent = t;
    requestAnimationFrame(() => bar4.classList.add("md-dialog--active"));
    gone = setTimeout(hush, 4000);
  }
  // 按钮里的加载动画：和换页用的是同一个（transition.js）
  function busy(on) {
    const b = dlg.querySelector(".ai-on");
    if (!b) return;
    b.setAttribute("aria-busy", String(on));
    b.querySelector(".gg-btn-loading")?.remove();
    if (on) window.ggBtnLoading(b);
    dlg.querySelector(".live").textContent = on ? "正在增强" : "";
  }
  // 单张图：切成横条盖在原图上，滚到附近才算。算好的压成小图存着，再次滚到或再点「AI 增强」直接用
  let strips;
  const saved = new Map();
  async function enhanceStrips(img, fig, stage, alive) {
    const src = img.currentSrc || img.src,
      b = await bmp(img);
    if (!alive()) return b.close();
    if (!saved.has(src)) saved.set(src, []);
    const urls = saved.get(src);
    const H = Math.max(128, Math.min(512, Math.floor(6e5 / b.width))),
      n = Math.ceil(b.height / H);
    let first, bad;
    const done = new Promise((ok, no) => {
      first = ok;
      bad = no;
    });
    const fill = async (d, k) => {
      if (d.firstChild || d.busy) return;
      d.busy = true;
      try {
        if (urls[k]) {
          const i = new Image();
          i.alt = "";
          i.src = urls[k];
          await i.decode();
          if (d.want) d.replaceChildren(i);
        } else if (ai && d.want && alive()) {
          const o = await block(b, d.y, d.h);
          if (d.want && alive()) d.replaceChildren(o);
          o.toBlob(x => {
            if (x) urls[k] ??= URL.createObjectURL(x);
          });
        }
        first();
      } catch (x) {
        bad(x);
      }
      d.busy = false;
    };
    const all = [],
      io = new IntersectionObserver(
        es =>
          es.forEach(e => {
            const d = e.target;
            d.want = e.isIntersecting;
            d.want ? fill(d, d.k) : d.replaceChildren();
          }),
        { root: stage, rootMargin: "60% 0px" },
      );
    for (let k = 0; k < n; k++) {
      const d = el("div", "strip");
      d.k = k;
      d.y = k * H;
      d.h = Math.min(H, b.height - d.y);
      d.style.cssText = `top:${(d.y / b.height) * 100}%;height:${(d.h / b.height) * 100}%`;
      fig.append(d);
      all.push(d);
      io.observe(d);
    }
    strips = {
      disconnect() {
        io.disconnect();
        b.close();
      },
      resume() {
        all.forEach(d => d.want && fill(d, d.k));
      },
    };
    return done;
  }

  // ── 自动对齐：两张图有位移或缩放时，先算出差多少 ──
  const lined = new WeakMap();
  const bmp = async (i, [l, , r] = [0, 0, 1]) => {
    const m = await createImageBitmap(await (await fetch(i.currentSrc || i.src)).blob());
    if (r - l === 1) return m;
    try { return await createImageBitmap(m, m.width * l, 0, m.width * (r - l), m.height); }
    finally { m.close(); }
  };
  // 两张比例不同时（同一画面裁切不同），较宽的先从中间取成一样的比例再对齐
  const level = g => {
    const [a, b] = g.items.map(x => nat(x)[0] / nat(x)[1]),
      box = k => (k > 0.94 ? [0, 0, 1, 1] : [(1 - k) / 2, 0, (1 + k) / 2, 1]);
    return [box(b / a), box(a / b)];
  };
  const same0 = { score: 1, s: 1, dx: 0, dy: 0 },
    waits = new Map();
  let worker,
    jobs = 0;
  function stopWorker() {
    worker?.terminate();
    worker = null;
    for (const finish of waits.values()) finish(null);
  }
  function lineUp(a, b, q) {
    return new Promise(ok => {
      const id = ++jobs, timer = setTimeout(stopWorker, 10000);
      const finish = r => {
        clearTimeout(timer);
        waits.delete(id);
        ok(r || (q ? [] : same0));
      };
      try {
        if (!worker) {
          const thread = new Worker(asset("js/image-align.js"));
          worker = thread;
          thread.onmessage = e => waits.get(e.data.id)?.(e.data.r);
          thread.onerror = thread.onmessageerror = () => {
            if (thread === worker) stopWorker();
          };
        }
        waits.set(id, finish);
        worker.postMessage({ id, a, b, ...q }, [a, b]);
      } catch {
        a.close();
        b.close();
        finish(null);
      }
    });
  }
  // 部分图片取不到像素时也释放已经解码的位图。
  async function bitmaps(g, boxes) {
    const results = await Promise.allSettled(g.items.map((x, i) => bmp(x.i, boxes?.[i])));
    if (results.some(r => r.status === "rejected")) {
      results.forEach(r => r.value?.close());
      throw Error("无法读取对照图");
    }
    return results.map(r => r.value);
  }
  function align(g) {
    if (g.items.some(isPx) || !g.items.every(readable)) return same0; // 像素画按格子排好，重复的小人还会骗过对齐，不裁
    const k = g.items[0].a;
    if (!lined.has(k)) {
      lined.set(k, null);
      bitmaps(g, level(g))
        .then(
          ([a, b]) => lineUp(a, b),
          () => same0,
        )
        .then(r => {
          lined.set(k, r);
          calm(() => dlg.open && groups[at]?.items[0].a === k && draw(""));
        });
    }
    return lined.get(k);
  }
  // ── 引导：两张图差在哪（对齐后算出最多三块）。圈住大半张图的等于没说，不要 ──
  const spots = new WeakMap();
  let hand, toured, endGuide, effect = "pulse";
  // 编辑者按图一原图填写至多三个矩形。裁切后只显示共同画面内的部分。
  function manualRegions(value, [l, t, r, b]) {
    if (!value) return null;
    try {
      const boxes = JSON.parse(value);
      if (!Array.isArray(boxes) || !boxes.length || boxes.length > 3) return null;
      return boxes.map(box => {
        if (!Array.isArray(box) || box.length !== 4 || !box.every(n => Number.isFinite(n) && n >= 0 && n <= 1)) throw Error();
        const x0 = (Math.max(l, box[0]) - l) / (r - l), x1 = (Math.min(r, box[2]) - l) / (r - l),
          y0 = (Math.max(t, box[1]) - t) / (b - t), y1 = (Math.min(b, box[3]) - t) / (b - t);
        if (!(x1 > x0 && y1 > y0)) throw Error();
        return { x0, x1, y0, y1, cx: (x0 + x1) / 2 };
      });
    } catch { return null; }
  }
  function spot(g, [qa, qb]) {
    const k = g.items[0].a, value = g.items[0].i.dataset.ggRegions;
    if (value === "off") return Promise.resolve([]);
    if (!g.items.every(readable)) return Promise.resolve(manualRegions(value, qa) || []);
    if (!spots.has(k)) {
      const manual = manualRegions(value, qa);
      spots.set(k, bitmaps(g)
        .then(([a, b]) => lineUp(a, b, { qa, qb, manual }))
        .then(r => manual ? (r?.length ? r : manual) : r.filter(b => (b.x1-b.x0)*(b.y1-b.y0) < .5))
        .catch(() => manual || []));
    }
    return spots.get(k);
  }
  async function guide(g, s, f, cut, alive) {
    const list = await spot(g, cut);
    if (!list.length || !alive()) return;
    await customElements.whenDefined("img-comparison-slider");
    if (!alive()) return;
    let marks;
    if (list[0].colors) {
      try {
        const { highlights } = await import(asset("js/compare/highlight.js"));
        if (!alive()) return;
        marks = highlights(list, f, g.items.some(isPx));
      } catch { /* 绘制模块不可用时仍可用矩形提示。 */ }
    }
    if (!alive()) return;
    marks ??= list.map(b => {
      const m = el("span", "spot"), pc = v => v * 100 + "%";
      m.setAttribute("aria-hidden", "true");
      m.style.cssText = `left:${pc(b.x0)};top:${pc(b.y0)};width:${pc(b.x1 - b.x0)};height:${pc(b.y1 - b.y0)}`;
      return m;
    });
    f.append(...marks);
    const controller = new AbortController(), { signal } = controller;
    let timer, frame, held = false;
    endGuide = () => {
      controller.abort();
      clearTimeout(timer);
      cancelAnimationFrame(frame);
      marks.forEach(m => m.remove());
      endGuide = null;
    };
    const mark = on => {
      for (const m of marks) {
        m.classList.toggle("on", effect !== "off" && (on || effect === "still"));
        m.classList.toggle("pulse", effect === "pulse");
      }
    };
    const rest = () => {
      clearTimeout(timer);
      if (effect !== "pulse" || held || document.hidden || frame || !alive()) return;
      timer = setTimeout(() => {
        const v = s.value / 100;
        if (alive() && !held && !list.some(b => v >= b.x0 - .01 && v <= b.x1 + .01)) mark(true);
      }, 2500);
    };
    const stop = () => {
      cancelAnimationFrame(frame);
      frame = 0;
      mark(false);
      rest();
    };
    const button = dlg.querySelector('[data-k="hint"]');
    const label = () => {
      const title = {pulse:still.matches ? "静态提醒" : "呼吸高亮",still:"常亮",off:"关闭"}[effect];
      button.title = "变化提示（" + title + "），点击切换为" + (effect==="pulse" ? "常亮" : effect==="still" ? "关闭" : "自动提醒");
      button.setAttribute("aria-label", button.title);
      button.dataset.effect = effect;
      return title;
    };
    button.hidden = false;
    label();
    button.onclick = () => {
      effect = {pulse:"still",still:"off",off:"pulse"}[effect];
      stop();
      const title = label();
      mark(true);
      dlg.querySelector(".live").textContent = "变化提示已切换为" + title;
    };
    const up = () => {
      if (!held) return;
      held = false;
      rest();
    };
    f.addEventListener("pointerdown", () => { held = true; stop(); }, {signal, capture:true});
    for (const n of ["pointerup","pointercancel","blur"]) addEventListener(n, up, {signal});
    s.addEventListener("slide", () => { if (!frame) stop(); }, {signal});
    dlg.addEventListener("keydown", () => { if (frame) stop(); }, {signal, capture:true});
    still.addEventListener("change", () => { stop(); label(); }, {signal});
    document.addEventListener("visibilitychange", () => document.hidden ? stop() : rest(), {signal});
    rest();
    const to = v => s.slide(v - s.value), // 库自带的方法，直接到位，没有过渡，右边那张也跟着
      b = list[0],
      mid = b.cx * 100,
      lo = Math.max(1, Math.min(b.x0 * 100 - 2, mid - 7)),
      hi = Math.min(99, Math.max(b.x1 * 100 + 2, mid + 7));
    if (toured === g || document.hidden) return mark(false); // 包括计算尚未完成时的手动接管
    if (effect === "off") return;
    toured = g;
    if (still.matches) { to(mid); mark(true); return; }
    const near = Math.abs(s.value - lo) < Math.abs(s.value - hi),
      legs = [...(near ? [lo, hi, lo] : [hi, lo, hi]), mid];
    mark(true);
    let a = s.value,
      t0 = 0;
    const step = t => {
      if (!alive()) return;
      t0 ||= t;
      const z = legs[0],
        p = Math.min(1, (t - t0) / (350 + Math.abs(z - a) * 10));
      to(a + (z - a) * (p < 0.5 ? 2 * p * p : 1 - 2 * (1 - p) ** 2));
      if (p === 1) {
        a = legs.shift();
        t0 = t;
      }
      if (legs.length) frame = requestAnimationFrame(step);
      else { frame = 0; rest(); }
    };
    frame = requestAnimationFrame(step);
  }
  // 图片正在飞的时候不重画，落地后再说
  const calm = f => (flight ? flight.wait.push(f) : f());
  // 两张图共同的部分，各自用自己的比例坐标表示
  function common(t, box) {
    const L = Math.max(0, 0.5 - t.s / 2 + t.dx),
      R = Math.min(1, 0.5 + t.s / 2 + t.dx),
      T = Math.max(0, 0.5 - t.s / 2 + t.dy),
      B = Math.min(1, 0.5 + t.s / 2 + t.dy);
    const f = (v, d) => (v - d - 0.5) / t.s + 0.5;
    return [
      [L, T, R, B],
      [f(L, t.dx), f(T, t.dy), f(R, t.dx), f(B, t.dy)],
    ].map(([a, b, c, d], n) => {
      const [l, , r] = box[n]; // 换算回原图
      return [l + a * (r - l), b, l + c * (r - l), d];
    });
  }
  // 只有本站、图床和已解码的图能读取像素；外站图片不给 AI 和对齐
  const readable = x => {
    const u = new URL(x.i.currentSrc || x.i.src, location);
    return /^(blob|data):$/.test(u.protocol) || u.origin === location.origin || u.host === "media.gledos.science";
  };
  const isSvg = x => /\.svg($|[?#])|^data:image\/svg/.test(x.a.href);
  const isPx = x => /pixelated/.test(x.i.getAttribute("style") || "");
  // ── 透明图的底板：只有透明、边缘又暗得和黑幕混在一起的图才垫浅色；边缘亮的和不透明的都不垫 ──
  const plates = new Map(),
    urlOf = x => x.i.currentSrc || x.i.src,
    solid = { clear: 0, dark: 0, edge: 0 };
  function look(src, w, h) {
    // clear：透明部分占多少；dark、edge：看得见的部分、挨着透明处的边缘里，和黑幕对比度不到 1.5 的占多少
    const k = Math.min(1, 160 / Math.max(w, h)),
      c = el("canvas");
    c.width = Math.max(1, w * k);
    c.height = Math.max(1, h * k);
    const z = c.getContext("2d", { willReadFrequently: true });
    z.drawImage(src, 0, 0, c.width, c.height);
    const d = z.getImageData(0, 0, c.width, c.height).data;
    const W = c.width,
      all = d.length / 4,
      gone = n => d[n * 4 + 3] < 128,
      lin = v => (v / 255) ** 2.2;
    let clear = 0,
      dark = 0,
      rim = 0,
      edge = 0;
    for (let n = 0; n < all; n++) {
      if (gone(n)) {
        clear++;
        continue;
      }
      const m = n * 4,
        x = n % W,
        dim = 0.2126 * lin(d[m]) + 0.7152 * lin(d[m + 1]) + 0.0722 * lin(d[m + 2]) < 0.04;
      dark += dim;
      if ((x && gone(n - 1)) || (x < W - 1 && gone(n + 1)) || (n >= W && gone(n - W)) || (n < all - W && gone(n + W))) {
        rim++;
        edge += dim;
      }
    }
    return { clear: clear / all, dark: dark / Math.max(1, all - clear), edge: edge / Math.max(1, rim) };
  }
  function plate(g) {
    // 两张里有一张要垫就都垫，免得一亮一暗
    for (const x of g.items) {
      const u = urlOf(x),
        [w, h] = nat(x);
      if (!x.i.naturalWidth || plates.has(u)) continue;
      if (!readable(x)) {
        plates.set(u, solid);
        continue;
      } // 外站图读不了像素，照原样
      if (/^(blob|data):/.test(u) || new URL(u, location).origin === location.origin) {
        try {
          plates.set(u, look(x.i, w, h));
        } catch {
          plates.set(u, solid);
        }
        continue;
      }
      plates.set(u, null);
      // SVG 不能直接转成位图，下载后用 <img> 画
      const load = async () => {
        if (!isSvg(x)) return bmp(x.i);
        const i = new Image(), link = URL.createObjectURL(await (await fetch(u)).blob());
        i.src = link;
        await i.decode().finally(() => URL.revokeObjectURL(link));
        return i;
      };
      load()
        .then(
          b => {
            plates.set(u, isSvg(x) ? look(b, w, h) : look(b, b.width, b.height));
            b.close?.();
          },
          () => plates.set(u, solid),
        )
        .then(() => dlg.open && groups[at] === g && dress(g));
    }
    return g.items.some(x => {
      // 条目里指定了底色（data-logo-bg），或分了亮暗两版的标志，照它的意思：给浅底用的才垫
      if (x.i.dataset.logoBg) return x.i.dataset.logoBg === "light";
      if (x.i.matches('.only-light, [src$="#only-light"]')) return true;
      if (x.i.matches('.only-dark, [src$="#only-dark"]')) return false;
      const v = plates.get(urlOf(x));
      return v && v.clear > 0.01 && (v.edge > 0.6 || (v.dark > 0.4 && v.edge > 0.3));
    });
  }
  const dress = g => dlg.classList.toggle("plate", plate(g));
  // ── 查看器 ──
  const dlg = el("dialog");
  dlg.id = "ggv";
  dlg.className = "md-typeset";
  dlg.setAttribute("aria-label", "图片");
  document.body.append(dlg);
  const ICON = {
    hint: "M12 2l2.8 7.2L22 12l-7.2 2.8L12 22l-2.8-7.2L2 12l7.2-2.8z",
    prev: "M15.41 16.58 10.83 12l4.58-4.59L14 6l-6 6 6 6z",
    next: "M8.59 16.58 13.17 12 8.59 7.41 10 6l6 6-6 6z",
    close: "M19 6.41 17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z",
  };
  const loadCmp = window.ggLoadCompare; // image-compare.js
  let can;
  const canAI = () =>
    (can ??= (() => {
      const g = el("canvas").getContext("webgl2"),
        y = !!g?.getExtension("EXT_color_buffer_float");
      g?.getExtension("WEBGL_lose_context")?.loseContext();
      return y;
    })());
  // 仍用原生模态对话框隔离背景。长文中，屏幕外的正文块不必跟着模态切换重算样式。
  // 先读完实际内容高度再统一写入，避免折叠占位。跳过浮动信息框和含图段落。
  const parked = [];
  let releaseTimer;
  function release() {
    clearTimeout(releaseTimer);
    hot = null;
    warm.clear();
    for (const node of parked) {
      node.style.removeProperty("content-visibility");
      node.style.removeProperty("contain-intrinsic-block-size");
    }
    parked.length = 0;
  }
  function releaseLater() {
    clearTimeout(releaseTimer);
    releaseTimer = setTimeout(() => {
      if (!dlg.open) release();
    }, 5000);
  }
  function prepare(touch) {
    if (dlg.open) return;
    if (!touch && can == null) {
      if (window.requestIdleCallback) requestIdleCallback(canAI);
      else setTimeout(canAI);
    }
    if (!CSS.supports("content-visibility", "auto") || !CSS.supports("contain-intrinsic-block-size", "auto 1px")) return;
    releaseLater();
    if (parked.length) return;
    const heights = [];
    for (const node of document.querySelectorAll("article > .gg-beside, article > .footnote, article > p:not(:has(img)), article > details:not(.inline)")) {
      if (node.style.contentVisibility || node.style.containIntrinsicBlockSize) continue;
      const r = node.getBoundingClientRect();
      if (!r.height || (r.bottom > -innerHeight && r.top < innerHeight * 2)) continue;
      const css = getComputedStyle(node);
      const inset = [css.paddingTop, css.paddingBottom, css.borderTopWidth, css.borderBottomWidth]
        .reduce((sum, value) => sum + parseFloat(value), 0);
      heights.push([node, Math.max(0, r.height - inset)]);
    }
    for (const [node, height] of heights) {
      node.style.containIntrinsicBlockSize = `auto ${height}px`;
      node.style.contentVisibility = "auto";
      parked.push(node);
    }
  }
  const kept = new Map(),
    made = new Map();
  let inT,
    flight,
    hot,
    at = 0,
    opener,
    shown = 0,
    turn = 0;
  function seg(opts, cur, pick, label, cls = "gg-button-group gg-button-group--s") {
    const s = el("div", cls);
    s.setAttribute("role", "group");
    s.setAttribute("aria-label", label);
    for (const [v, t] of opts) {
      const b = el("button", "", t);
      b.type = "button";
      b.setAttribute("aria-pressed", String(v === cur));
      b.onclick = () => pick(v);
      s.append(b);
    }
    return s;
  }
  function fit(items, W, H, nz) {
    // 横排、竖排各算一次，取图更大的；最多放大 4 倍
    const one = (n, col) => {
      const w = col ? W : (W - 10 * (n - 1)) / n,
        h = col ? (H - 10 * (n - 1)) / n : H;
      return items.map(x => {
        const [a, b] = nz(x),
          k = Math.min(w / a, h / b, isSvg(x) || isPx(x) ? 99 : 4);
        const d = devicePixelRatio,
          q = isPx(x) && k * d > 1 ? Math.floor(k * d) / d : k;
        return [a * q, b * q];
      });
    }; // 像素画只放大整数倍，每个方块一样大
    if (mode !== "side" || items.length < 2) return [one(1, false), false];
    const r = one(items.length, false),
      c = one(items.length, true),
      area = z => z.reduce((s, v) => s + v[0] * v[1], 0);
    return area(c) > area(r) ? [c, true] : [r, false];
  }
  const mode0 = () => (chosen ? mode : "slide"); // 默认滑块；两张构图不同时改并排
  const alike = g => {
    // 1：比例一样；2：差得不多，要对得上才给滑块；0：差太多
    if (g.items.length !== 2) return 0;
    const [a, b] = g.items.map(nat),
      k = a[0] / a[1] / (b[0] / b[1]);
    return Math.abs(k - 1) < 0.06 ? 1 : k < 1.4 && k > 1 / 1.4 ? 2 : 0;
  };
  function draw(focus, opening = false) {
    endGuide?.();
    const g = groups[at],
      pair = g.items.length > 1,
      my = ++turn;
    const looks = alike(g);
    const al = looks && g.items.every(x => x.i.naturalWidth) ? align(g) : null,
      same = looks === 2 ? !!al && al !== same0 && al.score >= 0.6 : looks && (!al || al.score >= 0.6),
      cut = al && al.s && (looks === 2 ? same : al.s !== 1 || al.dx || al.dy) && mode0() !== "side" ? common(al, level(g)) : null;
    // 没手动选过时用滑块；构图或比例不同的只能并排
    if (!chosen) mode = same ? mode0() : "side";
    const keep = mode;
    if (!pair || (mode === "slide" && !same)) mode = "side";
    const old = dlg.querySelector(".stage"),
      last = old && { g: old.g, y: old.scrollTop / old.scrollHeight, v: old.querySelector("img-comparison-slider")?.value };
    const had = dlg.contains(document.activeElement) && document.activeElement !== dlg ? document.activeElement : null;
    focus ||= had && (had.dataset.k || (had.closest("img-comparison-slider") ? "img-comparison-slider" : had.textContent)); // 没指定就留在原来的按钮上
    flight?.end();
    strips?.disconnect();
    strips = null;
    dlg.replaceChildren();
    const bar = el("div", "bar"),
      name = el("div", "name", g.name || (pair ? "对照" : "图片"));
    name.append(el("small", "", `${at + 1} / ${groups.length}`));
    const btn = (t, l, f, off) => {
      const b = el("button", "gg-icon-btn");
      b.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${ICON[t]}"/></svg>`;
      b.type = "button";
      b.setAttribute("aria-label", l);
      b.title = l;
      if (off) b.setAttribute("aria-disabled", "true");
      b.dataset.k = t;
      b.onclick = f;
      return b;
    };
    bar.append(
      name,
      btn("prev", pair ? "上一组" : "上一张", () => go(-1), !at),
      btn("next", "下一组", () => go(1), at === groups.length - 1),
      btn("close", "关闭", () => shut()),
    );
    if (mode === "slide") {
      const hint = btn("hint", "变化提示");
      hint.hidden = true;
      name.after(hint);
    }
    const stage = el("div", "stage"),
      foot = el("div", "foot"),
      cap = el("div", "cap"),
      tools = el("div", "tools");
    const vis = mode === "flip" ? [g.items[shown % g.items.length]] : g.items;
    if (mode === "flip") cap.classList.add("stack");
    for (const x of mode === "flip" ? g.items : vis) {
      const p = el("div");
      if (!vis.includes(x)) p.className = "off";
      if (x.label) p.append(el("b", "", x.label + "："));
      const t = el("template");
      t.innerHTML = x.a.dataset.title || "";
      p.append(t.content.childNodes.length ? t.content : x.i.alt);
      cap.append(p);
    }
    if (pair)
      tools.append(
        seg(
          [["side", "并排"], ...(same ? [["slide", "滑块"]] : []), ["flip", "切换"]],
          mode,
          v => {
            mode = v;
            chosen = true;
            shown = 0;
            draw(v);
          },
          "查看方式",
        ),
      );
    const aiSeg = seg(
      [
        [false, "原图"],
        [true, "AI 增强"],
      ],
      ai,
      v => {
        ai = v;
        if (pair) return draw(v ? "AI" : "原图");
        aiSeg.childNodes.forEach((b, n) => b.setAttribute("aria-pressed", String(!!n === v)));
        stage.firstChild.classList.toggle("raw", !v);
        v ? (strips ? strips.resume() : grow1()) : busy(false);
      },
      "清晰度",
    );
    aiSeg.lastChild.classList.add("ai-on");
    tools.append(aiSeg);
    if (cap.textContent.trim()) foot.append(cap);
    const live = el("div", "live");
    live.setAttribute("role", "status");
    foot.append(tools, live);
    stage.g = g;
    dlg.append(bar, stage, foot, bar4);
    const crop = mode !== "side" && cut,
      nz = x => {
        const [a, b] = nat(x),
          q = crop && cut[g.items.indexOf(x)];
        return q ? [a * (q[2] - q[0]), b * (q[3] - q[1])] : [a, b];
      };
    const long = !pair && nat(vis[0])[0] / nat(vis[0])[1] < 0.45,
      area = z => z.reduce((s, v) => s + v[0] * v[1], 0);
    // 按钮放下面、放右边各算一次，哪边图更大就用哪边
    dress(g);
    const wide = innerWidth > 900;
    dlg.classList.toggle("right", wide && long);
    if (opening) {
      bar.lastChild.autofocus = true;
      dlg.showModal();
    }
    let W = stage.clientWidth - 20,
      H = stage.clientHeight - 4;
    const base = mode === "flip" && same ? [g.items[0]] : vis;
    let [sz, col] = fit(base, W, H, nz);
    if (wide && !long) {
      // 右栏宽度由 CSS 决定，舞台占满其余空间。直接计算，避免切换两次网格来测量。
      const rem = parseFloat(getComputedStyle(document.documentElement).fontSize),
        W2 = Math.round(dlg.clientWidth - rem * Number(getComputedStyle(dlg).getPropertyValue("--ggv-side-rem"))) - 20,
        H2 = dlg.clientHeight - 20,
        [s2, c2] = fit(base, W2, H2, nz);
      if (area(s2) > area(sz) * 1.05) {
        dlg.classList.add("right");
        [W, H, sz, col] = [W2, H2, s2, c2];
      }
    }
    if (long) {
      const [a, b] = nat(vis[0]),
        w = Math.min(W, a, 720);
      sz = [[w, (w * b) / a]];
    } // 长截图按宽度显示，上下滚动
    stage.classList.toggle("long", long);
    if (long) {
      stage.tabIndex = 0;
      stage.setAttribute("aria-label", "长图，可上下滚动");
    }
    stage.classList.toggle("col", col);
    stage.classList.toggle("low", !col && !long && Math.min(...sz.map(v => v[1])) < 180);
    // 单独看也不用放大（或是矢量图）就不给 AI 选项；按单张能放多大算，同一组换查看方式时按钮不会时有时无
    const big = pair && vis.some(x => nat(x)[0] * nat(x)[1] > 3e6); // 对照图很大时本来就清楚
    const all = mode === "flip" ? g.items : vis,
      soft =
        can !== false &&
        !big &&
        all.every(readable) &&
        g.items.some(x => {
          const [a, b] = nz(x);
          return !isPx(x) && x.i.naturalWidth && !isSvg(x) && (long ? sz[0][0] / a : Math.min(W / a, H / b, 4)) * devicePixelRatio > 1.25;
        });
    // 触屏没有悬停预热。先按原尺寸预留按钮位置，等图片飞入后再探测 WebGL。
    // 只有检测成功才能点增强，切图或退出后不再修改旧工具栏。
    const hideAI = () => {
      aiSeg.hidden = true;
      aiSeg.style.display = "none";
    };
    if (!soft) hideAI();
    else if (can == null) {
      aiSeg.inert = true;
      aiSeg.style.visibility = "hidden";
      requestAnimationFrame(() => calm(() => {
        if (my !== turn || !dlg.open || dlg.classList.contains("bye")) return;
        if (!canAI()) return hideAI();
        aiSeg.inert = false;
        aiSeg.style.visibility = "";
      }));
    }
    // 图片元素按地址留着反复用：已经解码好，重画、换清晰度时不会闪一下空白
    const pic = (x, u, tag2) => {
      const k = (tag2 || "") + u;
      if (!kept.has(k)) {
        const i = new Image();
        i.src = u;
        kept.set(k, i);
        if (kept.size > 12) kept.delete(kept.keys().next().value);
      }
      const i = kept.get(k);
      i.alt = tag2 ? "" : x.i.alt;
      i.className = isPx(x) ? "px" : "";
      i.removeAttribute("slot");
      return i;
    };
    const show = (x, u) => {
      if (!crop) return pic(x, u);
      const c = el("canvas", isPx(x) ? "px" : ""),
        i = pic(x, u, "裁"),
        q = cut[g.items.indexOf(x)];
      c.setAttribute("role", "img");
      c.setAttribute("aria-label", x.i.alt); // 只画两张共同的部分
      const paint = () => {
        const w = i.naturalWidth,
          h = i.naturalHeight,
          k = Math.max(1, Math.ceil(1200 / w));
        c.width = w * (q[2] - q[0]) * k;
        c.height = h * (q[3] - q[1]) * k;
        const z = c.getContext("2d");
        z.imageSmoothingQuality = "high";
        z.imageSmoothingEnabled = !isPx(x);
        z.drawImage(i, w * q[0], h * q[1], w * (q[2] - q[0]), h * (q[3] - q[1]), 0, 0, c.width, c.height);
      };
      i.complete && i.naturalWidth ? paint() : i.addEventListener("load", paint, { once: true });
      return c;
    };
    const rawUrl = x => x.i.currentSrc || x.i.src,
      pics = vis.map(x => show(x, (ai && soft && pair && made.get(rawUrl(x))) || rawUrl(x)));
    const swap = async (n, u) => {
      if (pics[n] === kept.get(u)) return; // 已经是这张（再点一次「AI 增强」）：pic() 会清掉 slot，图就从滑块里消失
      await pic(vis[n], u, crop ? "裁" : "")
        .decode()
        .catch(() => {});
      if (my !== turn) return;
      const p = show(vis[n], u);
      if (p !== pics[n]) {
        if (pics[n].slot) p.slot = pics[n].slot;
        pics[n].replaceWith(p);
        pics[n] = p;
      }
    }; // 解码好再换上
    const tag = (t, r) => el("span", "tag" + (r ? " r" : ""), t);
    if (mode === "slide") {
      const f = el("figure"),
        s = el("img-comparison-slider");
      f.style.cssText = s.style.cssText = `width:${sz[0][0]}px;height:${sz[0][1]}px`;
      pics.forEach((p, n) => {
        p.slot = n ? "second" : "first";
        s.append(p);
      });
      const h = el("span", "gg-compare-handle");
      h.slot = "handle";
      s.append(h);
      s.setAttribute("aria-label", "左右拖动比较");
      // 右边那张只露出分隔线右侧，透明的地方才不会漏出来。点一下时库会让左图用 100 毫秒滑过去，右图照样慢慢跟上，不然中间露出黑幕
      const cut2 = () => {
        const t = s.shadowRoot?.getElementById("first")?.style.getPropertyValue("--transition-time") || "";
        f.style.setProperty("--slide", /^[\d.]+m?s$/.test(t) ? t : "0s"); // 拖动、按键时是 var(…)，即不过渡
        f.style.setProperty("--at", (s.value ?? 50) + "%");
      };
      s.addEventListener("slide", cut2);
      f.classList.add("md-typeset");
      f.append(s, tag(vis[0].label), tag(vis[1].label, true));
      // 点过滑块后焦点在它上面，←→ 仍然换组；按 Tab 选中它时才移动滑块（按住 Shift 也行）。要抢在滑块库之前
      f.addEventListener("pointerdown", () => (hand = true), true);
      f.addEventListener(
        "keydown",
        e => {
          const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
          if (e.key === "Tab") hand = false;
          if (!d || !hand || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
          e.preventDefault();
          e.stopPropagation();
          go(d);
        },
        true,
      );
      stage.append(f);
      if (!customElements.get("img-comparison-slider")) {
        const t = setTimeout(() => my === turn && say("滑块加载中……"), 400);
        loadCmp().then(
          () => {
            clearTimeout(t);
            if (my === turn && bar4.textContent === "滑块加载中……") hush();
          },
          () => {
            clearTimeout(t);
            if (my === turn) {
              mode = "flip";
              chosen = true;
              draw("切换");
            }
          },
        );
      }
    } else
      pics.forEach((p, n) => {
        const f = el("figure");
        f.style.cssText = `width:${sz[n][0]}px;height:${sz[n][1]}px`;
        f.append(p);
        if (vis[n].label) f.append(tag(vis[n].label));
        stage.append(f);
        if (mode === "flip") {
          f.style.cursor = "pointer";
          f.onclick = () => {
            shown++;
            draw("切换");
          };
        }
      });
    if (mode === "flip") say(matchMedia("(hover: hover)").matches ? "点图片或按 ↑ ↓ 切换" : "点图片切换", true);
    if (crop) calm(() => my === turn && say(`两张图${looks === 2 ? "裁切" : "位置"}不同，已自动对齐并裁掉多出的边`, true));
    const run = job => {
      if (/^没能/.test(bar4.textContent)) hush();
      busy(true);
      job.then(
        () => {
          if (my === turn) busy(false);
        },
        e => {
          if (my === turn) {
            busy(false);
            if (ai) say("没能增强：" + e.message);
            strips?.disconnect();
            strips = null;
            stage.querySelectorAll(".strip").forEach(d => d.remove());
          }
        },
      );
    };
    const grow1 = () => run(enhanceStrips(vis[0].i, stage.firstChild, stage, () => my === turn && dlg.open));
    if (ai && soft)
      pair
        ? run(
            Promise.all(
              vis.map((x, n) =>
                enhance(x.i).then(u => {
                  made.set(rawUrl(x), u);
                  return my === turn && swap(n, u);
                }),
              ),
            ),
          )
        : grow1();
    // 同一组重画（换清晰度、转屏）时，滚动位置和分隔线留在原处
    if (last?.g === g) {
      stage.scrollTop = last.y * stage.scrollHeight;
      const s = stage.querySelector("img-comparison-slider");
      if (s && last.v != null) {
        s.value = last.v;
        s.parentNode.style.setProperty("--at", last.v + "%");
      }
    }
    stage.view = {
      vis,
      cut: vis.map(x => (crop ? cut[g.items.indexOf(x)] : [0, 0, 1, 1])),
      slide: mode === "slide",
      figs: [...stage.querySelectorAll(":scope > figure")],
    };
    if (mode === "slide") {
      const s = stage.querySelector("img-comparison-slider"),
        mine = () => my === turn && dlg.open && !dlg.classList.contains("bye");
      for (const n of ["pointerdown", "keydown"]) s.addEventListener(n, () => (toured = g));
      if (al) calm(() => mine() && guide(g, s, s.parentNode, crop ? cut : [[0, 0, 1, 1], [0, 0, 1, 1]], mine));
    }
    if (keep !== mode) mode = keep; // 这一组不能用滑块，下一组仍用
    const name1 = { side: "并排", slide: "滑块", flip: "切换" }[focus] || focus;
    const want =
      focus &&
      (focus === "img-comparison-slider"
        ? dlg.querySelector(focus)
        : [...dlg.querySelectorAll("button")].find(
            b => b.dataset.k === focus || b.textContent === name1 || (name1 === "AI" && b.classList.contains("ai-on")),
          ));
    const target = want || bar.lastChild;
    if (document.activeElement !== target) target.focus({ preventScroll: true });
  }
  // 这一组的图下载、解码好以后按真实大小重排；顺便先下载后一组
  function ready(g) {
    const preload = (x, current) => {
      x.i.loading = "eager";
      window.ggPreloadJxl?.(x.i, current);
    };
    g.items.forEach(x => preload(x, true));
    groups[groups.indexOf(g) + 1]?.items.forEach(x => preload(x, false));
    if (g.items.every(x => x.i.complete && x.i.naturalWidth)) return;
    Promise.all(
      g.items.map(x =>
        x.i.naturalWidth
          ? 0
          : new Promise(ok => {
              x.i.addEventListener("load", ok, { once: true });
              setTimeout(ok, 30000);
            }),
      ),
    ).then(() => calm(() => dlg.open && groups[at] === g && draw("")));
  }
  function go(d) {
    const n = at + d;
    if (n < 0 || n >= groups.length) return;
    at = n;
    shown = 0;
    toured = null;
    draw(d > 0 ? "next" : "prev");
    hole(thumbs());
    ready(groups[at]);
  }
  function open(a) {
    at = groups.findIndex(g => g.items.some(x => x.a === a));
    if (at < 0) return false;
    if (dlg.open) {
      flight?.end();
      dlg.open && dlg.close();
    }
    dlg.classList.remove("bye"); // 上一次还在收尾
    opener = a;
    toured = null;
    const g = groups[at];
    shown = g.items.findIndex(x => x.a === a);
    if (g.items.length > 1) loadCmp().catch(() => {});
    draw(null, true);
    ready(g);
    dlg.classList.add("in");
    clearTimeout(inT);
    inT = setTimeout(() => dlg.classList.remove("in"), 600);
    fly(true) || hole(thumbs());
    return true;
  }
  // ── 打开、关闭时图片飞过去、飞回来（MD3 的容器变换）──
  // 飞的是图片的替身，大图和正文里的原图先藏起来；一组对照图一起飞，滑块模式下两张从两边飞来合成一张
  const spring = (k, z) => {
    const w = Math.sqrt(k),
      d = w * Math.sqrt(1 - z * z),
      T = 6 / (z * w),
      a = []; // 刚度、阻尼比 → 时长和 linear() 曲线
    for (let i = 0; i <= 40; i++) {
      const t = (i / 40) * T;
      a.push(i === 40 ? 1 : +(1 - Math.exp(-z * w * t) * (Math.cos(d * t) + ((z * w) / d) * Math.sin(d * t))).toFixed(4));
    }
    const e = `linear(${a})`;
    return { duration: Math.round(T * 1000), easing: CSS.supports("transition-timing-function", e) ? e : "cubic-bezier(.2, 0, 0, 1)" };
  };
  const OPEN = spring(380, 0.8),
    SHUT = spring(700, 0.9),
    still = matchMedia("(prefers-reduced-motion: reduce)");
  // 图片在灯箱里时，正文里原来的位置空着；翻到别的组就换成那一组空着
  let holes = [];
  const hole = list => {
    for (const i of holes) if (!list.includes(i)) i.classList.remove("ggv-gone");
    holes = list;
    list.forEach(i => i.classList.add("ggv-gone"));
  };
  const thumbs = () => (groups[at] ? groups[at].items.map(x => x.i) : []);
  const seen = q => q.width > 1 && q.bottom > 0 && q.top < innerHeight && q.right > 0 && q.left < innerWidth;
  // 只给当前指向的、已经加载好的图准备两份替身（顶栏上下各一份）。
  const warm = new Map();
  function proxyImage(src) {
    const img = new Image();
    img.alt = "";
    img.src = src;
    return { img, ready: img.decode().catch(() => {}) };
  }
  function warmFlight(g) {
    warm.clear();
    if (still.matches) return;
    for (const { i } of g.items) {
      if (!i.complete || !i.naturalWidth) continue;
      const src = i.currentSrc || i.src;
      warm.set(i, [proxyImage(src), proxyImage(src)]);
    }
  }
  function fly(on) {
    const v = dlg.querySelector(".stage")?.view;
    if (!v || still.matches || !dlg.animate) return null;
    const list = v.vis.map((x, n) => {
      const f = (v.figs[n] || v.figs[0]).getBoundingClientRect(),
        t = x.i.getBoundingClientRect(),
        q = v.cut[n];
      if (!x.i.complete || !x.i.naturalWidth || !x.i.checkVisibility() || !seen(t) || !seen(f)) return null;
      const W = f.width / (q[2] - q[0]),
        H = f.height / (q[3] - q[1]),
        X = f.left - q[0] * W,
        Y = f.top - q[1] * H; // 整张图放大后的位置（裁掉的边也算上）
      const c = q.slice();
      if (v.slide) {
        const at = dlg.querySelector("img-comparison-slider")?.value ?? 50,
          m = q[0] + ((q[2] - q[0]) * at) / 100;
        n ? (c[0] = m) : (c[2] = m);
      }
      const css = getComputedStyle(x.i),
        rs = parseFloat(css.borderTopLeftRadius) || 0,
        cover = css.objectFit === "cover" && Math.max(t.width / W, t.height / H), // 正文里裁掉了边的图：等比缩放，多出的边也裁掉
        kx = cover || t.width / W,
        ky = cover || t.height / H,
        ex = (W - t.width / kx) / 2,
        ey = (H - t.height / ky) / 2,
        rb = v.slide ? 0 : 8;
      // 带底色的标志按外框和内边距一起插值，避免把图案拉伸到整个底板上。
      const logo = x.i.hasAttribute("data-logo-bg");
      return {
        x,
        W,
        H,
        small: {
          transform: logo
            ? `translate(${t.left}px,${t.top}px) scale(1,1)`
            : `translate(${t.left - ex * kx}px,${t.top - ey * ky}px) scale(${kx},${ky})`,
          ...(logo && { width: `${t.width}px`, height: `${t.height}px`, padding: css.padding, backgroundColor: css.backgroundColor }),
          clipPath: `inset(${ey}px ${ex}px ${ey}px ${ex}px round ${rs / kx}px / ${rs / ky}px)`,
        },
        big: {
          transform: `translate(${X}px,${Y}px) scale(1,1)`,
          clipPath: `inset(${c[1] * H}px ${(1 - c[2]) * W}px ${(1 - c[3]) * H}px ${c[0] * W}px round ${rb}px / ${rb}px)`,
        },
      };
    });
    if (list.some(x => !x)) return null; // 有一张不在屏幕里或还没加载好，就只淡入淡出
    const S = on ? OPEN : SHUT,
      air = el("div", "air");
    air.setAttribute("aria-hidden", "true");
    const pending = [];
    function proxy(o, index) {
      const src = o.x.i.currentSrc || o.x.i.src;
      const saved = on && warm.get(o.x.i)?.[index];
      const copy = saved && saved.img.src === src ? saved : proxyImage(src);
      pending.push(copy.ready);
      const i = copy.img;
      i.className = isPx(o.x) ? "px" : "";
      i.style.cssText = `width:${o.W}px;height:${o.H}px;box-sizing:border-box`;
      return i;
    }
    const run = list.map(o => {
      const i = proxy(o, 0);
      air.append(i);
      return i.animate(on ? [o.small, o.big] : [o.big, o.small], { ...S, fill: "both" });
    });
    // 灯箱盖在整页上面，顶栏挡不住飞行的图片：图片越过顶栏下沿的部分不画，看上去从顶栏下面过去。
    // 这条线在背景最黑的那一小段时间里移动，图片的路线、时长不变。
    // 顶栏下面另放一份同样飞的图片（under），顶栏的毛玻璃才有东西可模糊；下边多留 16px 给模糊取色，被上面那份盖着
    const edge = document.querySelector(".md-header")?.getBoundingClientRect().bottom;
    let under;
    if (edge > 0) {
      const a = { clipPath: "inset(0)" },
        b = { clipPath: `inset(${edge}px 0 0)` },
        o = { duration: S.duration, fill: "both" };
      under = air.cloneNode(false);
      under.append(...list.map(o => proxy(o, 1)));
      under.className = "ggv-under";
      under.style.height = `${edge + 16}px`;
      [...under.children].forEach((i, n) => run.push(i.animate(on ? [list[n].small, list[n].big] : [list[n].big, list[n].small], { ...S, fill: "both" })));
      run.push(air.animate(on ? [b, { ...a, offset: 0.35 }, a] : [a, { ...b, offset: 0.35 }, b], o));
      document.body.append(under);
    }
    warm.clear();
    run.forEach(a => a.pause());
    dlg.append(air);
    if (on) dlg.classList.add("fly", "wait");
    let over, going;
    const me = (flight = {
      on,
      wait: [],
      end() {
        if (over) return;
        over = true;
        run.forEach(a => a.cancel());
        air.remove();
        under?.remove();
        dlg.classList.remove("fly", "wait");
        if (flight === me) flight = null;
        if (me.on) {
          me.wait.forEach(f => f());
          extras(true);
        }
        if (!me.on && dlg.open) dlg.close();
      },
      back() {
        me.on = false;
        if (!going) return me.end();
        dlg.classList.add("bye");
        run.forEach(a => a.reverse());
      },
    });
    // 替身解码好再藏原图，免得闪一下空白
    Promise.race([Promise.all(pending), new Promise(r => setTimeout(r, 120))]).then(() => {
      if (over) return;
      hole(on ? thumbs() : list.map(o => o.x.i));
      dlg.classList.add("fly");
      going = true;
      requestAnimationFrame(() => over || dlg.classList.remove("wait")); // 下一帧再开始渐变：Safari 会把刚才解码的时间也算进去，一上来就半白
      run.forEach(a => a.play());
    });
    Promise.all(run.map(a => a.finished)).then(
      async () => {
        if (me.on) {
          await Promise.race([
            Promise.all([...dlg.querySelectorAll("figure img")].map(i => i.decode().catch(() => {}))),
            new Promise(r => setTimeout(r, 200)),
          ]);
          if (over || !me.on) return over || me.end();
        } else {
          // 先显示原图再撤替身：close 事件来得晚，等它才显示的话，Firefox 会空一帧
          hole([]);
          await Promise.race([Promise.all(list.map(o => o.x.i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 100))]);
        }
        me.end();
      },
      () => {},
    );
    return me;
  }
  // 标签、分隔线不属于图片，不跟着飞：落地后渐显，关闭时先渐隐
  const extras = on => {
    if (still.matches) return;
    const o = { duration: on ? 200 : 100, easing: on ? "ease-out" : "ease-in", fill: on ? "backwards" : "forwards" };
    for (const e of dlg.querySelectorAll(".tag, .gg-compare-handle")) e.animate({ opacity: on ? [0, 1] : [1, 0] }, o);
    for (const e of dlg.querySelectorAll("img-comparison-slider")) {
      const c = dlg.matches(".plate") ? "#5c606b" : "#fff";
      e.animate({ "--divider-color": on ? ["transparent", c] : [c, "transparent"] }, o);
    }
  };
  function shut() {
    if (!dlg.open || dlg.classList.contains("bye")) return;
    if (flight) return flight.back(); // 还在飞进来就原路退回
    dlg.classList.add("bye");
    extras(false);
    if (!fly(false)) (hole([]), setTimeout(() => dlg.close(), still.matches ? 0 : 150));
  }
  dlg.addEventListener("cancel", e => {
    if (!dlg.classList.contains("bye")) {
      e.preventDefault();
      shut();
    }
  }); // 按 Esc 也飞回去，再按一次立刻关
  dlg.addEventListener("close", () => {
    if (dlg.open) return;
    hole([]);
    dlg.classList.remove("in");
    hush();
    flight?.end();
    dlg.classList.remove("bye");
    endGuide?.();
    turn++;
    opener?.isConnected && opener.focus({ preventScroll: true });
    releaseLater();
  });
  const away = t => t && !t.closest("button, a, figure, .cap, .gg-button-group");
  let down;
  dlg.addEventListener("pointerdown", e => {
    down = e.target;
  });
  dlg.addEventListener("click", e => {
    const n = e.target.closest(".gg-lightbox-note");
    if (n) {
      // 编号本身是页内链接。只关闭灯箱，让主题或浏览器处理这一次锚点跳转。
      dlg.close();
    } else if (away(e.target) && away(down)) shut(); // 图片、说明、按钮以外的地方都能点一下退出；从图片上拖出来松手不算
  });
  // ←→ 换组，↑↓ 在切换模式里换修改前、后；空格、回车照常按当前的按钮
  dlg.addEventListener("keydown", e => {
    if (e.target.closest("img-comparison-slider") || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    const x = { ArrowLeft: -1, ArrowRight: 1 }[e.key],
      y = { ArrowUp: -1, ArrowDown: 1 }[e.key];
    if (x) {
      e.preventDefault();
      go(x);
    } else if (y && mode === "flip" && groups[at].items.length > 1) {
      e.preventDefault();
      shown += y + groups[at].items.length;
      draw();
    }
  });
  let x0;
  dlg.addEventListener(
    "touchstart",
    e => {
      x0 =
        e.touches.length === 1 && !e.target.closest("img-comparison-slider, .cap") && visualViewport.scale < 1.05
          ? [e.touches[0].clientX, e.touches[0].clientY]
          : null;
    },
    { passive: true },
  );
  dlg.addEventListener(
    "touchend",
    e => {
      if (!x0) return;
      const t = e.changedTouches[0],
        dx = t.clientX - x0[0];
      if (Math.abs(dx) > 60 && Math.abs(dx) > 2 * Math.abs(t.clientY - x0[1])) go(dx < 0 ? 1 : -1);
    },
    { passive: true },
  );
  addEventListener("beforeprint", release);
  let rt;
  addEventListener("resize", () => {
    release();
    clearTimeout(rt);
    rt = setTimeout(() => dlg.open && draw(), 150);
  });
  addEventListener(
    "click",
    e => {
      const a = e.target.closest?.("article a.glightbox");
      if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
      scan();
      if (open(a)) {
        e.preventDefault();
        e.stopImmediatePropagation();
      }
    },
    true,
  );

  // 鼠标移到图片上、手指按下或键盘聚焦时，提前对齐图片，空闲时检测 WebGL。
  for (const t of ["pointerover", "pointerdown", "focusin"])
    addEventListener(
      t,
      e => {
        const a = e.target.closest?.("article a.glightbox");
        if (!a || dlg.open || a === hot) return;
        hot = a;
        scan();
        const g = groups.find(g => g.items.some(x => x.a === a));
        if (g) plate(g);
        if (g && e.pointerType !== "touch") warmFlight(g);
        if (g && alike(g) && g.items.every(x => x.i.naturalWidth && readable(x))) align(g);
        prepare(e.pointerType === "touch");
      },
      { passive: true },
    );

  if (window.document$)
    document$.subscribe(() => {
      release();
      if (dlg.open) {
        flight?.end();
        dlg.open && dlg.close();
      }
      endGuide?.();
      stopWorker();
      kept.clear();
      groups = [];
      opener = null;
      dlg.replaceChildren();
    }); // 换页时（浏览器后退）关掉
})();
