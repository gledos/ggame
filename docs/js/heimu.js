// 黑幕（.heimu）：点一下揭开，再点一下盖上；样式和动画在 css/transition.css 的「黑幕」一节。
// 键盘：每个黑幕可以用 Tab 选中，回车或空格揭开、盖上。
// 黑幕里有链接时，盖着的时候点它只揭开、不跳转；揭开后链接照常能点。
// 读屏软件：盖着时只念「黑幕」，不直接念出内容；揭开后念文字，里面的链接也能用。
// 正在用鼠标选中黑幕里的文字时不切换（选中本身就能看到文字）。
(function () {
  "use strict";

  var SELECTOR = ".md-typeset .heimu";

  function set(el, open) {
    el.classList.toggle("gg-revealed", open);
    // role=button 会把里面的链接藏起来，揭开后有链接的改成 group
    var group = open && el.querySelector("a[href]");
    el.setAttribute("role", group ? "group" : "button");
    if (group) el.removeAttribute("aria-pressed");
    else el.setAttribute("aria-pressed", String(open));
    if (open) el.removeAttribute("aria-label");
    else el.setAttribute("aria-label", "黑幕");
    el.querySelectorAll("a[href]").forEach(function (a) { a.tabIndex = open ? 0 : -1; });
  }

  function applyDefault(el) {
    set(el, document.documentElement.hasAttribute("data-gg-reveal"));
  }

  function prepare() {
    document.querySelectorAll(SELECTOR + ":not([tabindex])").forEach(function (el) {
      el.tabIndex = 0;
      applyDefault(el);
    });
  }

  document.addEventListener("gg-reveal-change", function () {
    document.querySelectorAll(SELECTOR).forEach(applyDefault);
  });

  function toggle(el) {
    var open = !el.classList.contains("gg-revealed");
    set(el, open);
    if (open) window.ggAnnounce?.(el.textContent);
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
