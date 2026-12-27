// 「全部展开 / 全部收起」按钮：一次打开或收起一节里所有可折叠的提示框（<details>）。
// 目前用在 censorship/游戏审查要求笔记/网络游戏出版合规讲座.md，写法见 maintaining/条目组件.md。
//
// 页面里写一个 <button type="button" class="gg-text-btn" data-gg-details-toggle aria-expanded="false">。
// 作用范围是按钮所在的那一节：往前找到最近的二级、三级标题，往后到下一个二级、三级标题为止；
// 一节里可以放几个按钮（例如开头一个、末尾一个），它们一起变。
// 节里有没打开的就是「全部展开」，全都打开了就是「全部收起」；手动开合某个提示框时按钮的字也跟着变。
// 页面里写好的是「全部展开」（提示框默认收起），加载时脚本什么都不做。
(() => {
  "use strict";

  const HEADING = /^H[23]$/;

  // 按钮所在那一节的顶层元素
  function section(button) {
    const article = button.closest("article");
    if (!article) return [];
    let block = button;
    while (block.parentElement && block.parentElement !== article) block = block.parentElement;
    let start = block;
    while (start.previousElementSibling && !HEADING.test(start.tagName)) start = start.previousElementSibling;
    const blocks = [];
    for (let el = HEADING.test(start.tagName) ? start.nextElementSibling : start; el && !HEADING.test(el.tagName); el = el.nextElementSibling) {
      blocks.push(el);
    }
    return blocks;
  }

  const detailsIn = blocks => blocks.flatMap(el => el.matches("details") ? [el] : [...el.querySelectorAll("details")]);
  const buttonsIn = blocks => blocks.flatMap(el => [...el.querySelectorAll("[data-gg-details-toggle]")]);

  function label(blocks) {
    const open = detailsIn(blocks).every(d => d.open);
    for (const button of buttonsIn(blocks)) {
      button.setAttribute("aria-expanded", String(open));
      button.querySelector(".gg-details-toggle__label").textContent = open ? "全部收起" : "全部展开";
    }
  }

  document.addEventListener("click", e => {
    const button = e.target.closest("[data-gg-details-toggle]");
    if (!button) return;
    const blocks = section(button);
    const open = button.getAttribute("aria-expanded") !== "true";
    for (const d of detailsIn(blocks)) d.open = open;
    label(blocks);
  });

  // 手动开合某个提示框时更新按钮的字（toggle 事件不冒泡，用捕获）
  document.addEventListener("toggle", e => {
    if (!(e.target instanceof HTMLDetailsElement)) return;
    const article = e.target.closest("article");
    if (!article || !article.querySelector("[data-gg-details-toggle]")) return;
    let block = e.target;
    while (block.parentElement && block.parentElement !== article) block = block.parentElement;
    const blocks = section(block);
    if (buttonsIn(blocks).length) label(blocks);
  }, true);
})();
