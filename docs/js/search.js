// 站内搜索：用 Pagefind 的索引（site/pagefind/，构建时生成），界面仿照 Zensical 原生搜索框。
//
// 外观：DOM 结构和类名照搬原生，样式是原生那份的副本（docs/css/search-dialog.css），放进 Shadow DOM。
// 原生的类名是压缩过的短名，对应关系：
//   r 对话框  s 背景遮罩（x 隐藏中）  n 面板（g 隐藏中）  w 左栏  k 顶栏  e 图标按钮  c 输入框
//   a 结果滚动区  u 结果数  f 结果列表  i 结果项（B 当前项）  C 结果内容  v 标题  l 路径  p 摘要
//   z 滚动到底的哨兵  o 筛选栏（g 收起）  j 筛选内容  R/X 标题  I 仅读屏可见  F 标签列表
//   t 标签按钮（h 已选）  q 标签名  A 数量  y 筛选按钮上的角标
//
// 排序：Pagefind 按词频排序，标题命中的加分偏弱。构建时 scripts/pagefind_titles.py 生成
// pagefind/titles.json（结果 id → 页面标题），这里按标题分档重排：
// 标题等于搜索词 > 以搜索词开头 > 包含搜索词 > 包含全部词 > 其余；同档内保持 Pagefind 的顺序。
(() => {
  "use strict";

  const PAGE_SIZE = 10;        // 每次渲染的页面数
  const SUB_RESULTS = 2;       // 每个页面下面最多列出几个小节
  const config = JSON.parse(document.getElementById("__config")?.textContent || "{}");
  const base = new URL((config.base || ".") + "/", location.href);
  const asset = path => new URL(path, base).href;

  const ICON_SEARCH = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m21 21-4.34-4.34"></path><circle cx="11" cy="11" r="8"></circle></svg>';
  const ICON_FILTER = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 5h20"></path><path d="M6 12h12"></path><path d="M9 19h6"></path></svg>';

  // ---------- Pagefind ----------

  let engine;                  // Promise<{ pagefind, titles }>
  function load() {
    engine ??= (async () => {
      const pagefind = await import(asset("pagefind/pagefind.js"));
      await pagefind.options({ excerptLength: 40 });
      const [titles] = await Promise.all([
        fetch(asset("pagefind/titles.json")).then(r => r.ok ? r.json() : {}).catch(() => ({})),
        pagefind.init(),
      ]);
      return { pagefind, titles };
    })();
    engine.catch(() => { engine = undefined; });
    return engine;
  }

  const norm = s => s.toLowerCase().replace(/\s+/g, "");
  const termsOf = q => q.toLowerCase().split(/\s+/).filter(Boolean);
  function tier(title, query) {
    const t = norm(title), n = norm(query), terms = termsOf(query);
    if (!n) return 4;
    if (t === n) return 0;
    if (t.startsWith(n)) return 1;
    if (t.includes(n)) return 2;
    if (terms.length > 1 && terms.every(w => t.includes(w))) return 3;
    return 4;
  }

  // ---------- 文本处理 ----------

  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  // Pagefind 分词时在中文词之间插入零宽空格，显示前去掉
  const clean = s => (s || "").replace(/\u200b/g, "");
  // Pagefind 在段落、表格单元格之间补了英文句点（「受理. 二、」），中文后面的去掉；
  // 原生的高亮写法是 <mark><u>…</u></mark>
  const CJK = "[\\u3000-\\u30ff\\u3400-\\u9fff\\uff00-\\uffef]";
  const markExcerpt = html => clean(html)
    .replace(new RegExp(`(${CJK}(?:</mark>)?)\\. `, "g"), "$1 ")
    .replace(/^\. /, "")
    .replace(/<mark>(.*?)<\/mark>/g, "<mark><u>$1</u></mark>");
  const plain = html => clean(html).replace(/<[^>]+>/g, "").replace(/[.\s]+$/, "").trim();
  function markTitle(title, query) {
    const terms = [...new Set(termsOf(query))].sort((a, b) => b.length - a.length);
    if (!terms.length) return esc(title);
    const lower = title.toLowerCase(), hit = new Array(title.length).fill(false);
    for (const term of terms) {
      for (let i = lower.indexOf(term); i !== -1; i = lower.indexOf(term, i + 1)) {
        for (let j = i; j < i + term.length; j++) hit[j] = true;
      }
    }
    let out = "", open = false;
    for (let i = 0; i < title.length; i++) {
      if (hit[i] !== open) { out += hit[i] ? "<mark><u>" : "</u></mark>"; open = hit[i]; }
      out += esc(title[i]);
    }
    return out + (open ? "</u></mark>" : "");
  }

  // ---------- 界面 ----------

  let ui;                      // 懒建立：第一次打开时
  const state = { query: "", tags: new Set(), results: [], shown: 0, seq: 0, active: -1, filtersOpen: null };

  function build() {
    const host = document.createElement("div");
    host.style.cssText = "position: fixed; height: 100%; top: 0; z-index: 4";
    const root = host.attachShadow({ mode: "open" });
    root.innerHTML = `
      <link rel="stylesheet" href="${esc(asset("css/search-dialog.css"))}">
      <dialog class="r" aria-label="站内搜索" aria-modal="true">
        <div class="s"></div>
        <div class="n">
          <div class="w">
            <div class="k">
              <button type="button" class="e" data-close aria-label="关闭搜索">${ICON_SEARCH}</button>
              <div class="c"><input type="text" name="search" role="combobox" aria-label="查找" aria-autocomplete="list"
                aria-controls="gg-results" aria-expanded="true" autocapitalize="off" autocomplete="off" autocorrect="off"
                spellcheck="false" placeholder="查找" dir="auto"></div>
              <button type="button" class="e" data-filters aria-label="筛选" aria-controls="gg-filters" aria-expanded="false">${ICON_FILTER}</button>
            </div>
            <div class="a" tabindex="-1">
              <div class="u" role="status" aria-live="polite" aria-atomic="true"></div>
              <ol class="f" id="gg-results" role="listbox"></ol>
              <div class="z"></div>
            </div>
          </div>
          <div class="o g" id="gg-filters" aria-hidden="true">
            <div class="j">
              <h3 class="R">筛选</h3>
              <h4 class="X" id="gg-tags-title">标签</h4>
              <span class="I" id="gg-tags-hint">选中多个标签时，只列出同时带有这些标签的页面。</span>
              <ol class="F" role="toolbar" aria-orientation="vertical" aria-labelledby="gg-tags-title" aria-describedby="gg-tags-hint"></ol>
            </div>
          </div>
        </div>
      </dialog>`;
    document.body.append(host);

    const $ = sel => root.querySelector(sel);
    // 样式表是异步加载的：没加载完就显示，对话框会先按浏览器默认样式出现在顶部，再跳到中间。
    // 所以在加载完之前让对话框保持透明（见 open()）
    const sheet = $("link");
    let styled = false;
    const whenStyled = new Promise(resolve => {
      const done = () => { styled = true; resolve(); };
      sheet.addEventListener("load", done, { once: true });
      sheet.addEventListener("error", done, { once: true });
    });
    ui = {
      dialog: $("dialog"), backdrop: $(".s"), panel: $(".n"), input: $("input"),
      status: $(".u"), list: $(".f"), scroller: $(".a"), sentinel: $(".z"),
      filters: $(".o"), tagList: $(".F"), filterButton: $("[data-filters]"),
      isStyled: () => styled, whenStyled,
    };

    ui.backdrop.addEventListener("click", close);
    $("[data-close]").addEventListener("click", close);
    ui.dialog.addEventListener("cancel", e => { e.preventDefault(); close(); });
    ui.filterButton.addEventListener("click", () => setFiltersOpen(ui.filters.classList.contains("g")));

    // 结果链接在 Shadow DOM 里，Zensical 的 navigation.instant 认不出来，会整页重载。
    // 普通点击时关掉对话框，换成在页面里点一个同地址的链接，让它走局部更新。
    ui.list.addEventListener("click", e => {
      const a = e.target.closest("a[href]");
      if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      close();
      const proxy = Object.assign(document.createElement("a"), { href: a.href, hidden: true });
      document.body.append(proxy);
      proxy.click();
      proxy.remove();
    });

    let timer;
    ui.input.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => search(ui.input.value), 120);
    });
    ui.input.addEventListener("keydown", onKey);

    ui.tagList.addEventListener("click", e => {
      const button = e.target.closest("button[data-tag]");
      if (!button) return;
      const tag = button.dataset.tag;
      state.tags.has(tag) ? state.tags.delete(tag) : state.tags.add(tag);
      search(ui.input.value);
    });
    ui.tagList.addEventListener("keydown", e => {
      if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
      const buttons = [...ui.tagList.querySelectorAll("button")];
      const i = buttons.indexOf(root.activeElement);
      buttons[Math.max(0, Math.min(buttons.length - 1, i + (e.key === "ArrowDown" ? 1 : -1)))]?.focus();
      e.preventDefault();
    });

    new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) renderMore();
    }, { root: ui.scroller, rootMargin: "200px" }).observe(ui.sentinel);
  }

  function setFiltersOpen(open) {
    state.filtersOpen = open;
    ui.filters.classList.toggle("g", !open);
    ui.filters.setAttribute("aria-hidden", String(!open));
    ui.filterButton.setAttribute("aria-expanded", String(open));
  }

  let closeTimer = null;        // 关闭动画进行中（250 ms）
  const isOpen = () => ui?.dialog.open && closeTimer === null;

  // 鼠标移到搜索按钮上、或按钮获得焦点时就建好对话框，提前下载样式表和 Pagefind
  function prepare() {
    if (!ui) build();
    load();
  }

  function open() {
    prepare();
    clearTimeout(closeTimer);
    closeTimer = null;
    ui.backdrop.classList.remove("x");
    ui.panel.classList.remove("g");
    // 宽屏默认展开筛选栏，窄屏默认收起（和原生一样，窄屏时筛选栏盖在结果上）
    if (state.filtersOpen === null) setFiltersOpen(matchMedia("(min-width: 681px)").matches);
    if (!ui.dialog.open) {
      // 第一次打开时样式表可能还在路上：先透明地打开，输入框照样能接住键盘输入，样式到了再显示
      if (!ui.isStyled()) {
        ui.dialog.style.opacity = "0";
        ui.whenStyled.then(() => { ui.dialog.style.opacity = ""; });
      }
      ui.dialog.showModal();
    }
    ui.input.focus();
    ui.input.select();
    if (!state.results.length) search(ui.input.value);
  }

  function close() {
    if (!isOpen()) return;
    ui.backdrop.classList.add("x");
    ui.panel.classList.add("g");
    closeTimer = setTimeout(() => { closeTimer = null; ui.dialog.close(); }, 250);
  }

  // ---------- 搜索 ----------

  async function search(query) {
    const seq = ++state.seq;
    state.query = query.trim();
    const { pagefind, titles } = await load();
    const filters = state.tags.size ? { tag: [...state.tags] } : {};
    let response;
    if (state.query) response = await pagefind.search(state.query, { filters });
    else if (state.tags.size) response = await pagefind.search(null, { filters });
    const totals = response ? null : await pagefind.filters();
    if (seq !== state.seq) return;      // 输入已经变了

    const results = response?.results || [];
    state.results = results
      .map((result, index) => ({ result, index, tier: tier(titles[result.id] || "", state.query) }))
      .sort((a, b) => a.tier - b.tier || a.index - b.index)
      .map(entry => entry.result);
    state.shown = 0;
    state.active = -1;
    ui.list.replaceChildren();
    ui.scroller.scrollTop = 0;
    ui.status.textContent = response
      ? (results.length ? `找到 ${results.length} 个页面` : "没有找到符合条件的页面")
      : "";
    renderTags(response ? response.filters?.tag : totals?.tag);
    await renderMore();
  }

  let rendering = false;
  async function renderMore() {
    if (rendering || state.shown >= state.results.length) return;
    rendering = true;
    const seq = state.seq;
    const batch = state.results.slice(state.shown, state.shown + PAGE_SIZE);
    const pages = await Promise.all(batch.map(r => r.data()));
    rendering = false;
    if (seq !== state.seq) return;
    state.shown += batch.length;
    const html = pages.map(renderPage).join("");
    ui.list.insertAdjacentHTML("beforeend", html);
    if (state.active === -1 && ui.list.querySelector("a")) setActive(0);
    // 结果太少、没撑满滚动区时，哨兵一直可见，IntersectionObserver 不会再触发
    if (ui.scroller.scrollHeight <= ui.scroller.clientHeight + 200) renderMore();
  }

  function renderPage(page) {
    const title = clean(page.meta.title || page.url);
    const path = clean(page.meta.path || "").split(" › ").filter(Boolean);
    const q = state.query;
    // 页面本身：摘要取正文第一个小节（标题之前那段）的命中，没有就用整页摘要
    const top = page.sub_results.find(s => !s.url.includes("#"));
    let excerpt = top ? top.excerpt : page.excerpt;
    if (norm(plain(excerpt)) === norm(title)) excerpt = "";   // 只命中了标题，和原生一样不显示摘要
    const items = [item(page.url, markTitle(title, q), [...path, title], excerpt)];
    // 页面里的小节：标题含搜索词的优先，其次按命中次数
    const sections = page.sub_results
      .filter(s => s.url.includes("#") && s.locations?.length)
      .map((s, i) => ({ s, i, score: tier(clean(s.title), q) < 4 ? 1000 : s.locations.length }))
      .sort((a, b) => b.score - a.score || a.i - b.i)
      .slice(0, SUB_RESULTS)
      .map(({ s }) => item(s.url, markTitle(clean(s.title), q), [...path, title], s.excerpt));
    return items.concat(sections).join("");
  }

  let itemId = 0;
  function item(url, titleHtml, path, excerpt) {
    const id = `gg-result-${++itemId}`;
    return `<li role="presentation"><a id="${id}" class="i" role="option" tabindex="-1" aria-selected="false"
      aria-labelledby="${id}-title" href="${esc(new URL(url, location.origin).href)}"><div class="C">
      <h2 id="${id}-title" class="v">${titleHtml}</h2>
      <menu class="l">${path.map(p => `<li>${esc(p)}</li>`).join("")}</menu>
      <div class="p">${state.query ? markExcerpt(excerpt) : ""}</div></div></a></li>`;
  }

  function renderTags(counts = {}) {
    // 选中的标签一直显示；其余只列出在当前结果里出现过的，按数量排序
    const tags = Object.entries(counts)
      .filter(([tag, n]) => n > 0 || state.tags.has(tag))
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    for (const tag of state.tags) if (!(tag in counts)) tags.unshift([tag, 0]);
    ui.tagList.innerHTML = tags.map(([tag, n], i) => `<li role="presentation"><button type="button"
      class="t${state.tags.has(tag) ? " h" : ""}" data-tag="${esc(tag)}" aria-pressed="${state.tags.has(tag)}"
      tabindex="${i ? -1 : 0}"><span class="q">${esc(tag)}</span><span class="A">${n}</span></button></li>`).join("");
    ui.filterButton.querySelector(".y")?.remove();
    if (state.tags.size) ui.filterButton.insertAdjacentHTML("beforeend", `<span class="y">${state.tags.size}</span>`);
  }

  // ---------- 键盘 ----------

  function links() { return [...ui.list.querySelectorAll("a.i")]; }
  function setActive(i) {
    const all = links();
    if (!all.length) return;
    state.active = Math.max(0, Math.min(all.length - 1, i));
    all.forEach((a, j) => {
      a.classList.toggle("B", j === state.active);
      a.setAttribute("aria-selected", String(j === state.active));
    });
    ui.input.setAttribute("aria-activedescendant", all[state.active].id);
    all[state.active].scrollIntoView({ block: "nearest" });
  }
  function onKey(e) {
    if (e.isComposing) return;           // 输入法正在选字
    if (e.key === "ArrowDown") { setActive(state.active + 1); e.preventDefault(); }
    else if (e.key === "ArrowUp") { setActive(state.active - 1); e.preventDefault(); }
    else if (e.key === "Enter") {
      const a = links()[state.active];
      if (a) { e.preventDefault(); a.click(); }
    }
  }

  // ---------- 入口 ----------

  document.addEventListener("click", e => {
    const opener = e.target.closest("[data-gg-search-open]");
    if (opener) { e.preventDefault(); open(); }
  });
  for (const button of document.querySelectorAll("[data-gg-search-open]")) {
    button.addEventListener("pointerenter", prepare, { once: true });
    button.addEventListener("focus", prepare, { once: true });
  }
  document.addEventListener("keydown", e => {
    if (e.defaultPrevented || e.isComposing) return;
    const typing = e.target.closest?.("input, textarea, select, [contenteditable]");
    const shortcut = ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")
      || (!typing && !e.metaKey && !e.ctrlKey && !e.altKey && (e.key === "/" || e.key === "s" || e.key === "f"));
    if (shortcut) { e.preventDefault(); isOpen() ? close() : open(); }
  });
  // 点结果跳到同一页的其它小节、或经 navigation.instant 换页时，页面不会重新加载，要自己关掉对话框
  addEventListener("hashchange", close);
  window.location$?.subscribe(() => close());
})();
