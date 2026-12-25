// 侧边栏旁边的提示框默认绕开侧边栏排版（过了侧边栏后铺满整行）。
// 但如果侧边栏下方的文字都很短、用不到右边让出来的宽度（包括文字在侧边栏旁边就结束的情况），
// 绕排只会让框的右下角伸出去、空着一截。这时改为整块收窄（sidebar-narrow），框停在侧边栏左边。
(function () {
  "use strict";

  var BOXES = "details:not(.inline), .admonition:not(.inline)";

  // 侧边栏底边以下的文字，最右伸到哪里
  function rightmostTextBelow(box, y) {
    var right = -Infinity;
    var walker = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
    var range = document.createRange();
    for (var node = walker.nextNode(); node; node = walker.nextNode()) {
      if (!node.textContent.trim()) continue;
      range.selectNodeContents(node);
      var rects = range.getClientRects();
      for (var i = 0; i < rects.length; i++) {
        if (rects[i].top >= y - 1) right = Math.max(right, rects[i].right);
      }
    }
    box.querySelectorAll("img, svg, video, table, pre").forEach(function (el) {
      var rect = el.getBoundingClientRect();
      if (rect.bottom > y) right = Math.max(right, rect.right);
    });
    return right;
  }

  // 侧边栏和它旁边的提示框配对。侧边栏可以越过下一个标题，所以往后找时不在普通标题处停下；
  // 只在下一节自己也有侧边栏时停下（那一节的标题带 sidebar-clear，排到这个侧边栏下面，见 extensions/inline_callouts.py）。
  // 紧挨着的几个侧边栏（中间没有别的内容，如 CSGO 条目的两代游戏）上下叠成一列，当成一组，按整组的范围判断。
  function groups() {
    var list = [];
    document.querySelectorAll(".md-typeset details.inline.end, .md-typeset .admonition.inline.end").forEach(function (sidebar) {
      var prev = sidebar.previousElementSibling;
      var last = list[list.length - 1];
      if (last && prev && last.sidebars.indexOf(prev) >= 0) { last.sidebars.push(sidebar); return; }
      list.push({ sidebars: [sidebar], boxes: [] });
    });
    list.forEach(function (group) {
      var lastSidebar = group.sidebars[group.sidebars.length - 1];
      for (var el = lastSidebar.nextElementSibling; el; el = el.nextElementSibling) {
        if (el.matches(".inline.end") || (/^H[1-6]$/.test(el.tagName) && el.classList.contains("sidebar-clear"))) break;
        if (el.matches(BOXES)) group.boxes.push(el);
      }
    });
    return list;
  }

  function fit() {
    var list = groups();
    // 先全部恢复绕排，再逐个判断
    list.forEach(function (group) {
      group.boxes.forEach(function (box) { box.classList.remove("sidebar-narrow", "sidebar-below"); });
    });
    list.forEach(function (group) {
      var top = Infinity, bottom = -Infinity, limit = Infinity;
      group.sidebars.forEach(function (sidebar) {
        var rect = sidebar.getBoundingClientRect();
        top = Math.min(top, rect.top);
        bottom = Math.max(bottom, rect.bottom);
        // 侧边栏左边、留出间隔后的位置（= 侧边栏的左外边距，见 base.css 的 --gg-infobox-gap / --gg-infobox-text）
        limit = Math.min(limit, rect.left - parseFloat(getComputedStyle(sidebar).marginLeft));
      });
      group.boxes.forEach(function (box) {
        // 已经排到侧边栏底边以下：标题行不用再避开侧边栏（见 base.css 的 .sidebar-below）
        if (box.getBoundingClientRect().top >= bottom) { box.classList.add("sidebar-below"); return; }
        // 侧边栏下方的文字没超过侧边栏左边，说明右边的宽度没用上（多留 1px：浏览器缩放时位置有小数误差）
        if (rightmostTextBelow(box, bottom) <= limit + 1) box.classList.add("sidebar-narrow");
      });
      // 每个侧边栏左上的圆角补块放到它旁边第一个绕排提示框的顶边（见 base.css 的 --gg-corner-top）
      group.sidebars.forEach(function (sidebar) {
        var rect = sidebar.getBoundingClientRect();
        var corner = 0;
        for (var i = 0; i < group.boxes.length; i++) {
          if (group.boxes[i].classList.contains("sidebar-narrow")) continue;
          var boxTop = group.boxes[i].getBoundingClientRect().top;
          if (boxTop >= rect.bottom) break;
          if (boxTop > rect.top) { corner = boxTop - rect.top; break; }
        }
        sidebar.style.setProperty("--gg-corner-top", corner + "px");
      });
    });
  }

  window.ggFitSidebars = fit;  // settings-init.html 的 ggPlaceContext 在同一帧里用

  var timer;
  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(fit, 50);
  }

  // 提示框展开、收起：open 属性一变就在同一帧里重新判断（MutationObserver 在浏览器画下一帧之前运行）。
  // 用 toggle 事件或延时的话，会先按旧的收窄状态画一帧，框的右边缘闪一下。
  var observer = new MutationObserver(function (records) {
    for (var i = 0; i < records.length; i++) {
      if (records[i].target.tagName === "DETAILS") { fit(); return; }
    }
  });
  function watch() {
    observer.disconnect();
    var article = document.querySelector(".md-content");
    if (article) observer.observe(article, { attributes: true, attributeFilter: ["open"], subtree: true });
  }

  window.addEventListener("load", fit);
  window.addEventListener("resize", schedule);
  document.addEventListener("gg-layout-change", schedule);
  watch();
  if (window.document$) window.document$.subscribe(function () { watch(); schedule(); });
})();
