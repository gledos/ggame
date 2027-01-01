// 侧边栏旁边的提示框默认绕开侧边栏排版（过了侧边栏后铺满整行）。
// 但如果侧边栏下方的文字都很短、用不到右边让出来的宽度（包括文字在侧边栏旁边就结束的情况），
// 绕排只会让框的右下角伸出去、空着一截。这时改为整块收窄（sidebar-narrow），框停在侧边栏左边。
// 页尾的脚注面板（.footnote）也这样排，只是有一条排到了侧边栏下面就绕排，不看文字长短；
// 侧边栏快到底了才开始的，直接排到侧边栏下面（sidebar-clear）。
// 子条目卡片（.gg-sub-entries）另外处理，见 shiftCards。
(function () {
  "use strict";

  var BOXES = "details:not(.inline), .admonition:not(.inline), .footnote";

  // 只需判断有没有越过右边界。长表格里命中一次即可，不必测量其余单元格。
  function crossesLimit(box, y, limit) {
    var walker = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
    var range = document.createRange();
    for (var node = walker.nextNode(); node; node = walker.nextNode()) {
      if (!node.textContent.trim()) continue;
      range.selectNodeContents(node);
      var rects = range.getClientRects();
      for (var i = 0; i < rects.length; i++) {
        if (rects[i].top >= y - 1 && rects[i].right > limit) return true;
      }
    }
    for (const el of box.querySelectorAll("img, svg, video, table, pre")) {
      var rect = el.getBoundingClientRect();
      if (rect.bottom > y && rect.right > limit) return true;
    }
    return false;
  }

  // 侧边栏和它旁边的提示框配对。侧边栏可以越过下一个标题，所以往后找时不在普通标题处停下；
  // 只在下一节自己也有侧边栏时停下（那一节的标题带 sidebar-clear，排到这个侧边栏下面，见 extensions/inline_callouts.py）。
  // 紧挨着的几个侧边栏（中间没有别的内容，如 CSGO 条目的两代游戏）上下叠成一列，当成一组，按整组的范围判断。
  function groups() {
    var list = [];
    document.querySelectorAll(".md-typeset details.inline.end, .md-typeset .admonition.inline.end").forEach(function (sidebar) {
      var prev = sidebar.previousElementSibling;
      var last = list[list.length - 1];
      if (last && prev && last.sidebars.indexOf(prev) >= 0) { last.sidebars.push(sidebar); return; }
      list.push({ sidebars: [sidebar], boxes: [] });
    });
    list.forEach(function (group) {
      var lastSidebar = group.sidebars[group.sidebars.length - 1];
      for (var el = lastSidebar.nextElementSibling; el; el = el.nextElementSibling) {
        if (el.matches(".inline.end") || (/^H[1-6]$/.test(el.tagName) && el.classList.contains("sidebar-clear"))) break;
        if (el.matches(BOXES)) group.boxes.push(el);
      }
    });
    return list;
  }

  // start 前面浮动着的侧边栏（连同下外边距）的底边，没有时为 -Infinity
  function floatBottom(start) {
    var bottom = -Infinity;
    for (var el = start.previousElementSibling; el; el = el.previousElementSibling) {
      if (!el.matches(".inline.end")) continue;
      var style = getComputedStyle(el);
      if (style.float !== "none") bottom = Math.max(bottom, el.getBoundingClientRect().bottom + parseFloat(style.marginBottom));
    }
    return bottom;
  }

  // 子条目卡片（.gg-sub-entries）：信息框只挡住下一行一点点时，那一行也只排得下一张，右边空出一格。
  // 这时把标题和卡片一起下移，正好让到信息框下面，这一行就能排两张。
  // 要移的距离超过半张卡片就不移，那样标题上面空得更多。
  function shiftCards() {
    document.querySelectorAll(".gg-sub-entries").forEach(function (list) {
      var start = list.previousElementSibling;
      if (!start || !/^H[1-6]$/.test(start.tagName)) start = list;
      start.style.removeProperty("margin-top");
      var bottom = floatBottom(start);
      var rects = Array.from(list.children, function (card) { return card.getBoundingClientRect(); });
      var beside = rects.filter(function (rect) { return rect.top < bottom; });
      var last = beside[beside.length - 1];
      if (!last || beside.length === rects.length) return;
      var move = Math.ceil(bottom - last.top);
      if (move <= last.height / 2) start.style.marginTop = parseFloat(getComputedStyle(start).marginTop) + move + "px";
    });
  }

  function fit() {
    shiftCards();  // 会改变后面提示框的位置，所以先排
    var list = groups();
    var rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
    // 只恢复收窄的框。下方框的标题样式不影响它自己的顶边，回到侧边栏旁时再恢复。
    list.forEach(function (group) {
      group.boxes.forEach(function (box) {
        if (box.classList.contains("sidebar-narrow")) box.classList.remove("sidebar-narrow");
        if (box.matches(".footnote.sidebar-clear")) box.classList.remove("sidebar-clear");
      });
    });
    list.forEach(function (group) {
      if (!group.boxes.length) {
        group.sidebars.forEach(function (sidebar) {
          ["--gg-corner-top", "--gg-corner-start", "--gg-corner-end"].forEach(function (name) { sidebar.style.removeProperty(name); });
        });
        return;
      }
      var bottom = -Infinity, limit = Infinity, width = 0, room = 0, other = false;
      var floating = getComputedStyle(group.sidebars[0]).float !== "none";
      group.sidebars.forEach(function (sidebar) {
        var rect = sidebar.getBoundingClientRect();
        bottom = Math.max(bottom, rect.bottom);
        // 信息框以外的侧边栏（如活动海报）宽度不一样，收窄的框按实际宽度让开
        width = Math.max(width, rect.width);
        if (!sidebar.matches(".abstract")) other = true;
        // 侧边栏左边、留出间隔后的位置（= 侧边栏的左外边距，见 base.css 的 --gg-infobox-gap / --gg-infobox-text）
        var style = getComputedStyle(sidebar);
        limit = Math.min(limit, rect.left - parseFloat(style.marginLeft));
        room = parseFloat(style.marginBottom);
      });
      // 下方的提示框只改变标题样式，读完这组的位置再一起写入。
      // 收窄会改变后续框的位置，仍须立即生效。
      var below = [], nested = [];
      group.boxes.forEach(function (box) {
        // 已经排到侧边栏底边以下：标题行不用再避开侧边栏（见 base.css 的 .sidebar-below）
        var top = box.getBoundingClientRect().top;
        var footnotes = box.matches(".footnote");
        // 侧边栏只剩约两行高、或者只剩下外边距时才开始的脚注面板，收窄或绕排都不划算，直接排到下面
        if (floating && footnotes && top > bottom - 2 * rem && top < bottom + room) {
          box.classList.add("sidebar-clear");
          return;
        }
        if (top >= bottom) {
          if (!box.classList.contains("sidebar-below")) below.push(box);
          return;
        }
        if (box.classList.contains("sidebar-below")) box.classList.remove("sidebar-below");
        // 侧边栏下方的文字没超过侧边栏左边，说明右边的宽度没用上（多留 1px：浏览器缩放时位置有小数误差）
        if (footnotes ? box.querySelector(":scope > ol > li:last-child").getBoundingClientRect().right <= limit + 1 : !crossesLimit(box, bottom, limit + 1)) {
          box.classList.add("sidebar-narrow");
          if (other) box.style.setProperty("--gg-infobox-width", width + "px");
          else box.style.removeProperty("--gg-infobox-width");
        }
        // 外框还在绕排时，内层标题可能已在侧边栏下方，只剩下外边距挡住箭头。
        else box.querySelectorAll("details:not(.inline)").forEach(function (inner) {
          nested.push([inner, inner.getBoundingClientRect().top >= bottom]);
        });
      });
      below.forEach(function (box) { box.classList.add("sidebar-below"); });
      nested.forEach(function ([inner, isBelow]) { inner.classList.toggle("sidebar-below", isBelow); });
      // 每个侧边栏左上的圆角补块放到它旁边第一个绕排提示框的顶边（见 base.css 的 --gg-corner-top）
      group.sidebars.forEach(function (sidebar) {
        var rect = sidebar.getBoundingClientRect();
        var corner = 0, start = null, end = null;
        for (var i = 0; i < group.boxes.length; i++) {
          if (group.boxes[i].classList.contains("sidebar-narrow")) continue;
          var boxTop = group.boxes[i].getBoundingClientRect().top;
          if (boxTop >= rect.bottom) break;
          if (!start) {
            start = group.boxes[i];
            if (boxTop > rect.top) corner = boxTop - rect.top;
          }
          end = group.boxes[i];
        }
        sidebar.style.setProperty("--gg-corner-top", corner + "px");
        // 脚注面板的圆角比提示框大，补块跟着变
        [["--gg-corner-start", start], ["--gg-corner-end", end]].forEach(function ([name, box]) {
          if (box && box.matches(".footnote")) sidebar.style.setProperty(name, "var(--gg-radius-xl)");
          else sidebar.style.removeProperty(name);
        });
      });
    });
  }

  window.ggFitSidebars = fit;  // settings-init.html 的 ggPlaceContext 在同一帧里用

  // 拖动窗口时每帧合并请求，不等拖动结束。正文栏也会因阅读模式和侧栏开关单独变宽。
  var widths = new WeakMap();
  var sizes = new ResizeObserver(function (entries) {
    var changed = false;
    entries.forEach(function (entry) {
      var next = entry.contentRect.width;
      if (next !== widths.get(entry.target)) changed = true;
      widths.set(entry.target, next);
    });
    if (changed) fit();
  });

  // 提示框展开、收起：open 属性一变就在同一帧里重新判断（MutationObserver 在浏览器画下一帧之前运行）。
  // 用 toggle 事件或延时的话，会先按旧的收窄状态画一帧，框的右边缘闪一下。
  var observer = new MutationObserver(function (records) {
    for (var i = 0; i < records.length; i++) {
      if (records[i].target.tagName === "DETAILS") { fit(); return; }
    }
  });
  function watch() {
    observer.disconnect();
    sizes.disconnect();
    sizes.observe(document.documentElement);
    var article = document.querySelector(".md-content");
    if (article) sizes.observe(article.querySelector("article") || article);
    if (article) observer.observe(article, { attributes: true, attributeFilter: ["open"], subtree: true });
  }

  window.addEventListener("load", fit);
  document.addEventListener("gg-layout-change", fit);
  watch();
  if (window.document$) window.document$.subscribe(watch);
})();
