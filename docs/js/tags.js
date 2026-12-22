// 标签页（tags.html）的排序和筛选。页面内容是构建时生成好的（scripts/tags_page.py），
// 这里只在点击、输入时才改动页面，加载时什么都不做，所以不会跳动。
// 用事件委托挂在 document 上：开了 navigation.instant 换页后也不用重新绑定。点击在捕获阶段处理（见下）。
//
// 筛选是「分面筛选」：选中的标签取交集（同时有这些标签的条目）。
// - 选中标签后，还能继续缩小范围的标签照常显示，数字变成「加上它之后还剩几篇」；
//   和已选的没有共同条目的标签变暗（gg-filter-chip--dim），数字仍是它自己的篇数。
// - 点亮着的标签：加进筛选；点变暗的标签：取消之前的选择，只选它；点已选的标签：取消选中。
// - 只选一个标签时显示它自己的列表；选两个以上时，显示一个合并的列表（.gg-tag--result）。
(() => {
  "use strict";

  const root = () => document.querySelector(".gg-tags");
  const sections = tags => [...tags.querySelectorAll(".gg-tag[data-tag]")];
  const sectionOf = (tags, tag) => tags.querySelector(`.gg-tag[data-tag="${CSS.escape(tag)}"]`);
  const chipOf = (tags, tag) => tags.querySelector(`.gg-filter-chip[data-tag="${CSS.escape(tag)}"]`);
  const pressed = tags => [...tags.querySelectorAll('.gg-filter-chip[aria-pressed="true"]')].map(chip => chip.dataset.tag);

  // 每个标签下有哪些条目（按链接地址），第一次点击时从页面里读出来
  const entries = new WeakMap();
  function entriesOf(tags) {
    if (!entries.has(tags)) {
      const map = new Map();
      for (const section of sections(tags)) {
        map.set(section.dataset.tag, new Set([...section.querySelectorAll("li > a[href]")].map(a => a.getAttribute("href"))));
      }
      entries.set(tags, map);
    }
    return entries.get(tags);
  }

  function intersect(map, chosen) {
    let result = null;
    for (const tag of chosen) {
      const set = map.get(tag);
      result = result ? new Set([...result].filter(href => set.has(href))) : new Set(set);
    }
    return result;
  }

  // 选了两个以上标签时的合并列表：标题是「#A + #B」和篇数，行从第一个标签的列表里复制
  function showResult(tags, chosen, result) {
    let box = tags.querySelector(".gg-tag--result");
    if (chosen.length < 2) {
      box?.remove();
      return;
    }
    if (!box) {
      box = document.createElement("section");
      box.className = "gg-tag gg-tag--result";
      box.setAttribute("aria-live", "polite");
      tags.querySelector(".gg-tags__lists").prepend(box);
    }
    const title = document.createElement("h2");
    for (const [i, tag] of chosen.entries()) {
      if (i) title.append("+");
      // # 和标签名放在同一个 span 里，免得被 h2 的 flex 间距隔开
      const name = document.createElement("span");
      const hash = document.createElement("span");
      hash.className = "gg-tag__hash";
      hash.setAttribute("aria-hidden", "true");
      hash.textContent = "#";
      name.append(hash, sectionOf(tags, tag).dataset.name);
      title.append(name);
    }
    const count = document.createElement("span");
    count.className = "gg-tag__count";
    count.textContent = `${result.size} 篇`;
    title.append(count);

    const list = document.createElement("ul");
    for (const a of sectionOf(tags, chosen[0]).querySelectorAll("li > a[href]")) {
      if (result.has(a.getAttribute("href"))) list.append(a.parentElement.cloneNode(true));
    }
    box.replaceChildren(title, list);
  }

  function apply(tags) {
    const chosen = pressed(tags);
    const map = entriesOf(tags);
    const result = chosen.length ? intersect(map, chosen) : null;
    const query = (tags.querySelector("[data-gg-tag-search]")?.value || "").trim().toLowerCase();
    const matches = el => !query || el.dataset.name.toLowerCase().includes(query);

    for (const chip of tags.querySelectorAll(".gg-filter-chip")) {
      const tag = chip.dataset.tag;
      const count = chip.querySelector(".gg-filter-chip__count");
      count.dataset.total ??= count.textContent;
      const isChosen = chosen.includes(tag);
      const left = result && !isChosen ? [...map.get(tag)].filter(href => result.has(href)).length : 0;
      chip.classList.toggle("gg-filter-chip--dim", Boolean(result) && !isChosen && !left);
      count.textContent = left || count.dataset.total;
      chip.parentElement.hidden = !matches(sectionOf(tags, tag)) && !isChosen;
    }
    for (const section of sections(tags)) {
      section.hidden = chosen.length === 1 ? section.dataset.tag !== chosen[0]
        : chosen.length ? true
        : !matches(section);
    }
    showResult(tags, chosen, result);
    tags.querySelector("[data-gg-tag-clear]").hidden = !chosen.length;
    window.ggAnnounce?.(result ? `筛选出 ${result.size} 篇条目`
      : `显示 ${tags.querySelectorAll(".gg-tags__chips li:not([hidden])").length} 个标签`);
  }

  function toggle(tags, chip) {
    if (chip.getAttribute("aria-pressed") === "true") {
      chip.setAttribute("aria-pressed", "false");
    } else {
      // 变暗的标签和已选的没有共同条目：改成只选它
      if (chip.classList.contains("gg-filter-chip--dim")) {
        for (const tag of pressed(tags)) chipOf(tags, tag).setAttribute("aria-pressed", "false");
      }
      chip.setAttribute("aria-pressed", "true");
    }
    apply(tags);
  }

  function sort(tags, by) {
    const order = (a, b) => by === "name"
      ? a.dataset.name.localeCompare(b.dataset.name, "zh-CN")
      : b.dataset.count - a.dataset.count || a.dataset.name.localeCompare(b.dataset.name, "en");
    const sorted = sections(tags).sort(order);
    tags.querySelector(".gg-tags__lists").append(...sorted);
    const chips = tags.querySelector(".gg-tags__chips");
    chips.append(...sorted.map(section => chipOf(tags, section.dataset.tag).parentElement));
    for (const button of tags.querySelectorAll("[data-gg-sort]")) {
      button.setAttribute("aria-pressed", String(button.dataset.ggSort === by));
    }
  }

  document.addEventListener("click", e => {
    const tags = root();
    if (!tags || !tags.contains(e.target)) return;
    const chip = e.target.closest(".gg-filter-chip");
    const sorter = e.target.closest("[data-gg-sort]");
    if (chip) {
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      // 有脚本时点标签是筛选；没有脚本时它是跳到该标签的链接。
      // 在捕获阶段拦下，不让主题的换页脚本（navigation.instant）把它当成锚点跳转
      e.preventDefault();
      e.stopPropagation();
      toggle(tags, chip);
    } else if (sorter) {
      sort(tags, sorter.dataset.ggSort);
    } else if (e.target.closest("[data-gg-tag-clear]")) {
      for (const tag of pressed(tags)) chipOf(tags, tag).setAttribute("aria-pressed", "false");
      apply(tags);
    }
  }, true);

  // 有脚本时标签是筛选按钮：告诉读屏软件它的角色和是否选中，并支持空格
  const prepare = () => {
    for (const chip of root()?.querySelectorAll(".gg-filter-chip:not([role])") || []) {
      chip.setAttribute("role", "button");
      chip.setAttribute("aria-pressed", "false");
    }
  };
  if (window.document$) window.document$.subscribe(prepare);
  else prepare();
  document.addEventListener("keydown", e => {
    if (e.key !== " " || !e.target.matches?.(".gg-tags .gg-filter-chip")) return;
    e.preventDefault();
    if (!e.repeat) e.target.click();
  });

  document.addEventListener("input", e => {
    const tags = root();
    if (tags && e.target.matches("[data-gg-tag-search]")) apply(tags);
  });
})();
