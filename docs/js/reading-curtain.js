(() => {
  const curtain = document.querySelector(".gg-curtain");
  if (!curtain) return;
  const dialog = curtain.querySelector("dialog");
  const input = dialog.querySelector("input");
  const error = dialog.querySelector('[role="alert"]');
  const mask = curtain.nextElementSibling;
  const body = mask.firstElementChild;
  // 用行内元素跟随原文换行。先收集文字节点，避免遍历时重复处理。
  const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (node.data.trim() && !node.parentElement.closest("svg, script, style, .footnote-ref, .footnote-backref")) nodes.push(node);
  }
  for (const node of nodes) {
    const ink = document.createElement("span");
    ink.className = "gg-ink";
    node.replaceWith(ink);
    ink.append(node);
  }
  body.classList.add("gg-ink-ready");
  mask.onkeydown = event => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      mask.click();
    }
  };
  dialog.querySelector("button").onclick = () => dialog.close();
  let anchor;
  mask.onclick = event => {
    anchor = null;
    if (event.detail) {
      anchor = Array.from(body.querySelectorAll("h2, p, li, tr, summary, img")).find(el => {
        const rect = el.getBoundingClientRect();
        return rect.top <= event.clientY && rect.bottom >= event.clientY &&
          rect.left <= event.clientX && rect.right >= event.clientX;
      });
    }
    input.value = "";
    error.textContent = "";
    dialog.showModal();
  };
  dialog.querySelector("form").onsubmit = event => {
    event.preventDefault();
    if (input.value !== curtain.dataset.password) {
      error.textContent = "密码不正确，请重试。";
      input.focus();
      input.select();
      return;
    }
    const top = anchor?.getBoundingClientRect().top;
    dialog.close();
    for (const ink of body.querySelectorAll(".gg-ink")) ink.replaceWith(...ink.childNodes);
    curtain.remove();
    // 在长文中间解锁时，保持读者正在看的段落位置。
    mask.replaceWith(...body.childNodes);
    if (anchor) window.scrollBy({ top: anchor.getBoundingClientRect().top - top, behavior: "instant" });
    window.ggAnnounce?.("正文已解锁");
  };
})();
