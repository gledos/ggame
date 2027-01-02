// 重复点击当前锚点时重新定位。触屏长按脚注编号时打开预览。
(() => {
  "use strict";
  // 即时导航遇到相同网址会跳过滚动。读者滚开后再点同一个链接，仍应回到目标。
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
