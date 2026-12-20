// 黑幕（.heimu）：点一下揭开，再点一下盖上；样式和动画在 css/transition.css 的「黑幕」一节。
// 键盘：每个黑幕可以用 Tab 选中，回车或空格揭开、盖上。
// 黑幕里有链接时，盖着的时候点它只揭开、不跳转；揭开后链接照常能点。
// 正在用鼠标选中黑幕里的文字时不切换（选中本身就能看到文字）。
(function () {
  "use strict";

  var SELECTOR = ".md-typeset .heimu";

  function applyDefault(el) {
    var reveal = document.documentElement.hasAttribute("data-gg-reveal");
    el.classList.toggle("gg-revealed", reveal);
    el.setAttribute("aria-pressed", String(reveal));
  }

  function prepare() {
    document.querySelectorAll(SELECTOR + ":not([tabindex])").forEach(function (el) {
      el.tabIndex = 0;
      el.setAttribute("role", "button");
      applyDefault(el);
    });
  }

  document.addEventListener("gg-reveal-change", function () {
    document.querySelectorAll(SELECTOR).forEach(applyDefault);
  });

  function toggle(el) {
    var open = el.classList.toggle("gg-revealed");
    el.setAttribute("aria-pressed", open ? "true" : "false");
  }

  document.addEventListener("click", function (e) {
    var el = e.target instanceof Element && e.target.closest(SELECTOR);
    if (!el) return;
    var selection = getSelection();
    if (selection && !selection.isCollapsed && el.contains(selection.anchorNode)) return;
    var link = e.target.closest("a");
    if (link && el.contains(link)) {
      if (el.classList.contains("gg-revealed")) return;
      e.preventDefault();
    }
    toggle(el);
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    if (!(e.target instanceof Element) || !e.target.matches(SELECTOR)) return;
    e.preventDefault();
    toggle(e.target);
  });

  if (window.document$) window.document$.subscribe(prepare);
  else document.addEventListener("DOMContentLoaded", prepare);
})();
