// 黑幕（.heimu）：点一下揭开，再点一下盖上；样式和动画在 css/transition.css 的「黑幕」一节。
// 键盘：每个黑幕可以用 Tab 选中，回车或空格揭开、盖上。
// 黑幕里有链接时，盖着的时候用鼠标或手指点它只揭开、不跳转；揭开后链接照常能点。
// 用键盘或读屏软件打开链接（click 事件的 detail 是 0）时直接跳转。
// 读屏软件：黑幕只是视觉上的遮挡，所以一直照常念出文字，再说明这里是黑幕，不要求先揭开。
// 正在用鼠标选中黑幕里的文字时不切换（选中本身就能看到文字）。
(function () {
  "use strict";

  var SELECTOR = ".md-typeset .heimu";

  function set(el, open) {
    el.classList.toggle("gg-revealed", open);
    if (el.getAttribute("role") === "button") el.setAttribute("aria-pressed", String(open));
  }

  function applyDefault(el) {
    set(el, document.documentElement.hasAttribute("data-gg-reveal"));
  }

  function prepare() {
    document.querySelectorAll(SELECTOR + ":not([tabindex])").forEach(function (el) {
      el.tabIndex = 0;
      // role=button 会让读屏软件读不到里面的链接，有链接的用 group
      el.setAttribute("role", el.querySelector("a[href]") ? "group" : "button");
      el.setAttribute("aria-description", "黑幕");
      applyDefault(el);
    });
  }

  document.addEventListener("gg-reveal-change", function () {
    document.querySelectorAll(SELECTOR).forEach(applyDefault);
  });

  function toggle(el) {
    set(el, !el.classList.contains("gg-revealed"));
  }

  document.addEventListener("click", function (e) {
    var el = e.target instanceof Element && e.target.closest(SELECTOR);
    if (!el) return;
    var selection = getSelection();
    if (selection && !selection.isCollapsed && el.contains(selection.anchorNode)) return;
    var link = e.target.closest("a");
    if (link && el.contains(link)) {
      if (el.classList.contains("gg-revealed") || e.detail === 0) return;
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
