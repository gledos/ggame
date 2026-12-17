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

  function fit() {
    var sidebars = document.querySelectorAll(".md-typeset details.inline.end, .md-typeset .admonition.inline.end");
    var boxes = [];
    sidebars.forEach(function (sidebar) {
      for (var el = sidebar.nextElementSibling; el; el = el.nextElementSibling) {
        if (/^H[1-6]$/.test(el.tagName) || el.matches(".inline.end")) break;
        if (el.matches(BOXES)) boxes.push([el, sidebar]);
      }
    });
    // 先全部恢复绕排，再逐个判断
    boxes.forEach(function (pair) { pair[0].classList.remove("sidebar-narrow"); });
    boxes.forEach(function (pair) {
      var box = pair[0];
      var sidebar = pair[1].getBoundingClientRect();
      if (box.getBoundingClientRect().top >= sidebar.bottom) return;
      // 侧边栏左边、留出间隔后的位置；下方的文字没超过它，说明右边的宽度没用上
      var limit = sidebar.left - parseFloat(getComputedStyle(document.documentElement).fontSize) * 1.2;
      if (rightmostTextBelow(box, sidebar.bottom) <= limit) box.classList.add("sidebar-narrow");
    });
  }

  var timer;
  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(fit, 50);
  }

  window.addEventListener("load", fit);
  window.addEventListener("resize", schedule);
  document.addEventListener("toggle", schedule, true);  // 提示框展开、收起
  if (window.document$) window.document$.subscribe(schedule);
})();
