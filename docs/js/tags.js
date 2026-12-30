// 标签页（tags.html）的排序和筛选。页面内容是构建时生成好的（scripts/sitebuild/tags_page.py），
// 这里只在点击、输入时才改动页面；加载时只给网址指向的标签换底色，所以不会跳动。
// 用事件委托挂在 document 上：开了 navigation.instant 换页后也不用重新绑定。点击在捕获阶段处理（见下）。
//
// 筛选是「分面筛选」，算法在 js/tag-facets.js（和板块首页的条目清单共用）。
// - 只选一个标签时显示它自己的列表；选两个以上时，显示一个合并的列表（.gg-tag--result）。
(() => {
  "use strict";

  const root = () => document.querySelector(".gg-tags");
  const sections = tags => [...tags.querySelectorAll(".gg-tag[data-tag]")];
  const sectionOf = (tags, tag) => tags.querySelector(`.gg-tag[data-tag="${CSS.escape(tag)}"]`);
  const chipOf = (tags, tag) => tags.querySelector(`.gg-filter-chip[data-tag="${CSS.escape(tag)}"]`);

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

  // 从条目的标签点进来（tags.html#标签）时，标出这个标签的列表和上面对应的筛选标签。
  // 不用 :target：即时换页后退、前进时浏览器不更新它。用过筛选或排序后去掉，免得误导。
  function clearTarget(tags) {
    tags.querySelector(".gg-tag--target")?.classList.remove("gg-tag--target");
    tags.querySelector(".gg-filter-chip[aria-current]")?.removeAttribute("aria-current");
  }

  function markTarget() {
    const tags = root();
    if (!tags) return;
    clearTarget(tags);
    let id = location.hash.slice(1);
    try { id = decodeURIComponent(id); } catch { /* 网址里的 % 不完整，按原样找 */ }
    const heading = id && document.getElementById(id);
    const section = heading && heading.closest(".gg-tag[data-tag]");
    if (!section || !tags.contains(section)) return;
    if (section.hidden) {  // 正在筛选别的标签：先清除筛选，目标才看得到
      tags.querySelector("[data-gg-tag-search]").value = "";
      window.ggFacets.select(tags, []);
      apply(tags);
      heading.scrollIntoView();
    }
    section.classList.add("gg-tag--target");
    chipOf(tags, section.dataset.tag)?.setAttribute("aria-current", "true");
  }

  function apply(tags) {
    clearTarget(tags);
    const { chosen, result } = window.ggFacets.update(tags, entriesOf(tags));
    const query = (tags.querySelector("[data-gg-tag-search]")?.value || "").trim().toLowerCase();
    const matches = el => !query || el.dataset.name.toLowerCase().includes(query);
    for (const chip of tags.querySelectorAll(".gg-filter-chip")) {
      chip.parentElement.hidden = !matches(sectionOf(tags, chip.dataset.tag)) && !chosen.includes(chip.dataset.tag);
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

  function sort(tags, by) {
    clearTarget(tags);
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
      window.ggFacets.toggle(tags, chip);
      apply(tags);
    } else if (sorter) {
      sort(tags, sorter.dataset.ggSort);
    } else if (e.target.closest("[data-gg-tag-clear]")) {
      window.ggFacets.select(tags, []);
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
  const start = () => { prepare(); markTarget(); };
  if (window.document$) window.document$.subscribe(start);
  else start();
  addEventListener("hashchange", markTarget);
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
