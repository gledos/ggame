// 标签的「分面筛选」：标签页（js/tags.js）和板块首页的条目清单（js/category-listing.js）共用。
// 选中的标签取交集（同时有这些标签的条目）。
// - 选中标签后，还能继续缩小范围的标签照常显示，数字变成「加上它之后还剩几篇」；
//   和已选的没有共同条目的标签变暗（gg-filter-chip--dim），数字仍是它自己的篇数。
// - 点亮着的标签：加进筛选；点变暗的标签：取消之前的选择，只选它；点已选的标签：取消选中。
// root 是包着筛选标签（.gg-filter-chip[data-tag]）的元素；map 是 标签 → Set(条目)，条目可以是任何值。
window.ggFacets = (() => {
  "use strict";

  const chips = root => [...root.querySelectorAll(".gg-filter-chip")];
  const pressed = root => chips(root).filter(chip => chip.getAttribute("aria-pressed") === "true").map(chip => chip.dataset.tag);

  function select(root, tags) {
    for (const chip of chips(root)) chip.setAttribute("aria-pressed", String(tags.includes(chip.dataset.tag)));
  }

  function toggle(root, chip) {
    const { tag } = chip.dataset, chosen = pressed(root);
    if (chosen.includes(tag)) select(root, chosen.filter(other => other !== tag));
    else select(root, chip.classList.contains("gg-filter-chip--dim") ? [tag] : [...chosen, tag]);
  }

  // 同时有这些标签的条目；一个都没选时是 null
  function intersect(map, chosen) {
    let result = null;
    for (const tag of chosen) {
      const set = map.get(tag) || new Set();
      result = result ? new Set([...result].filter(entry => set.has(entry))) : new Set(set);
    }
    return result;
  }

  // 按当前选择更新各标签的数字和明暗，返回 { chosen, result }
  function update(root, map) {
    const chosen = pressed(root), result = intersect(map, chosen);
    for (const chip of chips(root)) {
      const { tag } = chip.dataset;
      const count = chip.querySelector(".gg-filter-chip__count");
      count.dataset.total ??= count.textContent;
      const isChosen = chosen.includes(tag);
      const left = result && !isChosen ? [...map.get(tag)].filter(entry => result.has(entry)).length : 0;
      chip.classList.toggle("gg-filter-chip--dim", Boolean(result) && !isChosen && !left);
      count.textContent = left || count.dataset.total;
    }
    return { chosen, result };
  }

  return { select, toggle, update };
})();
