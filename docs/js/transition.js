// 换页时把当前页面涂黑，新页面到了再淡入，样式见 css/transition.css。
//
// Zensical 的 navigation.instant 在点下站内链接（或浏览器前进、后退）时先发出 location$，
// 再下载新页面；替换好正文后发出 document$。这里在两者之间：
// - location$ 之后 REDACT_DELAY 毫秒新页面还没到，就把当前正文屏幕里随机一部分词和媒体涂黑（暗色下涂成浅灰），
//   并让新正文到时淡入（gg-faded）。新页面来得更快时什么也不做，直接换上。
// - 黑条涂完再过一会儿（开始涂黑后 LOADING_DELAY 毫秒）还没到，旧正文连同黑条淡出，换成 MD3 Expressive 的
//   加载动画（.gg-loading，样式在 css/transition.css，形状由下面的 morphKeyframes() 现算）。
// - document$：旧正文连同黑条一起被换掉。新正文的淡入动画播完后再去掉 gg-faded，中途去掉会打断动画。
// 只在同一页里跳小节（地址只有 # 后面不同）时什么也不做。
(function () {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  var REDACT_DELAY = 80;  // 毫秒：新页面这么久还没到才开始涂黑
  var SWEEP = 650;         // 毫秒：黑条从第一条扫到底部用的时间
  var LOADING_DELAY = 1500; // 毫秒：从开始涂黑算起；黑条最晚约 1050 毫秒涂完，再停一下
  var MAX_BARS = 800;      // 黑条数量上限，太长的表格之类不至于卡
  var FADE_IN = 160;       // 毫秒，和 transition.css 里 gg-fade-in 的时长一致（只用于保底定时器）
  var root = document.documentElement;
  var MEDIA = "img, video, iframe, canvas, object, embed, .mermaid";

  // ── 随机挑要涂黑的词 ─────────────────────────────────────────────────
  // 用浏览器自带的分词（Intl.Segmenter，中文也能分词），所以不会只涂半个词。
  // 每个词有 START_CHANCE 的机会开始涂，涂了之后下一个词有 GO_ON_CHANCE 的机会接着涂，
  // 碰到标点就停；平均每段两三个词，大约涂掉三分之一的文字。
  var START_CHANCE = 0.2;
  var GO_ON_CHANCE = 0.55;
  var MEDIA_CHANCE = 0.5;  // 每张图片、每段视频被涂黑的机会
  var segmenter = window.Intl && Intl.Segmenter ? new Intl.Segmenter(root.lang || "zh", { granularity: "word" }) : null;

  function segments(text) {
    if (segmenter) {
      return Array.from(segmenter.segment(text), function (s) {
        return { start: s.index, end: s.index + s.segment.length, word: s.isWordLike, space: !s.segment.trim() };
      });
    }
    // 不支持分词的旧浏览器：英文按单词，中文两个字一段
    var out = [], re = /[A-Za-z0-9\u00C0-\u024F'’-]+|[\u3400-\u9FFF\uF900-\uFAFF]{1,2}|\s+|[^]/g, m;
    while ((m = re.exec(text))) out.push({ start: m.index, end: m.index + m[0].length, word: /[\w\u3400-\u9FFF]/.test(m[0]), space: !m[0].trim() });
    return out;
  }

  // 返回要涂黑的几段：[[起点, 终点], …]（按字符位置）
  function pickRuns(text) {
    var runs = [], run = null;
    segments(text).forEach(function (s) {
      if (s.word) {
        if (run && Math.random() < GO_ON_CHANCE) run[1] = s.end;
        else if (Math.random() < START_CHANCE) runs.push(run = [s.start, s.end]);
        else run = null;
      } else if (!s.space) {
        run = null;  // 标点：这一段到此为止
      }
      // 空格（英文词之间）：不打断，下一个词接着涂时连空格一起涂
    });
    return runs;
  }

  // ── 量出屏幕里要涂的词、媒体 ─────────────────────────────────────────
  function measure(content, top, bottom) {
    var lines = [], media = [];
    var walker = document.createTreeWalker(content, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode: function (node) {
        if (node.nodeType === Node.TEXT_NODE) {
          return node.data.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
        }
        var rect = node.getBoundingClientRect();
        // 行内元素（链接、加粗）的框只代表它所在的行，里面可能包着一张大图，不能按框跳过
        var inline = getComputedStyle(node).display === "inline";
        if (!inline && (!rect.width || !rect.height || rect.bottom < top || rect.top > bottom)) return NodeFilter.FILTER_REJECT;
        // 媒体整块涂黑，不再往里看；小图标（脚注的外链图标之类）当文字处理，跳过
        var isMedia = node.matches(MEDIA) || (node.tagName === "svg" && rect.width >= 40 && rect.height >= 40);
        if (isMedia) {
          if (rect.width && rect.height && rect.bottom > top && rect.top < bottom && Math.random() < MEDIA_CHANCE) media.push(rect);
          return NodeFilter.FILTER_REJECT;
        }
        return NodeFilter.FILTER_SKIP;
      },
    });
    var range = document.createRange();
    for (var node = walker.nextNode(); node && lines.length < MAX_BARS * 2; node = walker.nextNode()) {
      // 随机挑几段词，量出每段占的位置（一段跨行时有好几个框）
      pickRuns(node.data).forEach(function (run) {
        range.setStart(node, run[0]);
        range.setEnd(node, run[1]);
        var rects = range.getClientRects();
        for (var i = 0; i < rects.length; i++) {
          var r = rects[i];
          if (r.width > 1 && r.bottom > top && r.top < bottom) lines.push({ left: r.left, right: r.right, top: r.top, bottom: r.bottom });
        }
      });
    }
    // 紧挨着的两段（一段词跨了链接、加粗的边界）合成一条；隔开的词保持分开
    lines.sort(function (a, b) { return a.top - b.top || a.left - b.left; });
    var merged = [];
    lines.forEach(function (r) {
      var last = merged[merged.length - 1];
      if (last && Math.abs(last.top - r.top) < 4 && Math.abs(last.bottom - r.bottom) < 6 && r.left - last.right < 2 && r.left >= last.left) {
        last.right = Math.max(last.right, r.right);
        last.top = Math.min(last.top, r.top);
        last.bottom = Math.max(last.bottom, r.bottom);
      } else {
        merged.push(r);
      }
    });
    return { lines: merged, media: media };
  }

  // ── 涂黑 ─────────────────────────────────────────────────────────────
  function redact(content) {
    var header = document.querySelector(".md-header");
    var top = header ? Math.max(0, header.getBoundingClientRect().bottom) : 0;
    var bottom = innerHeight;
    var found = measure(content, top, bottom);
    if (getComputedStyle(content).position === "static") content.style.position = "relative";
    var box = content.getBoundingClientRect();
    var overlay = document.createElement("div");
    overlay.className = "gg-redact";
    // 从第一条可见黑条起扫，避免页首有大块留白时在空白处等几百毫秒。
    var first = bottom;
    found.lines.concat(found.media).forEach(function (r) { first = Math.min(first, r.top); });
    top = Math.max(top, first);
    var height = Math.max(1, bottom - top), html = "";

    function bar(r, extra, minHeight) {
      // 文字行的框比字高一点，上下各收一点，看起来更像涂在字上
      var pad = minHeight ? 0 : Math.min(2, (r.bottom - r.top) * 0.08);
      var delay = Math.max(0, (r.top - top) / height) * SWEEP + Math.random() * 24;
      var duration = 160 + Math.min(1, (r.right - r.left) / Math.max(1, box.width)) * 200;
      return '<span class="gg-bar' + extra + '" style="left:' + (r.left - box.left).toFixed(1) + "px;top:"
        + (r.top - box.top + pad).toFixed(1) + "px;width:" + (r.right - r.left).toFixed(1) + "px;height:"
        + Math.max(2, r.bottom - r.top - 2 * pad).toFixed(1) + "px;animation-delay:" + Math.round(delay)
        + "ms;animation-duration:" + Math.round(duration) + 'ms"></span>';
    }
    found.media.forEach(function (r) { html += bar(r, " gg-media", true); });
    found.lines.slice(0, MAX_BARS).forEach(function (r) { html += bar(r, ""); });
    overlay.innerHTML = html;
    content.append(overlay);
  }

  // ── 换页 ─────────────────────────────────────────────────────────────
  var path = location.pathname;
  var redactTimer, loadingTimer, cleanupTimer, fallbackTimer;
  var pendingContent; // 即时导航开始时的正文，换页成功后应已离开文档

  // ── 加载动画的形状 ───────────────────────────────────────────────────
  // 每种形状是一条极坐标曲线：r(θ) = a + b·cos(nθ) + c·cos(2nθ)，n 是有几个角。
  // 都按相同的角度取点，两种形状的点一一对应，clip-path 才能平滑变形。
  // 系数按 @alerix/m3-loading-indicator 1.0.5（Apache-2.0，移植自 Google 的 material-components-android）
  // 里的七种形状拟合，1 是图形半径；弹簧会冲过头，所以只画到方框的 40%，四周留空。
  var SHAPES = [
    [10, 0.909, 0.11, 0.006],   // 柔和星芒
    [9, 0.977, 0.043, -0.004],  // 九瓣饼干
    [5, 0.973, 0.067, 0.008],   // 五边形
    [2, 0.915, 0.088, -0.014],  // 药丸
    [8, 0.919, 0.075, 0.005],   // 太阳
    [4, 0.923, 0.142, -0.016],  // 四瓣饼干
    [2, 0.855, 0.128, 0.014],   // 椭圆
  ];
  var POINTS = 120;

  function morphKeyframes() {
    return SHAPES.concat([SHAPES[0]]).map(function (s, i) {
      var points = [];
      for (var k = 0; k < POINTS; k++) {
        var t = k / POINTS * 2 * Math.PI;
        var r = 40 * (s[1] + s[2] * Math.cos(s[0] * t) + s[3] * Math.cos(2 * s[0] * t));
        points.push((50 + r * Math.cos(t)).toFixed(1) + "% " + (50 + r * Math.sin(t)).toFixed(1) + "%");
      }
      return (i / SHAPES.length * 100).toFixed(3) + "%{clip-path:polygon(" + points + ")}";
    }).join("");
  }

  function addMorph() {
    if (document.getElementById("gg-loading-morph")) return;
    var style = document.createElement("style");
    style.id = "gg-loading-morph";
    style.textContent = "@keyframes gg-loading-morph{" + morphKeyframes() + "}";
    document.head.append(style);
  }

  // 按钮里的加载动画（样式是 css/images.css 的 .gg-btn-loading）：图片查看器的「AI 增强」、视频和音频的播放按钮共用。
  // 返回加进按钮的元素，用完由调用方移除
  window.ggBtnLoading = function (button) {
    addMorph();
    var box = document.createElement("span");
    box.className = "gg-btn-loading";
    box.setAttribute("aria-hidden", "true");
    box.innerHTML = "<span><span></span></span>";
    button.append(box);
    return box;
  };

  function showLoading(content) {
    if (!content.isConnected) return;
    addMorph();
    var loading = document.createElement("div");
    loading.className = "gg-loading";
    loading.setAttribute("aria-hidden", "true");
    loading.innerHTML = "<span><span></span></span>";
    content.append(loading);
    content.classList.add("gg-waiting");
    window.ggAnnounce?.("正在加载");
  }

  function reset() {
    clearTimeout(redactTimer);
    clearTimeout(loadingTimer);
    clearTimeout(cleanupTimer);
    clearTimeout(fallbackTimer);
    fallbackTimer = null;
    pendingContent = null;
    root.classList.remove("gg-faded");
    var old = document.querySelector(".md-content.gg-redacting");
    if (old) {
      old.classList.remove("gg-redacting", "gg-waiting");
      old.querySelectorAll(":scope > .gg-redact, :scope > .gg-loading").forEach(function (node) { node.remove(); });
    }
  }

  function recover() {
    // 即时导航已经改了地址栏。旧正文仍在时，按当前地址整页请求一次。
    var retry = pendingContent?.isConnected;
    reset();
    if (retry) location.reload();
  }

  function begin(content, instant) {
    reset();
    if (!content) return;
    if (instant) pendingContent = content;
    fallbackTimer = setTimeout(recover, 15000);
    if (root.hasAttribute("data-gg-reduce") || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    redactTimer = setTimeout(function () {
      if (!content.isConnected) return;
      content.classList.add("gg-redacting");
      root.classList.add("gg-faded");
      redact(content);
      loadingTimer = setTimeout(showLoading, LOADING_DELAY, content);
    }, REDACT_DELAY);
  }

  // 慢网下 sitemap 可能还没到，主题尚未接管点击。只为普通的本站页面跳转补上涂黑，
  // 不阻止浏览器导航。取消加载或从往返缓存返回时不能留下黑条。
  window.addEventListener("click", function (event) {
    if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var link = event.target.closest?.("a[href]");
    if (!link || link.hasAttribute("download") || (link.target && link.target !== "_self")) return;
    if (link.origin !== location.origin || link.pathname === location.pathname || !/(?:\.html|\/)$/.test(link.pathname)) return;
    begin(document.querySelector(".md-content"));
  });
  window.addEventListener("pagehide", reset);
  window.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && fallbackTimer) reset();
  });

  if (!window.location$ || !window.document$) return;
  window.location$.subscribe(function (url) {
    if (url.pathname === path) return;
    path = url.pathname;
    var content = document.querySelector(".md-content");
    // 经过一次即时换页后，主题在地址的 hash 变化时会立即滚到目标位置，
    // 正文替换后还会再滚一次。只在下一帧绘制前旧正文仍在时抵消第一次滚动。
    var x = scrollX, y = scrollY;
    requestAnimationFrame(function () {
      if (content?.isConnected && (scrollX !== x || scrollY !== y)) {
        window.scrollTo({ left: x, top: y, behavior: "instant" });
      }
    });
    begin(content, true);
  });

  window.document$.subscribe(function () {
    // 返回的 HTML 缺少正文容器时，主题仍会通知换页完成。
    if (pendingContent?.isConnected) return recover();
    pendingContent = null;
    clearTimeout(fallbackTimer);
    fallbackTimer = null;
    clearTimeout(redactTimer);
    clearTimeout(loadingTimer);
    path = location.pathname;
    if (!root.classList.contains("gg-faded")) return;
    // 换上新页面后浏览器常要忙一阵（排版、运行脚本），动画会推迟开始，
    // 所以等动画真正播完再去掉 gg-faded；定时器只是保底（动画被系统设置关掉时不会有 animationend）
    var content = document.querySelector(".md-content");
    var done = function (e) {
      if (e && (e.target !== content || e.animationName !== "gg-fade-in")) return;  // 正文里其它元素的动画也会冒泡上来
      clearTimeout(cleanupTimer);
      if (content) content.removeEventListener("animationend", done);
      root.classList.remove("gg-faded");
    };
    if (content) content.addEventListener("animationend", done);
    cleanupTimer = setTimeout(done, FADE_IN + 1000);
  });
})();
