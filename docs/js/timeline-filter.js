// 条目里的时间线筛选（目前用在 technology/WAPI.md）。写法见 maintaining/条目组件.md「时间线筛选」。
//
// 页面里的写法：
// - 时间线的每一段带 .tl 和它所属的专题，例如 {: .tl .mii .iwncomm }；没有专题的只写 .tl，只在「全部」里显示。
// - 只在选中某个专题时才显示的说明写 .tl-note 加专题，例如 {: .tl-note .p50 .m8 }。
// - 筛选栏 [data-gg-timeline]：一组按钮 [data-gg-tl-group]（"all" 是全部），每组一串专题标签
//   ul[data-gg-tl-group] > li > button[data-gg-tl-topic]。
//
// 选一组：显示这一组任一专题的段落；再选组里的一个专题：只显示这个专题的段落和说明；再点它：回到整组。
// 内容都在 HTML 里，加载时什么都不做，只在点击时才改动页面，所以不会跳动。
(() => {
  "use strict";

  function apply(bar, group, topic) {
    const article = bar.closest("article") || document;
    bar.dataset.group = group;
    bar.dataset.topic = topic || "";

    for (const button of bar.querySelectorAll("button[data-gg-tl-group]")) {
      button.setAttribute("aria-pressed", String(button.dataset.ggTlGroup === group));
    }
    let topics = [];
    for (const list of bar.querySelectorAll("ul[data-gg-tl-group]")) {
      const open = list.dataset.ggTlGroup === group;
      list.hidden = !open;
      if (open) topics = [...list.querySelectorAll("[data-gg-tl-topic]")].map(chip => chip.dataset.ggTlTopic);
    }
    for (const chip of bar.querySelectorAll("[data-gg-tl-topic]")) {
      chip.setAttribute("aria-pressed", String(chip.dataset.ggTlTopic === topic));
    }

    const items = article.querySelectorAll(".tl");
    let shown = 0;
    for (const item of items) {
      const visible = group === "all" ? true
        : topic ? item.classList.contains(topic)
        : topics.some(t => item.classList.contains(t));
      item.hidden = !visible;
      if (visible) shown++;
    }
    for (const note of article.querySelectorAll(".tl-note")) {
      note.toggleAttribute("data-gg-shown", Boolean(topic) && note.classList.contains(topic));
    }

    const status = bar.querySelector(".gg-timeline-filter__status");
    if (status) {
      status.hidden = group === "all";
      status.textContent = `显示 ${shown} / ${items.length} 段`;
      status.removeAttribute("aria-live");  // 刚显示出来的播报区不会被念，改用全站共用的那个
      window.ggAnnounce?.(group === "all" ? `显示全部 ${items.length} 段` : status.textContent);
    }
  }

  document.addEventListener("click", e => {
    const bar = e.target.closest("[data-gg-timeline]");
    if (!bar) return;
    const groupButton = e.target.closest("button[data-gg-tl-group]");
    const chip = e.target.closest("[data-gg-tl-topic]");
    if (groupButton) {
      if (groupButton.dataset.ggTlGroup !== bar.dataset.group) apply(bar, groupButton.dataset.ggTlGroup, null);
    } else if (chip) {
      const topic = chip.dataset.ggTlTopic;
      apply(bar, bar.dataset.group || "all", bar.dataset.topic === topic ? null : topic);
    }
  });
})();
