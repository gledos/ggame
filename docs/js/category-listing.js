function showCategoryPage() {
  const listing = document.querySelector(".category-listing");
  if (!listing) return;
  const pages = listing.querySelectorAll("[data-blog-page]");
  const number = Number(location.hash.match(/^#blog-p(\d+)$/)?.[1]);
  const current = number >= 1 && number <= pages.length ? number : 1;
  pages.forEach((page, index) => { page.hidden = current !== index + 1; });
  listing.querySelectorAll("nav a").forEach((link, index) => {
    if (current === index + 1) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  if (number === current) listing.scrollIntoView();
}
window.addEventListener("hashchange", showCategoryPage);
// 开了 navigation.instant 后，点站内链接只替换正文，要在每次换页后重新运行
if (window.document$) window.document$.subscribe(showCategoryPage);
else showCategoryPage();
