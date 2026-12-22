// 板块首页条目列表的分页（列表由 extensions/category_listing.py 生成，每页 50 篇）。
// HTML 里第一页以外已经是 hidden、第一页的页码已标成当前页，所以打开页面时这里什么都不用改，不会跳动。
//
// 点页码：主题开了 navigation.instant，它会接管页内锚点（用 history.pushState 改地址），
// 不触发 hashchange，所以页码的点击要在捕获阶段自己处理，抢在主题之前。
// 地址里的 #blog-pN 照样写进历史记录：浏览器前进、后退（popstate）和直接打开带 #blog-pN 的网址也能切到对应页。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  function show(listing, number, scroll) {
    const pages = listing.querySelectorAll("[data-blog-page]");
    const current = number >= 1 && number <= pages.length ? number : 1;
    pages.forEach((page, index) => { page.hidden = current !== index + 1; });
    listing.querySelectorAll("nav a").forEach((link, index) => {
      if (current === index + 1) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
    if (scroll) listing.scrollIntoView();
  }

  const fromHash = () => Number(location.hash.match(/^#blog-p(\d+)$/)?.[1]);

  // 打开带 #blog-pN 的网址、前进后退时：按地址切页
  function sync() {
    const listing = document.querySelector(".category-listing");
    const number = fromHash();
    if (listing && number) show(listing, number, true);
    else if (listing) show(listing, 1, false);
  }

  document.addEventListener("click", e => {
    const link = e.target.closest(".category-listing nav a[href*='#blog-p']");
    if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    e.stopPropagation();
    const number = Number(link.hash.slice("#blog-p".length));
    if (location.hash !== link.hash) history.pushState(history.state, "", link.hash);
    const listing = link.closest(".category-listing");
    show(listing, number, true);
    window.ggAnnounce?.(`第 ${number} 页`);
    // 用键盘翻页时，焦点跟到这一页的第一条
    if (!e.detail) listing.querySelector("[data-blog-page]:not([hidden]) h3 a")?.focus({ preventScroll: true });
  }, true);

  window.addEventListener("popstate", sync);
  window.addEventListener("hashchange", sync);
  // 开了 navigation.instant 后，点站内链接只替换正文，要在每次换页后重新运行
  if (window.document$) window.document$.subscribe(() => { if (fromHash()) sync(); });
  else if (fromHash()) sync();
})();
