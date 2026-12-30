// 侧栏导航按需补全。页面里只带精简的导航（见 overrides/partials/nav-item.html），这里从
// site/nav/<序号>.json（构建时由 scripts/sitebuild/nav_data.py 生成）取目录数据，做两件事：
// 1. 当前所在的大文件夹只输出了当前页前后几项（ul[data-gg-lo]），侧栏显示时把其余的补回来。
// 2. 点收起的文件夹（li[data-gg-path]）时，就地展开它的下一层，不再跳到文件夹首页。
//    展开出来的子文件夹仍是收起的，点了再展开，数据按第一层条目分文件，用到哪份取哪份。
// 生成的 HTML 照搬 Zensical 的 nav-item.html，展开、收起仍由主题的 CSS（复选框）处理。
// 没有 JS 时，精简导航本身就能用：收起的文件夹是链接，截断处有「还有 N 项」链接到文件夹首页。
// 数据和页面对不上（例如缓存里是旧数据）时，先强制重新下载一次，仍对不上就退回原来的链接跳转。
(function () {
  "use strict";
  const archive = document.documentElement.dataset.ggArchive;
  if (archive === "preview") {
    // 仅本地模拟时保留参数。真实存档由回放服务重写链接。
    for (const link of document.querySelectorAll('a[href]:not([href^="#"])')) {
      if (link.origin !== location.origin || !/(?:\.html|\/)$/.test(link.pathname)) continue;
      const query = new URLSearchParams(link.search);
      query.set("archive", "1");
      link.search = query.toString();
    }
  }
  if (archive) return;

  var base = __md_scope;  // 主题已处理各级目录和 404 页的根路径
  var cache = {};

  function load(section, fresh) {
    if (!cache[section] || fresh) {
      cache[section] = fetch(new URL("nav/" + section + ".json", base), fresh ? { cache: "reload" } : {})
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
      cache[section].catch(function () { delete cache[section]; });
    }
    return cache[section];
  }

  // "__nav_2_134_3" → 第 2 个第一层条目下的第 134 个、再下的第 3 个（都从 1 数起）
  function find(path, fresh) {
    var parts = path.replace(/^__nav_/, "").split("_").map(Number);
    return load(parts[0], fresh).then(function (node) {
      for (var i = 1; i < parts.length && node; i++) node = node.c && node.c[parts[i] - 1];
      return node;
    });
  }

  // 先用缓存的数据；链接对不上就强制重新下载一次
  function findChecked(path, check) {
    return find(path).then(function (node) {
      if (node && check(node)) return node;
      return find(path, true).then(function (node) { return node && check(node) ? node : null; });
    });
  }

  // ── 生成 HTML（照搬 nav-item.html）──────────────────────────────────────
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }
  function href(u) { return esc(new URL(u, base).href); }
  function content(node) {
    var icon = node.i ? '<span class="gg-nav-icon gg-i-' + esc(node.i.replace(/\//g, "-")) + '"></span>' : "";
    return icon + '<span class="md-ellipsis">' + esc(node.t) + "</span>";
  }
  function indexOf(node) {
    for (var i = 0; i < node.c.length; i++) if (node.c[i].x) return node.c[i];
    return null;
  }
  // 收起的文件夹链接到哪里：有首页就是首页，否则一路取第一个子项
  function firstUrl(node) {
    if (!node.c) return node.u;
    var index = indexOf(node);
    if (index) return index.u;
    while (node.c) node = node.c[0];
    return node.u;
  }
  var ARROW = '<span class="md-nav__icon md-icon"></span>';

  // 一个条目：页面，或收起的文件夹
  function item(node, path, level) {
    if (!node.c) {
      return '<li class="md-nav__item"><a href="' + href(node.u) + '" class="md-nav__link">' + content(node) + "</a></li>";
    }
    var index = indexOf(node);
    var arrow = !index || node.c.length > 1 ? ARROW : "";
    return '<li class="md-nav__item md-nav__item--pruned md-nav__item--nested" data-gg-path="' + path + '" data-gg-level="' + level + '">'
      + '<a href="' + href(firstUrl(node)) + '" class="md-nav__link">' + content(node) + arrow + "</a></li>";
  }

  function children(node, path, level, from, to) {
    var index = indexOf(node), html = "";
    for (var i = from; i <= to; i++) {
      var child = node.c[i - 1];
      if (child !== index) html += item(child, path + "_" + i, level + 1);
    }
    return html;
  }

  // 展开的文件夹
  function expanded(node, path, level) {
    var index = indexOf(node);
    var label = ' for="' + path + '" id="' + path + '_label" tabindex="0" role="button" aria-expanded="true" data-gg-label';
    var head = !index
      ? '<label class="md-nav__link"' + label + ">" + content(node) + ARROW + "</label>"
      : '<div class="md-nav__link md-nav__container"><a href="' + href(index.u) + '" class="md-nav__link">' + content(node) + "</a>"
        + (node.c.length > 1 ? '<label class="md-nav__link" aria-label="' + esc(node.t) + '的下级条目"' + label + ">" + ARROW + "</label>" : "") + "</div>";
    var list = !index || node.c.length > 1
      ? '<nav class="md-nav" data-md-level="' + level + '" aria-labelledby="' + path + '_label" aria-expanded="true">'
        + '<label class="md-nav__title" for="' + path + '">' + ARROW + esc(node.t) + "</label>"
        + '<ul class="md-nav__list">' + children(node, path, level, 1, node.c.length) + "</ul></nav>"
      : "";
    return '<li class="md-nav__item md-nav__item--nested">'
      + '<input class="md-nav__toggle md-toggle" type="checkbox" id="' + path + '" checked>' + head + list + "</li>";
  }

  // 按链接核对页面和数据：浏览器自动翻译会改掉标题文字，链接不变
  function linksTo(el, node) {
    var a = el.matches("a[href]") ? el : el.querySelector("a[href]");
    return !!a && decodeURI(a.pathname) === decodeURI(new URL(firstUrl(node), base).pathname);
  }

  // ── 1. 补全截断的大文件夹 ──────────────────────────────────────────────
  // 补进来的条目在当前项上方时，侧栏会往下挤；记下当前项的位置，补完后滚回去
  function keepPosition(list, change) {
    var wrap = list.closest(".md-sidebar__scrollwrap");
    // 当前项的链接（页面带目录时还有一个同名的 label，宽屏下隐藏，量不出位置，要跳过）
    var anchor = Array.prototype.find.call(list.querySelectorAll("a.md-nav__link--active"), function (a) { return a.offsetParent; }) || list;
    var before = anchor.getBoundingClientRect().top;
    change();
    if (wrap) wrap.scrollTop += anchor.getBoundingClientRect().top - before;
  }

  var pending = new WeakSet();
  function fill(list) {
    if (pending.has(list)) return;
    var path = list.dataset.ggPath, level = Number(list.dataset.ggLevel);
    var lo = Math.max(1, Number(list.dataset.ggLo)), hi = Number(list.dataset.ggHi);
    var shown = Array.prototype.filter.call(list.children, function (li) { return !li.classList.contains("gg-nav-more"); });
    if (!shown.length) return;
    pending.add(list);
    findChecked(path, function (node) {
      if (!node.c || node.c.length < hi) return false;
      hi = Math.min(hi, node.c.length);
      var index = indexOf(node);
      var items = node.c.slice(lo - 1, hi).filter(function (item) { return item !== index; });
      return items.length === shown.length && linksTo(shown[0], items[0]) && linksTo(shown[shown.length - 1], items[items.length - 1]);
    }).then(function (node) {
      if (!node || !list.isConnected || !visible()) return;
      keepPosition(list, function () {
        list.querySelectorAll(":scope > .gg-nav-more").forEach(function (li) { li.remove(); });
        list.insertAdjacentHTML("afterbegin", children(node, path, level, 1, lo - 1));
        list.insertAdjacentHTML("beforeend", children(node, path, level, hi + 1, node.c.length));
      });
      delete list.dataset.ggLo;
      delete list.dataset.ggHi;
    }).catch(function () { /* 取不到数据就保持精简导航 */ })
      .finally(function () { pending.delete(list); });
  }

  // 窄屏的抽屉和阅读模式下的常驻侧栏都可能一直不打开，先保留可用的精简导航。
  var desktop = matchMedia("(min-width: 76.25em)");
  var drawer = document.getElementById("__drawer");
  function visible() {
    return desktop.matches ? !document.documentElement.hasAttribute("data-gg-reading") : drawer?.checked;
  }
  function fillAll() {
    if (!visible()) return;
    document.querySelectorAll("ul[data-gg-lo]").forEach(fill);
  }

  drawer?.addEventListener("change", fillAll);
  desktop.addEventListener("change", fillAll);
  document.addEventListener("gg-layout-change", fillAll);

  // ── 2. 就地展开收起的文件夹 ────────────────────────────────────────────
  document.addEventListener("click", function (e) {
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var link = e.target.closest && e.target.closest("li[data-gg-path] > a");
    if (!link || !link.querySelector(".md-nav__icon")) return;  // 没有箭头的（只有首页的文件夹）照常跳转
    var li = link.parentElement;
    e.preventDefault();
    e.stopPropagation();  // 别让 navigation.instant 再去跳转
    var path = li.dataset.ggPath, level = Number(li.dataset.ggLevel);
    findChecked(path, function (node) { return !!node.c && linksTo(link, node); }).then(function (node) {
      if (!node) throw new Error("目录数据对不上");
      var focused = document.activeElement === link;  // 要在移除之前看，移除后焦点就丢了
      li.insertAdjacentHTML("afterend", expanded(node, path, level));
      var added = li.nextElementSibling;
      li.remove();
      if (focused) added.querySelector("[data-gg-label], a")?.focus();
    }).catch(function () {
      location.href = link.href;
    });
  }, true);

  // 鼠标移到收起的文件夹上就预先取数据
  document.addEventListener("mouseover", function (e) {
    var li = e.target.closest && e.target.closest("li[data-gg-path]");
    if (li) load(Number(li.dataset.ggPath.replace(/^__nav_/, "").split("_")[0])).catch(function () {});
  });

  // 脚本生成的「展开/收起」按钮：主题只给页面自带的按钮绑了键盘操作，这里补上回车和空格
  document.addEventListener("keydown", function (e) {
    var label = e.target.closest && e.target.closest("label[data-gg-label]");
    if (!label || (e.key !== "Enter" && e.key !== " ")) return;
    e.preventDefault();
    label.click();
  });

  // 开了 navigation.instant 后，换页时侧栏也会整块换掉，每次都要补
  if (window.document$) window.document$.subscribe(fillAll);
  else fillAll();
})();
