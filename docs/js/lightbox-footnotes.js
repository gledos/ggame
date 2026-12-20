// GLightbox 从 data-title 读取 HTML。只把图片说明当纯文本，脚注序号取自当前页的脚注列表。
(function () {
  "use strict";

  function scan() {
    var images = document.querySelectorAll("article a:is(.glightbox, .gg-archived-image) > img[data-footnote]");
    if (!images.length) return;
    var numbers = new Map();
    document.querySelectorAll("article .footnote > ol > li").forEach(function (item, index) {
      numbers.set(item.id, index + 1);
    });
    images.forEach(function (img) {
      var id = "fn:" + img.dataset.footnote;
      var number = numbers.get(id);
      if (!number) return;
      var link = document.createElement("a");
      link.className = "gg-lightbox-note";
      if (img.matches(".only-dark, .only-light")) link.dataset.logoTheme = "";
      if (img.dataset.logoBg) link.dataset.logoBg = img.dataset.logoBg;
      link.href = "#" + encodeURIComponent(id).replace("%3A", ":");
      link.textContent = "[" + number + "]";
      link.setAttribute("aria-label", "查看图片来源，脚注 " + number);
      if (img.parentElement.classList.contains("gg-archived-image")) {
        if (img.parentElement.nextElementSibling?.matches("sup[data-gg-source]")) return;
        const ref = document.createElement("sup");
        ref.dataset.ggSource = "";
        ref.appendChild(link);
        img.parentElement.after(ref);
        return;
      }
      var caption = document.createElement("span");
      caption.textContent = img.alt;
      caption.appendChild(link);
      img.parentElement.dataset.title = caption.innerHTML;
    });
  }

  // 灯箱关闭动画结束后才会恢复页面滚动。等它移除遮罩再定位，也处理重复点同一脚注。
  document.addEventListener("click", function (event) {
    var link = event.target.closest(".gslide-title .gg-lightbox-note");
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var box = link.closest(".glightbox-container");
    var close = box && box.querySelector(".gclose");
    var note = document.getElementById(decodeURIComponent(link.hash.slice(1)));
    if (!close || !note) return;
    event.preventDefault();
    event.stopPropagation();
    var observer = new MutationObserver(function () {
      if (box.isConnected) return;
      observer.disconnect();
      if (!note.isConnected) return;
      location.hash = link.hash;
      note.scrollIntoView({ block: "center" });
    });
    observer.observe(box.parentNode, { childList: true });
    close.click();
  }, true);

  if (window.document$) window.document$.subscribe(scan);
  else document.addEventListener("DOMContentLoaded", scan);
})();
