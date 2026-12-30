/*
 * 让不支持 JPEG XL 或 AV1 的浏览器也能看本站的图片和视频；正文图片提前两屏开始下载，
 * 内容选项卡里还没显示的图片也提前加载。
 *
 * - JPEG XL：首次遇到 .jxl 图片时检测原生支持。不能解码时才加载 jxl-rs-polyfill 转成 PNG。
 * - AV1 视频（WebM）：浏览器播不了 AV1 时，用 ogv.js 替换 <video>，并补上播放、进度条和时间。
 *
 * 两个库都按版本号放在 media.gledos.science/lib/ 下，不用公共 CDN。
 * 测试回退：在地址后加 ?polyfill=force，视频一律改用 ogv.js 播放。
 */
(function () {
  "use strict";

  var LIB = "https://media.gledos.science/lib/";
  var JXL = LIB + "jxl-rs-polyfill@0.2.0/";
  var OGV = LIB + "ogv@1.9.0/";
  var FORCE = /[?&]polyfill=force\b/.test(location.search);

  // ── JPEG XL ────────────────────────────────────────────────────────────
  const workerUrl = new URL("js/jxl-worker.js", window.__md_scope || location);
  const pending = new Map(), cache = new Map(), urls = new Map();
  const limit = 32 * 1024 * 1024;
  let bytes = 0, worker, active, observer, decoder, probeStarted = false, fallback = false;
  let useWorker = typeof Worker === "function";
  // 灯箱当前组、点到的选项卡 > 视口内 > 灯箱下一组 > 附近一屏。
  const intent = 3, visible = 2, next = 1, nearby = 0;
  const isJxl = img => /\.jxl(?:[?#]|$)/i.test(img.src);

  // 跨页只保留最近使用的 PNG。当前页的 URL 独立持有，避免淘汰时破坏灯箱、对齐或另存图片。
  function show(img, src, blob) {
    if (!img.isConnected || img.src !== src) return;
    if (!urls.has(src)) urls.set(src, URL.createObjectURL(blob));
    img.src = urls.get(src) + new URL(src).hash;
    img.removeAttribute("data-jxl-pending");
    observer?.unobserve(img);
  }

  function requestJxl(img, priority) {
    if (!fallback || !img.isConnected || !isJxl(img)) return;
    const src = img.src;
    if (cache.has(src)) {
      const blob = cache.get(src);
      cache.delete(src);
      cache.set(src, blob);
      return show(img, src, blob);
    }
    if (urls.has(src)) return show(img, src);
    const job = pending.get(src);
    if (job) {
      job.priority = Math.max(priority, job.priority);
      job.images.add(img);
      return;
    }
    pending.set(src, { src, priority, images: new Set([img]) });
    queueMicrotask(pump);
  }

  function finish(job, blob, error) {
    if (job !== active) return;
    clearTimeout(job.timer);
    pending.delete(job.src);
    active = null;
    if (blob) {
      cache.set(job.src, blob);
      bytes += blob.size;
      while (bytes > limit) {
        const key = cache.keys().next().value;
        bytes -= cache.get(key).size;
        cache.delete(key);
      }
      for (const img of job.images) show(img, job.src, blob);
    } else {
      console.warn("JPEG XL 转码失败", job.src, error);
      for (const img of job.images) {
        if (img.src === job.src) img.removeAttribute("data-jxl-pending");
      }
    }
    pump();
  }

  // 无法启动模块 Worker 时仍按需逐张处理。下载期间换页可中止，进入同步 WASM 前再核对一次。
  async function decodeHere(job) {
    try {
      job.controller = new AbortController();
      if (!decoder) {
        const mod = await import(JXL + "jxl-polyfill.js");
        await mod.initWasm(JXL + "jxl_wasm_bg.wasm");
        decoder = mod.decodeJxlToPng;
      }
      if (job !== active) return;
      const res = await fetch(job.src, { signal: job.controller.signal });
      if (!res.ok) throw Error(String(res.status));
      const data = await res.arrayBuffer();
      if (job !== active) return;
      const png = await decoder(new Uint8Array(data));
      finish(job, new Blob([png], { type: "image/png" }));
    } catch (e) {
      finish(job, null, e);
    }
  }

  function disableWorker(error) {
    console.warn("JPEG XL Worker 不可用", error);
    worker?.terminate();
    worker = null;
    useWorker = false;
    if (active) decodeHere(active);
  }

  function pump() {
    if (active) return;
    for (const job of pending.values()) {
      if (!active || job.priority > active.priority) active = job;
    }
    if (!active) return;
    // 单个请求挂起时也要让后面的图有机会显示。
    const job = active;
    job.timer = setTimeout(() => {
      if (active !== job) return;
      cancelDecode();
      finish(job, null, "超时");
    }, 30000);
    if (!useWorker) return decodeHere(job);
    try {
      if (!worker) {
        const w = worker = new Worker(workerUrl, { type: "module" });
        w.onmessage = ({ data }) => {
          if (w !== worker) return;
          if (data.unavailable) disableWorker(data.error);
          else finish(active, data.blob, data.error);
        };
        w.onerror = w.onmessageerror = e => {
          if (w === worker) disableWorker(e.message);
        };
      }
      worker.postMessage({ base: JXL, url: active.src });
    } catch (e) {
      disableWorker(e);
    }
  }

  function cancelDecode() {
    clearTimeout(active.timer);
    active.controller?.abort();
    worker?.terminate();
    worker = null;
  }

  function watchJxl() {
    if ("IntersectionObserver" in window) {
      observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (!entry.isIntersecting) {
            // 快速滚动时丢弃已离开预取范围的候选，保留灯箱和选项卡主动请求的图。
            const job = pending.get(entry.target.src);
            if (job && job !== active && (job.priority === visible || job.priority === nearby)) {
              job.images.delete(entry.target);
              if (!job.images.size) pending.delete(job.src);
            }
            continue;
          }
          const r = entry.boundingClientRect;
          requestJxl(entry.target, r.top < innerHeight && r.bottom > 0 ? visible : nearby);
        }
      }, { rootMargin: innerHeight + "px 0px" });
    }
    for (const img of document.images) {
      if (!isJxl(img) || img.closest("#ggv")) continue;
      img.setAttribute("data-jxl-pending", "");
      if (observer) observer.observe(img);
      else requestJxl(img, nearby);
    }
  }

  function startJxl() {
    if (fallback) {
      observer?.disconnect();
      pending.clear();
      if (active) {
        cancelDecode();
        active = null;
      }
      const live = new Set(Array.from(document.images).filter(img => !img.closest("#ggv")).map(img => img.src.split("#")[0]));
      for (const [src, url] of urls) {
        if (live.has(url)) continue;
        URL.revokeObjectURL(url);
        urls.delete(src);
      }
      watchJxl();
      return;
    }
    if (probeStarted || !Array.from(document.images).some(isJxl)) return;
    probeStarted = true;
    // 0.2.0 自带的检测图被截断，Ladybird 会误入回退。先用 cjxl 无损编码的 1×1 红色像素测试。
    const probe = new Image();
    probe.onload = probe.onerror = () => {
      if (probe.naturalWidth === 1 && probe.naturalHeight === 1) return;
      fallback = true;
      const style = document.createElement("style");
      style.textContent = "img[data-jxl-pending]{opacity:0}";
      document.head.append(style);
      window.ggPreloadJxl = (img, current) => requestJxl(img, current ? intent : next);
      watchJxl();
    };
    probe.src = "data:image/jxl;base64,/woAEBBQXAgIAAEAKABLGIsVwklBTn8A";
  }

  // ── AV1 视频 ───────────────────────────────────────────────────────────
  function webmSource(video) {
    var src = video.getAttribute("src");
    if (src && /\.webm(\?|#|$)/i.test(src)) return src;
    var s = video.querySelector('source[src$=".webm"], source[type="video/webm"]');
    return s ? s.src : null;
  }

  function canPlayAv1(video) {
    return !FORCE && video.canPlayType('video/webm; codecs="av01.0.05M.08, opus"') !== "";
  }

  var ogvReady = null;
  function loadOgv() {
    if (!ogvReady) {
      ogvReady = new Promise(function (resolve, reject) {
        var s = document.createElement("script");
        s.src = OGV + "ogv.js";
        s.onload = function () { window.OGVLoader.base = OGV.replace(/\/$/, ""); resolve(); };
        s.onerror = reject;
        document.head.appendChild(s);
      });
    }
    return ogvReady;
  }

  function time(t) {
    if (!isFinite(t)) return "0:00";
    t = Math.floor(t);
    return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0");
  }

  function addStyle() {
    if (document.getElementById("ogv-style")) return;
    var css = document.createElement("style");
    css.id = "ogv-style";
    css.textContent =
      ".ogv-wrap{position:relative;max-width:100%;background:#000}" +
      ".ogv-wrap ogvjs{display:block;width:100%!important;height:auto!important;aspect-ratio:var(--ogv-ratio,16/9)}" +
      ".ogv-bar{display:flex;gap:.6em;align-items:center;padding:.3em .6em;background:rgba(0,0,0,.75);color:#fff;font-size:.75rem}" +
      ".ogv-bar button{all:unset;cursor:pointer;width:1.6em;text-align:center}" +
      ".ogv-bar input{flex:1;accent-color:var(--md-accent-fg-color,#4cf)}";
    document.head.appendChild(css);
  }

  function replaceWithOgv(video, src) {
    var player = new window.OGVPlayer();
    var wrap = document.createElement("div");
    var bar = document.createElement("div");
    var btn = document.createElement("button");
    var seek = document.createElement("input");
    var clock = document.createElement("span");
    wrap.className = "ogv-wrap";
    bar.className = "ogv-bar";
    btn.type = "button";
    btn.setAttribute("aria-label", "播放");
    btn.textContent = "▶";
    seek.type = "range";
    seek.min = 0;
    seek.step = 0.1;
    seek.value = 0;
    seek.setAttribute("aria-label", "进度");
    clock.textContent = "0:00 / 0:00";
    bar.append(btn, seek, clock);
    wrap.append(player, bar);

    function toggle() { if (player.paused) player.play(); else player.pause(); }
    // OGVPlayer 不一定发出 timeupdate，播放期间逐帧刷新进度和时间
    function tick() {
      if (!seek.matches(":active")) seek.value = player.currentTime;
      clock.textContent = time(player.currentTime) + " / " + time(player.duration);
      if (!player.paused && !player.ended) requestAnimationFrame(tick);
    }
    function sync() {
      btn.textContent = player.paused ? "▶" : "❚❚";
      btn.setAttribute("aria-label", player.paused ? "播放" : "暂停");
      tick();
    }
    btn.addEventListener("click", toggle);
    player.addEventListener("click", toggle);
    player.addEventListener("play", sync);
    player.addEventListener("playing", sync);
    player.addEventListener("pause", sync);
    player.addEventListener("ended", sync);
    player.addEventListener("loadedmetadata", function () {
      seek.max = player.duration || 0;
      if (player.videoWidth && player.videoHeight) wrap.style.setProperty("--ogv-ratio", player.videoWidth + "/" + player.videoHeight);
      clock.textContent = "0:00 / " + time(player.duration);
    });
    player.addEventListener("timeupdate", tick);
    player.addEventListener("seeked", tick);
    seek.addEventListener("change", function () { player.currentTime = Number(seek.value); tick(); });

    player.src = src;
    player.load();
    video.replaceWith(wrap);
  }

  function startVideos() {
    var pending = [];
    document.querySelectorAll("video").forEach(function (video) {
      var src = webmSource(video);
      if (src && !canPlayAv1(video)) pending.push([video, src]);
    });
    if (!pending.length) return;
    addStyle();
    loadOgv()
      .then(function () { pending.forEach(function (p) { replaceWithOgv(p[0], p[1]); }); })
      .catch(function (err) { console.warn("ogv.js 加载失败：", err); });
  }

  // ── 提前两屏下载图片 ───────────────────────────────────────────────────
  // 构建时给正文图片加了 loading="lazy"（scripts/sitebuild/image_attrs.py），浏览器自己决定提前多远开始下载，
  // 有时要快滚到才开始。这里在图片离屏幕还有两屏时就把它改成 eager，让它马上开始下载。
  var preloader = "IntersectionObserver" in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.loading = "eager";
      preloader.unobserve(entry.target);
    });
  }, { rootMargin: "200% 0px" }) : null;

  function preloadImages() {
    if (!preloader) return;
    preloader.disconnect();  // 换页后旧正文的图片已经不在了
    document.querySelectorAll('.md-content img[loading="lazy"], .md-content iframe[loading="lazy"]').forEach(function (el) {
      preloader.observe(el);
    });
  }

  // ── 选项卡里的图片 ─────────────────────────────────────────────────────
  // 没选中的选项卡是 display: none，里面的图片要等切过去才开始加载，切换时会空一下、版面跟着跳。
  // 所以选项卡快到屏幕里时，先把点一下就会看到的图片加载好；鼠标移到标签上、手指按下、键盘聚焦时再补一次。
  // 嵌套的选项卡只加载每个子选项卡的第一张，切过去后它自己进入屏幕，再加载其余的。
  // decoding 改成 sync：异步解码时，已经下载好的图片刚显示出来也会先空一帧。
  function preloadTab(block, targeted) {
    if (!block) return;
    block.querySelectorAll("img").forEach(function (img) {
      for (var inner = img.closest(".tabbed-block"); inner && inner !== block; inner = inner.parentElement.closest(".tabbed-block")) {
        if (inner.previousElementSibling) return;
      }
      if (targeted) requestJxl(img, intent);
      img.decoding = "sync";
      img.loading = "eager";
    });
  }

  function tabBlock(target) {
    var label = target.closest && target.closest(".tabbed-labels > label");
    if (!label) return null;
    var index = Array.prototype.indexOf.call(label.parentElement.children, label);
    return label.closest(".tabbed-set").querySelector(":scope > .tabbed-content").children[index];
  }
  ["pointerover", "pointerdown", "focusin"].forEach(function (type) {
    document.addEventListener(type, function (e) { preloadTab(tabBlock(e.target), true); }, { passive: true });
  });

  var tabWatcher = "IntersectionObserver" in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      tabWatcher.unobserve(entry.target);
      entry.target.querySelectorAll(":scope > .tabbed-content > .tabbed-block").forEach(block => preloadTab(block));
    });
  }, { rootMargin: "50% 0px" }) : null;

  function watchTabs() {
    if (!tabWatcher) return;
    tabWatcher.disconnect();
    if (navigator.connection && navigator.connection.saveData) return;  // 开了省流量：只在碰到标签时加载
    document.querySelectorAll(".md-content .tabbed-set").forEach(function (set) {
      if (set.querySelector("img")) tabWatcher.observe(set);
    });
  }

  function start() { preloadImages(); watchTabs(); startJxl(); startVideos(); }
  // 开了 navigation.instant 后，点站内链接只替换正文，要在每次换页后重新处理新页面的媒体
  if (window.document$) window.document$.subscribe(start);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
