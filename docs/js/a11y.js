// 键盘和读屏软件：主题没有照顾到的几处。不改外观，只补焦点、名称、展开状态和播报。
// 构建时就能写好的标记在 scripts/sitebuild/a11y_markup.py 和 overrides/partials/ 里。
(() => {
  "use strict";
  const $ = selector => document.querySelector(selector);

  // ── 播报 ──
  // 读屏软件只念「早就在页面里」的播报区里的变化，所以全站共用这一个。其它脚本用 window.ggAnnounce?.(文字)。
  const live = document.createElement("div");
  live.className = "md-visually-hidden";
  live.setAttribute("role", "status");
  document.body.append(live);
  let timer;
  window.ggAnnounce = text => {
    clearTimeout(timer);
    live.textContent = "";
    timer = setTimeout(() => { live.textContent = text; }, 100);  // 先清空，同样的话也会再念一次
  };

  // 即时换页不会重新载入页面，读屏软件不知道换了页
  let first = true;
  window.document$?.subscribe(() => {
    if (!first) window.ggAnnounce(document.title);
    first = false;
  });

  // ── 窄屏的导航抽屉 ──
  // 主题控制左栏的 inert。本站负责抽屉背后的内容和键盘焦点。
  const drawer = document.getElementById("__drawer");
  // 主题脚本会把页头的 label 换成 button，两种写法都认
  const opener = $(".md-header__button:is([for=__drawer], [data-md-component=drawer])");
  const narrow = matchMedia("(max-width: 76.234375em)");
  const drawerOpen = () => drawer.checked && narrow.matches;
  function syncDrawer() {
    const open = drawerOpen();
    opener.setAttribute("aria-expanded", String(open));
    for (const el of document.querySelectorAll(".md-header, .md-content, .md-sidebar--secondary, .md-footer")) el.inert = open;
    return open;
  }
  if (drawer && opener) {
    drawer.addEventListener("change", () => {
      if (!syncDrawer()) return;
      // 主题稍后才会解除左栏的 inert，等它处理完再移入焦点。
      requestAnimationFrame(() => {
        if (drawerOpen()) $(".md-sidebar--primary a[href]")?.focus({ preventScroll: true });
      });
    });
    document.addEventListener("keydown", e => {
      if (e.key !== "Escape" || e.defaultPrevented || !drawerOpen()) return;
      drawer.click();
      opener.focus();
    });
    narrow.addEventListener("change", syncDrawer);
    window.document$?.subscribe(syncDrawer);
  }

  // ── 当按钮用的 label（浮动目录、侧栏里展开下一层）──
  document.addEventListener("change", e => {
    if (!e.target.matches?.(".md-sidebar--primary .md-nav__toggle")) return;  // 浮动目录由 toc.js 同步
    $(`label[role=button][for="${CSS.escape(e.target.id)}"]`)?.setAttribute("aria-expanded", String(e.target.checked));
  });
  document.addEventListener("keydown", e => {
    if (e.defaultPrevented) return;
    if (e.key === " " && e.target.matches?.("label[role=button]")) {  // 主题只处理了回车
      e.preventDefault();
      if (!e.repeat) e.target.click();
    }
  });

  // ── 图片灯箱（GLightbox）──
  // 它自己没有名称，打开时焦点留在页面上，Tab 只在三个按钮之间转、到不了说明里的脚注，关闭后焦点丢失。
  let image, box;
  document.addEventListener("click", e => {
    const link = e.target.closest?.("a.glightbox");
    if (link) image = link;
  }, true);
  new MutationObserver(() => {
    const now = $("body > .glightbox-container");
    if (now === box) return;
    box = now;
    if (!box) {
      if (image?.isConnected) image.focus({ preventScroll: true });
      return;
    }
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", "图片");
    for (const [name, label] of [[".gclose", "关闭"], [".gprev", "上一张"], [".gnext", "下一张"]]) {
      box.querySelector(name)?.setAttribute("aria-label", label);
    }
    box.querySelector(".gclose")?.focus();
  }).observe(document.body, { childList: true });
  window.addEventListener("keydown", e => {
    if (e.key !== "Tab" || !box?.isConnected) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    const items = [...box.querySelectorAll(".gslide.current a[href], .gbtn")]
      .filter(el => el.checkVisibility({ visibilityProperty: true }) && !el.classList.contains("disabled"));
    const at = items.indexOf(document.activeElement);
    items[(at + (e.shiftKey ? -1 : 1) + items.length) % items.length]?.focus();
  }, true);
})();
