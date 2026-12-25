// 背景说明（> [!context]-）：换页后按偏好展开，设置开关一变就全部开合，第一次自动展开时提示一句。
// 默认状态和首次载入时的展开在 overrides/partials/settings-init.html，那里赶在页面画出来之前。
(() => {
  "use strict";
  const root = document.documentElement;
  const seen = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting)) return;
    // 读者真的看到了才算提示过；这一页里先留着，换页或刷新后不再出现
    seen.disconnect();
    root.removeAttribute("data-gg-context-hint");
    try { __md_set("gg-context-hinted", true); } catch {}
  });

  function sync() {
    const open = root.hasAttribute("data-gg-context");
    for (const summary of document.querySelectorAll("article details.context > summary")) {
      if (open) window.ggOpenContext(summary);
      else summary.parentElement.open = false;
    }
  }

  let first = true;
  window.document$?.subscribe(() => {
    if (!first) sync();  // 首次载入时已经展开过，不要改掉读者刚刚手动开合的
    first = false;
    window.ggWatchContext();
    window.ggPlaceContext();
    seen.disconnect();
    const hint = document.querySelector(".gg-context-hint");
    if (hint) seen.observe(hint);
  });

  document.addEventListener("gg-context-change", () => {
    root.removeAttribute("data-gg-context-hint");  // 读者已经找到开关
    sync();
  });

  document.addEventListener("click", e => {
    const button = e.target.closest?.(".gg-context-hint button");
    const dialog = document.getElementById("gg-settings");
    if (!button || !dialog) return;
    document.querySelector(".gg-settings-open").click();
    const field = dialog.querySelector("[name=context]");
    field.focus();
    field.closest("label").scrollIntoView({ block: "nearest" });
    // 关掉说明后按钮跟着收起，浏览器还不了焦点，改放到说明框的标题上
    dialog.addEventListener("close", () => {
      const note = button.closest("details");
      if (!note.open) note.querySelector("summary").focus();
    }, { once: true });
  });
})();
