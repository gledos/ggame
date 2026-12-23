// 页内锚点的两个补丁。
//
// 1. 再点一次同一个页内链接时也要滚过去。
// 主题开了 navigation.instant 后，网址里已经是这个 #锚点就什么都不做：点了「简易内容」、自己滚回顶部、再点就没有反应。
//
// 2. 直接打开带 #锚点 的网址，加载稍慢时停在页首。主题边加载边把滚动位置存进 history.state，
//    页面解析完要跳到锚点时读到刚存的 0，就滚回了顶部。所以赶在它读之前清掉这个 0。
//    刷新和前进、后退不动：那时存的是读者离开时的位置。
(() => {
  "use strict";
  document.addEventListener("click", e => {
    const link = e.target.closest("a[href]");
    if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || link.closest(".heimu")) return;
    if (!link.hash || link.href !== location.href) return;
    const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
    if (target) setTimeout(() => target.scrollIntoView());
  });

  if (location.hash && document.readyState === "loading" && performance.getEntriesByType("navigation")[0]?.type === "navigate") {
    // 在 window 上用捕获阶段，比主题挂在 document 上的监听先运行
    addEventListener("DOMContentLoaded", () => {
      if (history.state?.y === 0) history.replaceState(null, "");
    }, { capture: true, once: true });
  }
})();
