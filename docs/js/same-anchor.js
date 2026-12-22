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
})();
