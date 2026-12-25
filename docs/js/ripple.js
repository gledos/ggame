// 按住水波纹（MD3 的 pressed 状态）：按下时从手指或指针的位置扩散开，按住不放就一直留着，松手后淡出。
/*! 做法和参数照抄 Material Web 的 md-ripple（Apache-2.0，github.com/material-components/material-web
    的 ripple/internal/ripple.ts） */
// 扩散 450 毫秒、至少显示 225 毫秒、淡出 375 毫秒、不透明度 12%。
// 颜色是 currentcolor，和悬停时的底色同一套做法（见 md3.css 的状态层）；样式在 ripple.css。
//
// 只在按下时运行：页面加载时什么都不做，也不改页面结构。用键盘时不出水波纹（有焦点框）。
// 系统设置了「减少动态效果」时不出水波纹。要给新组件加水波纹，把选择器加进 HOSTS。
(() => {
  "use strict";

  const HOSTS = [
    "[data-gg-search-dialog] button", "[data-gg-search-dialog] a", "#gg-settings button", "#gg-settings label",
    ".gg-btn", ".gg-play", ".gg-text-btn", ".gg-icon-btn", ".gg-searchbar", ".gg-button-group button",
    ".gg-audio__play", ".gg-audio__line", ".gg-audio__one", ".gg-menu > button",
    "a.gg-tag-chip", "button.gg-tag-chip", ".gg-chip",
    ".wiki-directory li a", ".credits li > a", ".gg-tag li a",
    ".category-listing .blog-post", ".gg-listing__filter-btn", "li.gg-link-only > a",
    ".md-path__link", ".tabbed-labels > label", ".tabbed-button",
    ".md-nav a.md-nav__link", ".md-nav label.md-nav__link", ".md-header__button", ".md-header .md-source",
    ".md-typeset .heimu", ".md-top", ".md-sidebar-button", ".md-footer .md-social__link", ".gg-search .md-search__button",
    ".glightbox-clean .gclose", ".glightbox-clean .gnext", ".glightbox-clean .gprev",
  ].join(", ");

  const GROW_MS = 450;          // 扩散时间
  const MIN_PRESS_MS = 225;     // 点一下也至少显示这么久，免得一闪而过
  const FADE_MS = 375;          // 松手后淡出
  const TOUCH_DELAY_MS = 150;   // 触屏先等一下，手指是在滚动页面就不出水波纹
  const EASING = "cubic-bezier(.2, 0, 0, 1)";

  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
  let current = null;           // { wave, started, timer }

  function grow(host, x, y) {
    if (getComputedStyle(host).position === "static") host.style.position = "relative";
    let layer = host.querySelector(":scope > .gg-ripple");
    if (!layer) {
      layer = document.createElement("span");
      layer.className = "gg-ripple";
      layer.setAttribute("aria-hidden", "true");
      host.append(layer);
    }
    const rect = host.getBoundingClientRect();
    const maxDim = Math.max(rect.width, rect.height);
    const softEdge = Math.max(.35 * maxDim, 75);
    const size = Math.max(Math.floor(.2 * maxDim), 1);
    const radius = Math.hypot(rect.width, rect.height) + 10;
    const scale = (radius + softEdge) / size;
    const start = `${x - rect.left - size / 2}px, ${y - rect.top - size / 2}px`;
    const end = `${(rect.width - size) / 2}px, ${(rect.height - size) / 2}px`;

    const wave = document.createElement("span");
    wave.className = "gg-ripple__wave";
    wave.style.width = wave.style.height = `${size}px`;
    layer.append(wave);
    wave.animate(
      { transform: [`translate(${start}) scale(1)`, `translate(${end}) scale(${scale})`] },
      { duration: GROW_MS, easing: EASING, fill: "forwards" },
    );
    return wave;
  }

  function release() {
    if (!current) return;
    const { wave, started, timer } = current;
    current = null;
    clearTimeout(timer);
    if (!wave) return;
    setTimeout(() => {
      wave.animate({ opacity: [getComputedStyle(wave).opacity, 0] }, { duration: FADE_MS, fill: "forwards" })
        .finished.then(() => wave.remove(), () => wave.remove());
    }, Math.max(0, MIN_PRESS_MS - (performance.now() - started)));
  }

  document.addEventListener("pointerdown", e => {
    if (e.button !== 0 || reduceMotion.matches || document.documentElement.hasAttribute("data-gg-reduce")) return;
    // 搜索弹窗在 Shadow DOM 里，外层监听器看到的 target 只是宿主。
    const target = e.composedPath()[0];
    const host = target instanceof Element && target.closest(HOSTS);
    if (!host || host.matches(":disabled, [aria-disabled=true]")) return;
    release();
    const press = { wave: null, started: 0, timer: 0, begin: null };
    press.begin = () => { press.wave = grow(host, e.clientX, e.clientY); press.started = performance.now(); };
    if (e.pointerType === "touch") press.timer = setTimeout(press.begin, TOUCH_DELAY_MS);
    else press.begin();
    current = press;
  }, { passive: true });

  // 触屏点得很快时，等待期还没过就松手了：补出水波纹再淡出，点击也有反馈
  document.addEventListener("pointerup", () => {
    if (current && !current.wave) {
      clearTimeout(current.timer);
      current.begin();
    }
    release();
  }, { passive: true });

  // 手指开始滚动（pointercancel）或指针拖出去时，水波纹淡出
  document.addEventListener("pointercancel", release, { passive: true });
  document.addEventListener("dragstart", release, { passive: true });
})();
