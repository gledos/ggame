// 外链图标还在下载时，先在原位显示一个淡淡的模糊圆点，下载好了再由模糊变清晰。
//
// 图标是 css/icons/ 里的单独文件，用作 ::before、::after 的遮罩（scripts/link_icons.py 生成的样式）。
// 遮罩没下载完时那里是空的，CSS 也没办法知道它什么时候下载完，所以在这里用 Image 等同一个文件。
// 60 毫秒内到的（已缓存、网速快）不显示圆点，直接出现。脚本没有运行时，图标照常由 CSS 显示。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const WAIT = 60;
  const loads = new Map();   // 图标网址 → 下载完（或失败）的 Promise
  const done = new Set();

  function load(url) {
    if (!loads.has(url)) {
      loads.set(url, new Promise(resolve => {
        const image = new Image();
        image.crossOrigin = "anonymous";  // 和遮罩的请求方式一致，共用同一份缓存
        image.onload = image.onerror = () => { done.add(url); resolve(); };
        image.src = url;
      }));
    }
    return loads.get(url);
  }

  function setup() {
    const groups = new Map();  // 要等的图标（一个或几个）→ 用到它们的链接
    for (const link of document.querySelectorAll("article a[href]")) {
      const masks = ["::before", "::after"].map(part => {
        const style = getComputedStyle(link, part);
        return style.content === "none" ? "" : style.maskImage || style.webkitMaskImage || "";
      }).join();
      const urls = (masks.match(/https?:[^"')]+\/css\/icons\/[^"')]+/g) || []).filter(url => !done.has(url));
      if (!urls.length) continue;
      const key = urls.join(" ");
      if (!groups.has(key)) groups.set(key, { urls, links: [] });
      // 存档链接的第一个图标嵌在 CSS 里，已经显示着；第二个到了直接换上，不把第一个也弄模糊
      groups.get(key).links.push([link, !masks.includes("data:")]);
    }
    for (const { urls, links } of groups.values()) {
      let waiting = false;
      const timer = setTimeout(() => {
        waiting = true;
        for (const [link] of links) link.classList.add("gg-icon-wait");
      }, WAIT);
      Promise.all(urls.map(load)).then(() => {
        clearTimeout(timer);
        if (!waiting) return;
        for (const [link, alone] of links) {
          link.classList.remove("gg-icon-wait");
          if (alone) link.classList.add("gg-icon-in");
        }
      });
    }
  }

  if (window.document$) window.document$.subscribe(setup);
  else setup();
})();
