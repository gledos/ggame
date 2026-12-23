// Minecraft 成书：把 <div class="gg-mc-book" data-src="….json"> 换成能翻页的书，样子和游戏里一样。
// JSON 是 [{ name, year, pages: [每页文字] }, …]，换行照存档原样。文字里的 U+E000 表示本站遮盖的字。
// 没有 JavaScript、或文字取不到时，保留元素里原有的内容。样式和贴图在 css/mc-book.css、css/mc-book/。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const MASK = /(\uE000+)/;

  function el(tag, props, ...children) {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...children);
    return node;
  }

  function fill(page, text) {
    page.replaceChildren(...text.split(MASK).filter(Boolean).map((part) => {
      if (!MASK.test(part)) return part;
      const mask = el("span", { className: "gg-mc-mask", title: "ggame 自我审查" }, "\u00a0".repeat(part.length));
      mask.setAttribute("role", "img");
      mask.setAttribute("aria-label", "ggame 自我审查");
      return mask;
    }));
  }

  function build(root, books) {
    let book = books[0];
    let index = 0;
    const count = el("div", { className: "gg-mc-count notranslate", translate: false });
    const text = el("div", { className: "gg-mc-text", lang: "en" });
    text.setAttribute("aria-live", "polite");
    const back = el("button", { type: "button", className: "gg-mc-turn gg-mc-back" });
    const next = el("button", { type: "button", className: "gg-mc-turn gg-mc-next" });
    back.setAttribute("aria-label", "上一页");
    next.setAttribute("aria-label", "下一页");
    const view = el("div", { className: "gg-mc-view", tabIndex: 0 }, count, text, back, next);
    view.setAttribute("role", "group");
    const tabs = el("div", { className: "gg-button-group gg-button-group--s gg-mc-tabs" });

    function show() {
      const total = book.pages.length;
      count.textContent = `Page ${index + 1} of ${total}`;
      fill(text, book.pages[index]);
      const lost = document.activeElement === back && index === 0 || document.activeElement === next && index === total - 1;
      back.hidden = index === 0;
      next.hidden = index === total - 1;
      if (lost) view.focus({ preventScroll: true });
      view.setAttribute("aria-label", `${book.name}，${book.year} 年版`);
      for (const tab of tabs.children) tab.setAttribute("aria-pressed", String(tab.book === book));
    }

    function turn(step) {
      const to = index + step;
      if (to < 0 || to >= book.pages.length) return;
      index = to;
      show();
    }

    for (const item of books) {
      const tab = el("button", { type: "button", book: item, translate: false }, `${item.name} ${item.year}`);
      tab.addEventListener("click", () => { book = item; index = 0; show(); });
      tabs.append(tab);
    }
    back.addEventListener("click", () => turn(-1));
    next.addEventListener("click", () => turn(1));
    view.addEventListener("keydown", (event) => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const step = { ArrowLeft: -1, PageUp: -1, ArrowRight: 1, PageDown: 1 }[event.key];
      if (!step) return;
      event.preventDefault();
      event.stopPropagation();
      turn(step);
    });
    // 手机上左右滑动翻页；竖着滑照常滚动页面
    let start = null;
    view.addEventListener("touchstart", (event) => {
      start = event.touches.length === 1 ? event.touches[0] : null;
    }, { passive: true });
    view.addEventListener("touchend", (event) => {
      if (!start) return;
      const x = event.changedTouches[0].clientX - start.clientX;
      const y = event.changedTouches[0].clientY - start.clientY;
      start = null;
      if (Math.abs(x) > 40 && Math.abs(x) > Math.abs(y) * 2) turn(x < 0 ? 1 : -1);
    }, { passive: true });

    root.replaceChildren(tabs, view);
    root.classList.add("gg-mc-ready");
    show();
  }

  function load(root) {
    root.dataset.state = "loading";
    fetch(root.dataset.src)
      .then((response) => response.ok ? response.json() : Promise.reject(new Error(String(response.status))))
      .then((books) => { build(root, books); root.dataset.state = "ready"; })
      .catch(() => { root.dataset.state = "error"; });
  }

  // 离屏幕还有 800 像素时才取文字；贴图和字体要等书画出来才下载
  const near = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      near.unobserve(entry.target);
      load(entry.target);
    }
  }, { rootMargin: "800px 0px" });

  function start() {
    for (const root of document.querySelectorAll(".gg-mc-book[data-src]:not([data-state])")) {
      root.dataset.state = "waiting";
      near.observe(root);
    }
  }

  start();  // 每次进入用到它的页面都会重新运行（front matter 的 page_assets），不用订阅 document$
})();
