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

  function icons(link) {
    const masks = ["::before", "::after"].map(part => {
      const style = getComputedStyle(link, part);
      return style.content === "none" ? "" : style.maskImage || style.webkitMaskImage || "";
    }).join();
    const urls = (masks.match(/https?:[^"')]+\/css\/icons\/[^"')]+/g) || []).filter(url => !done.has(url));
    // 存档图标已嵌在 CSS 里，第二个到了直接换上，不把第一个也弄模糊
    return { urls, alone: !masks.includes("data:") };
  }

  function setup() {
    // link_marks.py 已标出网站和文件类型。同一页同一组 class 只读一次伪元素样式。
    // 普通外链箭头嵌在 CSS 里，不用等下载。跳过样式排除的致谢卡片。
    const groups = new Map();
    const selector = 'article a[href]:is(.gg-site, [class*="gg-f-"], .login-required[href^="http"]):not(.credits a)';
    for (const link of document.querySelectorAll(selector)) {
      const key = link.className;
      if (!groups.has(key)) groups.set(key, { ...icons(link), links: [] });
      groups.get(key).links.push(link);
    }
    for (const { urls, links, alone } of groups.values()) {
      if (!urls.length) continue;
      let waiting = false;
      const timer = setTimeout(() => {
        waiting = true;
        for (const link of links) link.classList.add("gg-icon-wait");
      }, WAIT);
      Promise.all(urls.map(load)).then(() => {
        clearTimeout(timer);
        if (!waiting) return;
        for (const link of links) {
          link.classList.remove("gg-icon-wait");
          if (alone) link.classList.add("gg-icon-in");
        }
      });
    }
  }

  if (window.document$) window.document$.subscribe(setup);
  else setup();
})();
