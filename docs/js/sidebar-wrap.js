// 侧边栏旁边的提示框默认绕开侧边栏排版（过了侧边栏后铺满整行）。
// 但如果提示框的文字在侧边栏旁边就结束了，绕排只会让框的底边伸到侧边栏下面、空着一截，
// 这时改为整块收窄（sidebar-narrow），框和文字一起停在侧边栏左边。
(function () {
  "use strict";

  var BOXES = "details:not(.inline), .admonition:not(.inline)";

  function contentBottom(box) {
    var last = box.lastElementChild;
    return last ? last.getBoundingClientRect().bottom : box.getBoundingClientRect().top;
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
      var sidebarBottom = pair[1].getBoundingClientRect().bottom;
      if (box.getBoundingClientRect().top >= sidebarBottom) return;
      if (contentBottom(box) > sidebarBottom) return;
      box.classList.add("sidebar-narrow");
      // 收窄后文字变多行，若因此超过侧边栏，就还是绕排
      if (contentBottom(box) > sidebarBottom) box.classList.remove("sidebar-narrow");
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
