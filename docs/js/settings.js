// 当前页立即生效。即时导航保留页头和对话框，新正文由 heimu.js 读取相同的偏好。
(() => {
  const dialog = document.getElementById("gg-settings");
  const opener = document.querySelector(".gg-settings-open");
  if (!dialog || !opener) return;
  const root = document.documentElement;
  const fields = dialog.querySelector("form").elements;
  fields.mode.value = root.dataset.ggMode;
  fields.theme.value = root.dataset.ggTheme;
  fields.size.value = root.dataset.ggSize;
  fields.font.value = root.dataset.ggFont;
  fields.codeFont.value = root.dataset.ggCodeFont;
  fields.family.value = root.dataset.ggFamily || "";
  fields.width.value = root.dataset.ggWidth;
  fields.spacing.value = root.dataset.ggSpacing;
  fields.reading.checked = root.hasAttribute("data-gg-reading");
  fields.icons.checked = !root.hasAttribute("data-gg-hide-icons");
  fields.seed.value = root.style.getPropertyValue("--gg-seed") || fields.seed.defaultValue;
  fields.hex.value = fields.seed.value.toUpperCase();
  fields.reduce.checked = root.hasAttribute("data-gg-reduce");
  fields.reveal.checked = root.hasAttribute("data-gg-reveal");
  fields.context.checked = root.hasAttribute("data-gg-context");
  // 背景说明没选过时不保存（undefined），继续按浏览器语言决定，改别的设置不算选过
  let context;
  try { context = __md_get("gg-settings")?.context; } catch {}

  function apply() {
    const prefs = {
      mode: fields.mode.value, theme: fields.theme.value, size: fields.size.value,
      codeFont: fields.codeFont.value, font: fields.font.value, family: fields.family.value.trim(),
      spacing: fields.spacing.value, reading: fields.reading.checked,
      width: fields.width.value, icons: fields.icons.checked, seed: fields.seed.value,
      reduce: fields.reduce.checked, reveal: fields.reveal.checked, context,
    };
    root.dataset.ggMode = prefs.mode;
    root.dataset.ggTheme = prefs.theme;
    const reflow = root.dataset.ggFont !== prefs.font || (root.dataset.ggFamily || "") !== prefs.family ||
      root.dataset.ggSpacing !== prefs.spacing || root.hasAttribute("data-gg-reading") !== prefs.reading ||
      root.dataset.ggWidth !== prefs.width || root.dataset.ggSize !== prefs.size ||
      root.hasAttribute("data-gg-hide-icons") !== !prefs.icons;
    root.dataset.ggCodeFont = prefs.codeFont;
    root.dataset.ggFont = prefs.font;
    root.dataset.ggFamily = prefs.family;
    root.style.setProperty("--gg-family", JSON.stringify(prefs.family));
    root.dataset.ggSize = prefs.size;
    root.dataset.ggWidth = prefs.width;
    root.dataset.ggSpacing = prefs.spacing;
    root.toggleAttribute("data-gg-reading", prefs.reading);
    root.toggleAttribute("data-gg-hide-icons", !prefs.icons);
    root.style.setProperty("--gg-seed", prefs.seed);
    if (reflow) document.dispatchEvent(new Event("gg-layout-change"));
    root.toggleAttribute("data-gg-reduce", prefs.reduce);
    document.dispatchEvent(new Event("gg-mode-change"));
    if (root.hasAttribute("data-gg-reveal") !== prefs.reveal) {
      root.toggleAttribute("data-gg-reveal", prefs.reveal);
      document.dispatchEvent(new Event("gg-reveal-change"));
    }
    if (root.hasAttribute("data-gg-context") !== fields.context.checked) {
      root.toggleAttribute("data-gg-context", fields.context.checked);
      document.dispatchEvent(new Event("gg-context-change"));
    }
    try { __md_set("gg-settings", prefs); } catch {}
  }

  opener.addEventListener("click", () => {
    dialog.showModal();
    dialog.querySelector(".gg-settings-body").scrollTop = 0;
  });

  // 颜色选择器和手动输入共用一个值，输入不完整时保留上一次有效颜色。
  fields.seed.addEventListener("input", () => {
    fields.hex.value = fields.seed.value.toUpperCase();
    apply();
  });
  fields.hex.addEventListener("input", () => {
    const match = fields.hex.value.trim().match(/^#?([0-9a-f]{6})$/i);
    if (!match) return;
    fields.seed.value = "#" + match[1];
    apply();
  });
  fields.hex.addEventListener("blur", () => { fields.hex.value = fields.seed.value.toUpperCase(); });
  fields.hex.addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); fields.hex.blur(); }
  });
  fields.family.addEventListener("input", e => { if (!e.isComposing) apply(); });
  fields.family.addEventListener("compositionend", apply);
  fields.family.addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); fields.family.blur(); }
  });
  dialog.addEventListener("change", e => {
    if (e.target === fields.context) context = fields.context.checked;
    if (e.target.matches('select, [type="radio"], [type="checkbox"]')) apply();
  });
  dialog.querySelector("[data-reset]").addEventListener("click", () => {
    fields.mode.value = "auto";
    fields.theme.value = "blue";
    fields.font.value = "system";
    fields.codeFont.value = "m-plus-1-code";
    fields.family.value = "";
    fields.size.value = fields.width.value = fields.spacing.value = "normal";
    fields.reading.checked = false;
    fields.icons.checked = true;
    fields.seed.value = fields.seed.defaultValue;
    fields.hex.value = fields.seed.value.toUpperCase();
    fields.reduce.checked = fields.reveal.checked = false;
    context = undefined;
    fields.context.checked = root.hasAttribute("data-gg-context-auto");
    apply();
  });
  function close() {
    if (dialog.classList.contains("gg-closing")) return;
    dialog.classList.add("gg-closing");
    const finish = () => {
      dialog.close();
      dialog.classList.remove("gg-closing");
    };
    const exit = dialog.getAnimations().find(a => a.animationName === "gg-settings-out");
    if (exit) exit.finished.then(finish, finish);
    else finish();
  }
  for (const type of ["submit", "cancel"]) {
    dialog.addEventListener(type, e => { e.preventDefault(); close(); });
  }
  dialog.addEventListener("click", e => {
    if (e.target === dialog) close();
  });
})();
