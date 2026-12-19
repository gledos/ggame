/*
 * 让不支持 JPEG XL 或 AV1 的浏览器也能看本站的图片和视频；正文图片提前两屏开始下载。
 *
 * - JPEG XL：页面上有 .jxl 图片时加载 jxl-rs-polyfill。浏览器能原生解码时它什么也不做，
 *   也不会下载 WASM；不能时用 WASM 解码成 PNG 显示。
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
  var jxlStarted = false;
  function startJxl() {
    // polyfill 启动后用 MutationObserver 处理之后换进来的图片，所以只需启动一次
    if (jxlStarted) return;
    if (!document.querySelector('img[src$=".jxl"], a[href$=".jxl"], source[srcset*=".jxl"]')) return;
    jxlStarted = true;
    import(JXL + "jxl-polyfill.js")
      .then(function (mod) {
        return new mod.JXLPolyfill({ wasmUrl: JXL + "jxl_wasm_bg.wasm", handleCSSBackgrounds: false }).start();
      })
      .catch(function (err) { console.warn("JPEG XL polyfill 加载失败：", err); });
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
  // 构建时给正文图片加了 loading="lazy"（scripts/image_attrs.py），浏览器自己决定提前多远开始下载，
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

  function start() { preloadImages(); startJxl(); startVideos(); }
  // 开了 navigation.instant 后，点站内链接只替换正文，要在每次换页后重新处理新页面的媒体
  if (window.document$) window.document$.subscribe(start);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
