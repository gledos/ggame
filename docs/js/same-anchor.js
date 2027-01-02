// 页内锚点和脚注的触摸操作。
//
// 再点一次同一个页内链接时也要滚过去。
// 主题开了 navigation.instant 后，网址里已经是这个 #锚点就什么都不做：点了「简易内容」、自己滚回顶部、再点就没有反应。
(() => {
  "use strict";
  document.addEventListener("click", e => {
    const link = e.target.closest("a[href]");
    if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || link.closest(".heimu")) return;
    if (!link.hash || link.href !== location.href) return;
    const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
    if (target) setTimeout(() => target.scrollIntoView());
  });

  // 触摸长按时，原生链接菜单会盖住脚注。聚焦编号让主题显示预览，再次长按仍可复制链接。
  // 只接管手指仍在编号上的菜单，保留鼠标右键、键盘菜单和普通轻点。
  if (window.document$ && !document.documentElement.hasAttribute("data-gg-archive")) {
    let pressed;
    const clear = () => { pressed = null; };
    document.addEventListener("touchstart", e => {
      const ref = e.target.closest?.("article a.footnote-ref");
      pressed = e.touches.length === 1 && ref && !ref.hasAttribute("aria-controls") ? ref : null;
    }, { capture: true, passive: true });
    for (const type of ["touchend", "touchcancel"]) {
      document.addEventListener(type, clear, { capture: true, passive: true });
    }
    document.addEventListener("contextmenu", e => {
      if (!pressed || !pressed.contains(e.target) || !e.cancelable) return;
      e.preventDefault();
      pressed.focus({ preventScroll: true });
      clear();
    }, true);
  }
})();
