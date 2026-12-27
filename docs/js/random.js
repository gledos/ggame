// 「随便看一篇」：点首页或搜索框里带 data-gg-random 的按钮时，从站点地图（sitemap.xml，构建时生成）里随机挑一篇条目打开。
// 只算各板块里的条目：去掉根目录的页面（主页、标签页等）、各板块首页，全站随机时还排除建站笔记 mkdocs/，
// 与首页「搜索 N 个条目」的计数（extensions/category_listing.py 的 entry_pages）一致。
// 页面加载时什么都不做，点击时才去读站点地图；读不到就打开当前板块首页，全站随机时回到游戏板块首页。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const base = __md_scope;  // 主题已处理各级目录和 404 页的根路径

  let pages;                   // Promise<string[]>：条目在站内的路径，例如 game/锋芒录.html
  function load() {
    pages ??= fetch(new URL("sitemap.xml", base))
      .then(r => { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(text => {
        const doc = new DOMParser().parseFromString(text, "application/xml");
        return [...doc.querySelectorAll("loc")]
          .map(loc => decodeURI(new URL(loc.textContent.trim()).pathname).replace(/^\//, ""))
          // 板块首页是「game/index.html」这一层；更深的 index.html（如 company/Apple/index.html）是条目
          .filter(path => path.includes("/") && !/^[^/]+\/index\.html$/.test(path));
      });
    pages.catch(() => { pages = undefined; });
    return pages;
  }

  // 在按下时就转动骰子，不等动画播完才跳转。
  function roll(link) {
    if (!document.documentElement.hasAttribute("data-gg-reduce") && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      link.querySelector("svg")?.animate(
        [0, 24, -5, 0].map(angle => ({ transform: `rotate(${angle}deg)` })),
        { duration: 260, easing: "ease-out" }
      );
    }
  }
  // 搜索弹窗里的按钮在 Shadow DOM 内，外层的 target 只指向宿主。
  const randomButton = e => e.composedPath()[0]?.closest?.("[data-gg-random]");
  document.addEventListener("pointerdown", e => {
    const link = randomButton(e);
    if (link && e.button === 0) roll(link);
  });

  document.addEventListener("click", async e => {
    const link = randomButton(e);
    if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    // 在捕获阶段拦下，不让主题的换页脚本先按链接原来的地址换页
    if (!e.detail) roll(link);  // 键盘激活
    e.preventDefault();
    if (link instanceof HTMLAnchorElement) e.stopPropagation();
    const folder = link.dataset.ggRandom;
    let url;
    try {
      const here = decodeURI(new URL(location.href).pathname);
      const list = (await load()).filter(path =>
        !here.endsWith("/" + path) && (folder ? path.startsWith(folder + "/") : !path.startsWith("mkdocs/")));
      if (!list.length) throw new Error("没有可选条目");
      url = new URL(encodeURI(list[Math.floor(Math.random() * list.length)]), base);
    } catch {
      url = new URL(link.href || (folder || "game") + "/index.html", base);
    }
    // 点一个普通链接，交给主题的局部换页（navigation.instant）处理，地址栏和历史记录也会跟着更新
    const go = document.createElement("a");
    go.href = url.href;
    go.hidden = true;
    document.body.append(go);
    go.click();
    go.remove();
  }, true);
})();
