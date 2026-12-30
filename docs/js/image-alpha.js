// 正文图片带透明通道（多半是标志、图标）时不切圆角，样式见 css/md3.css「图片」一节。
// 登记在 media/image-sizes.csv 的图，构建时 scripts/sitebuild/image_attrs.py 已经写好（带 data-gg-alpha），这里跳过；
// 只查没登记的：新图忘了登记，或本机找不到原件。
// SVG 在 CSS 里直接按扩展名处理；位图（JXL、WebP、AVIF、PNG）加载后在这里抽查像素：
// 缩到 32×32 画到画布上，有一个像素不是完全不透明，就给图片加上 gg-alpha。
// 很小的图（旗帜、图标）也不切：圆角几乎和图一样大，切掉一大块。直接看原图大小，不用下载来查。
// 结果按图片地址记在 localStorage，下次打开页面时加载前就加上，不会先圆后方地跳一下。
// 图床 media.gledos.science 允许跨域读取（Access-Control-Allow-Origin: *）。浏览器解不了的格式查不了，就保持圆角。
(function () {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  var SELECTOR = ".md-typeset a.glightbox > img:not([src$='.svg'], [src*='.svg#'])";
  var KEY = "gg-image-alpha";
  var MAX_ENTRIES = 2000;
  var cache = {};
  try { cache = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { cache = {}; }

  function save() {
    try {
      var keys = Object.keys(cache);
      if (keys.length > MAX_ENTRIES) keys.slice(0, keys.length - MAX_ENTRIES).forEach(function (k) { delete cache[k]; });
      localStorage.setItem(KEY, JSON.stringify(cache));
    } catch (e) { /* 存不下就算了，下次重新查 */ }
  }

  function hasAlpha(source, w, h) {
    var canvas = document.createElement("canvas");
    canvas.width = Math.min(32, w); canvas.height = Math.min(32, h);
    var ctx = canvas.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
    var data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    for (var i = 3; i < data.length; i += 4) if (data[i] < 255) return true;
    return false;
  }

  function tiny(img) { return img.naturalWidth > 0 && Math.min(img.naturalWidth, img.naturalHeight) <= 64; }

  function check(img) {
    if (tiny(img)) { img.classList.add("gg-alpha"); return; }
    var key = img.getAttribute("src");
    if (!key) return;
    if (key in cache) { img.classList.toggle("gg-alpha", cache[key]); return; }
    var url = img.currentSrc || img.src;
    var done = function (alpha) {
      cache[key] = alpha; save();
      img.classList.toggle("gg-alpha", alpha);
    };
    if (!window.createImageBitmap || !window.fetch) return;
    fetch(url, { mode: "cors" })
      .then(function (r) { return r.ok ? r.blob() : Promise.reject(); })
      .then(function (blob) { return createImageBitmap(blob); })
      .then(function (bitmap) { done(hasAlpha(bitmap, bitmap.width, bitmap.height)); bitmap.close && bitmap.close(); })
      .catch(function () { /* 读不了就保持圆角 */ });
  }

  function scan() {
    document.querySelectorAll(SELECTOR).forEach(function (img) {
      if (img.dataset.ggAlpha) return;
      var key = img.getAttribute("src");
      if (key in cache) img.classList.toggle("gg-alpha", cache[key] || tiny(img));
      img.dataset.ggAlpha = "1";
      if (img.complete && img.naturalWidth) check(img);
      img.addEventListener("load", function () { check(img); });
    });
  }

  if (window.document$) window.document$.subscribe(scan);
  else document.addEventListener("DOMContentLoaded", scan);
})();
