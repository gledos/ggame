// 只处理等宽文字。按字素簇分组，避免把国旗、肤色和 ZWJ 表情拆成多个字符。
(() => {
  if (!Intl.Segmenter) return;
  const segmenter = new Intl.Segmenter(undefined, { granularity: "grapheme" });
  const emoji = /[\p{Emoji_Presentation}\uFE0F\u20E3]/u;

  // 保留原文字，复制时不带额外字符。适配系统 Emoji 字体、折叠内容和字号变化。
  const fit = new ResizeObserver(entries => {
    for (const { target, contentRect } of entries) {
      if (!contentRect.width) continue;
      const cell = parseFloat(getComputedStyle(target).fontSize);
      target.style.transform = "scale(" + Math.min(1, cell / contentRect.width) + ")";
    }
  });

  function wrap(node) {
    const text = node.data;
    if (!emoji.test(text)) return;
    const fragment = document.createDocumentFragment();
    let start = 0;
    for (const { segment, index } of segmenter.segment(text)) {
      if (!emoji.test(segment) || segment.includes("\uFE0E")) continue;
      if (start < index) fragment.append(text.slice(start, index));
      const cell = document.createElement("span");
      const glyph = document.createElement("span");
      cell.className = "gg-code-emoji";
      glyph.textContent = segment;
      cell.append(glyph);
      fragment.append(cell);
      start = index + segment.length;
    }
    if (!start) return;
    if (start < text.length) fragment.append(text.slice(start));
    node.replaceWith(fragment);
  }

  function setup() {
    fit.disconnect();
    for (const block of document.querySelectorAll(".md-typeset :is(pre, code, samp)")) {
      if (block.parentElement.closest("pre, code, samp") || !emoji.test(block.textContent)) continue;
      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walker.nextNode()) {
        if (!walker.currentNode.parentElement.closest(".gg-code-emoji")) nodes.push(walker.currentNode);
      }
      nodes.forEach(wrap);
      block.querySelectorAll(".gg-code-emoji > span").forEach(el => fit.observe(el));
    }
  }
  if (window.document$) window.document$.subscribe(setup);
  else setup();
})();
