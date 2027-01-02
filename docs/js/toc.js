// 窄屏和桌面阅读模式的浮动目录。沿用主题的复选框和 label，补上键盘操作、焦点和展开状态。
(() => {
  const narrow = matchMedia("(max-width: 59.984375em)");
  function syncLayout() {
    document.documentElement.classList.toggle("gg-toc-narrow", narrow.matches);
  }
  syncLayout();
  narrow.addEventListener("change", syncLayout);

  function syncExpanded() {
    const toggle = document.getElementById("__toc");
    const button = document.getElementById("gg-toc-button");
    if (!toggle || !button) return;
    const expanded = String(toggle.checked);
    if (button.getAttribute("aria-expanded") !== expanded) button.setAttribute("aria-expanded", expanded);
  }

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
    syncExpanded();
    toggle.addEventListener("change", syncExpanded);
    panel.addEventListener("click", e => {
      if (toggle.checked && e.target.closest("a[href]")) {
        toggle.checked = false;
        syncExpanded();
      }
    });
  }

  // 主题在 body 上点击目录外时直接取消勾选，不触发 change。
  document.addEventListener("click", syncExpanded);

  document.addEventListener("keydown", e => {
    if (e.key !== "Escape" || e.defaultPrevented || e.composedPath().some(node => node instanceof HTMLDialogElement)) return;
    if (!document.getElementById("__toc")?.checked) return;
    const button = document.getElementById("gg-toc-button");
    if (!button?.getClientRects().length) return;
    button.click();
    button.focus();
  });
  if (window.document$) window.document$.subscribe(setup);
  else setup();
})();
