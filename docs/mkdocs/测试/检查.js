// 测试页共用的自动检查：右下角的结果面板，加上几个量位置用的小工具。只在 mkdocs/测试/ 的页面里用，不发布。
// 用法：页面里先 <script src="检查.js"></script>，再写
//   ggCheck.add(function (report, t) { ... report(元素, "问题说明"); ... });
// 每个检查函数在页面载入、改窗口宽度、提示框展开收起之后重新运行；问题按所在的二级标题归类，
// 列在右下角（✓ 通过、✗ 有问题，点一下跳到那一节），也存进 window.ggCheckProblems，方便在控制台里看。
// 页面要整页打开（直接输地址或刷新）：从站内其它页面点过来，正文里的脚本不会运行。
(function () {
  "use strict";
  var article = document.querySelector("article.md-content__inner") || document.querySelector(".md-typeset");
  var checks = [];
  var notes = [];

  function px(v) { return parseFloat(v) || 0; }

  var tools = {
    article: article,
    px: px,
    rem: function () { return px(getComputedStyle(document.documentElement).fontSize); },
    // 读 CSS 变量（rem 换算成 px）
    varPx: function (el, name) {
      var v = getComputedStyle(el).getPropertyValue(name).trim();
      return /rem$/.test(v) ? px(v) * tools.rem() : px(v);
    },
    // 元素自己和祖先都没有被隐藏（折叠的提示框里除了标题都看不见，浏览器不会把它们算成 display: none）
    visible: function (el) {
      // 在折叠的提示框里（不是它的标题行）就看不见；往上一层层查，折叠框里再套一个折叠框也算
      for (var c = el; c.parentElement; c = c.parentElement) {
        var p = c.parentElement;
        if (p.tagName === "DETAILS" && !p.open && c.tagName !== "SUMMARY") return false;
      }
      for (var e = el; e && e !== document.body; e = e.parentElement) {
        var cs = getComputedStyle(e);
        if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false;
      }
      return true;
    },
    // 两个矩形是否重叠（容差 1px）
    hit: function (a, b) { return a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1; },
    // 一个元素里每段文字的行框
    textRects: function (root, skip) {
      var out = [];
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      var range = document.createRange();
      for (var n = walker.nextNode(); n; n = walker.nextNode()) {
        var el = n.parentElement;
        if (!n.textContent.trim() || (skip && skip(el)) || !tools.visible(el)) continue;
        if (el.closest("script, style, .gg-check")) continue;
        range.selectNodeContents(n);
        Array.prototype.forEach.call(range.getClientRects(), function (r) { if (r.width && r.height) out.push([r, el]); });
      }
      return out;
    },
    // 用在问题说明里：元素开头的几个字
    describe: function (el) {
      var t = (el.textContent || el.getAttribute("alt") || el.tagName).trim().replace(/\s+/g, " ");
      return "「" + (t.length > 14 ? t.slice(0, 14) + "…" : t) + "」";
    },
    // 页尾的脚注面板绕开侧边栏（「环绕」「脚注」两页用）：旁边的条目不压到侧边栏外的那圈底色，过了侧边栏的铺满；
    // 整块收窄（sidebar-narrow）时离侧边栏正好一圈底色
    footnotes: function (report) {
      var panel = tools.article.querySelector(":scope > .footnote");
      var p = panel.getBoundingClientRect(), pad = px(getComputedStyle(panel).paddingRight), narrow = panel.classList.contains("sidebar-narrow");
      var beside = Array.prototype.filter.call(tools.article.querySelectorAll(".inline.end"), function (sb) {
        return getComputedStyle(sb).float !== "none" && tools.visible(sb) && sb.getBoundingClientRect().bottom > p.top;
      });
      var end = p.top;
      beside.forEach(function (sb) {
        var r = sb.getBoundingClientRect(), gap = tools.varPx(sb, "--gg-infobox-gap");
        var zone = { left: r.left - gap, right: r.right, top: r.top - gap, bottom: r.bottom + gap };
        end = Math.max(end, r.bottom + gap + tools.varPx(sb, "--gg-infobox-text"));
        if (narrow && Math.abs(r.left - gap - p.right) > 1) report(panel, "收窄的脚注面板离侧边栏 " + Math.round(r.left - p.right) + "px，应为 " + Math.round(gap) + "px");
        panel.querySelectorAll("li").forEach(function (li) { if (tools.hit(li.getBoundingClientRect(), zone)) report(li, "脚注压到侧边栏：" + tools.describe(li)); });
      });
      panel.querySelectorAll(":scope > ol > li").forEach(function (li) {
        var r = li.getBoundingClientRect();
        if ((narrow || r.top >= end) && Math.abs(p.right - pad - r.right) > 1) report(li, "脚注没有铺满：" + tools.describe(li));
        if (narrow && r.top >= end + r.height) report(li, "已经过了侧边栏，脚注还是窄的：" + tools.describe(li));
      });
    },
    // 面板标题后面的说明，例如「宽窗口」
    note: function (text) { notes.push(text); }
  };

  var panel = document.createElement("aside");
  panel.className = "gg-check";
  panel.style.cssText = "position:fixed;right:1rem;bottom:1rem;z-index:10;max-width:22rem;max-height:60vh;overflow:auto;" +
    "padding:.6rem .8rem;border-radius:.8rem;background:var(--md-default-bg-color);box-shadow:var(--gg-elevation-3);font-size:.65rem;line-height:1.5";

  function title(h) { return h.firstChild ? h.firstChild.textContent.trim() : h.textContent.trim(); }

  function section(el) {
    var found = null;
    article.querySelectorAll("h2").forEach(function (h) {
      if (h.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) found = h;
    });
    return found;
  }

  function run() {
    var problems = [];
    notes = [];
    function report(el, msg) { problems.push({ head: section(el), msg: msg }); }
    checks.forEach(function (fn) {
      try { fn(report, tools); } catch (e) { problems.push({ head: null, msg: "检查脚本出错：" + e.message }); }
    });
    render(problems);
  }

  function render(problems) {
    if (!panel.isConnected) document.body.appendChild(panel);
    var esc = function (s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); };
    var html = "<strong>自动检查</strong>（" + notes.concat(problems.length
      ? "<span style='color:var(--gg-error)'>" + problems.length + " 个问题</span>"
      : "全部通过").join("，") + "）<ul style='margin:.3rem 0 0;padding:0;list-style:none'>";
    var loose = problems.filter(function (p) { return !p.head; });
    if (loose.length) html += "<li style='margin:0;color:var(--gg-error)'>" + loose.map(function (p) { return esc(p.msg); }).join("<br>") + "</li>";
    article.querySelectorAll("h2").forEach(function (h) {
      var mine = problems.filter(function (p) { return p.head === h; });
      html += "<li style='margin:0'><a href='#" + h.id + "'>" + (mine.length ? "✗ " : "✓ ") + esc(title(h)) + "</a>";
      if (mine.length) {
        html += "<ul style='margin:0 0 0 1rem;padding:0;list-style:none'>" + mine.map(function (p) {
          return "<li style='margin:0;color:var(--gg-error)'>" + esc(p.msg) + "</li>";
        }).join("") + "</ul>";
      }
      html += "</li>";
    });
    panel.innerHTML = html + "</ul>";
    window.ggCheckProblems = problems.map(function (p) { return (p.head ? title(p.head) + "：" : "") + p.msg; });
  }

  var timer;
  function schedule() { clearTimeout(timer); timer = setTimeout(run, 300); }
  window.addEventListener("load", schedule);
  window.addEventListener("resize", schedule);
  document.addEventListener("toggle", schedule, true);
  if (document.fonts) document.fonts.ready.then(schedule);
  // 切换亮色、暗色
  new MutationObserver(schedule).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });

  window.ggCheck = {
    add: function (fn) { checks.push(fn); schedule(); },
    run: run
  };
})();
