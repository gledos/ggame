// 窄屏和桌面阅读模式的浮动目录。沿用主题的复选框和 label，补上键盘操作、焦点和展开状态。
(() => {
  const narrow = matchMedia("(max-width: 59.984375em)");
  function syncLayout() {
    document.documentElement.classList.toggle("gg-toc-narrow", narrow.matches);
  }
  syncLayout();
  narrow.addEventListener("change", syncLayout);

  function setup() {
    const toggle = document.getElementById("__toc");
    const button = document.querySelector(".md-sidebar--secondary .md-sidebar-button");
    if (!toggle || !button || button.hasAttribute("aria-expanded")) return;
    const panel = toggle.parentElement.querySelector(".md-sidebar__inner");
    // 宽窄切换时，主题通过 label 的 id 和 aria-labelledby 找回对应的目录。
    button.id = "gg-toc-button";
    panel.id = "gg-toc-panel";
    panel.setAttribute("aria-labelledby", button.id);
    button.tabIndex = 0;
    button.setAttribute("role", "button");
    button.setAttribute("aria-label", "目录");
    button.setAttribute("aria-controls", panel.id);
    const sync = () => button.setAttribute("aria-expanded", String(toggle.checked));
    sync();
    toggle.addEventListener("change", sync);
    // 主题已经会在聚焦 label 时把 Enter 转成点击。
    button.addEventListener("keydown", e => {
      if (e.key === " ") {
        e.preventDefault();
        if (!e.repeat) button.click();
      }
    });
    panel.addEventListener("click", e => {
      if (toggle.checked && e.target.closest("a[href]")) {
        toggle.checked = false;
        sync();
      }
    });
  }

  // 主题在 body 上点击目录外时直接取消勾选，不触发 change。
  document.addEventListener("click", () => {
    document.querySelector('#__toc:not(:checked) ~ .md-sidebar-button__wrapper [aria-expanded="true"]')
      ?.setAttribute("aria-expanded", "false");
  });

  document.addEventListener("keydown", e => {
    if (e.key !== "Escape" || e.defaultPrevented || e.composedPath().some(node => node instanceof HTMLDialogElement)) return;
    const button = document.querySelector("#__toc:checked ~ .md-sidebar-button__wrapper .md-sidebar-button");
    if (!button?.getClientRects().length) return;
    button.click();
    button.focus();
  });
  if (window.document$) window.document$.subscribe(setup);
  else setup();
})();
