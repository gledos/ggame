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
// pagefind/titles.json（结果 id → [页面标题, 别名, 标签]，同义词组，以及可以直达的小标题），这里按标题分档重排：
// 标题等于搜索词 > 以搜索词开头 > 包含搜索词 > 包含全部词 > 其余；同档内保持 Pagefind 的顺序。
// 别名（front matter 的 search_aliases）按同样的办法分档，排在同档的标题后面。
// 搜索词等于板块首页的小标题，或等于小标题的别名（data-search-aliases）时，这一节排在最前，
// 只让位给标题或别名相同的页面。
(() => {
  "use strict";

  // 存档直接使用搜索入口的普通链接，不预加载 Pagefind 和弹窗样式。
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const PAGE_SIZE = 10;        // 每次渲染的页面数
  const SUB_RESULTS = 2;       // 每个页面下面最多列出几个小节
  const base = __md_scope;  // 主题已处理各级目录和 404 页的根路径
  const asset = path => new URL(path, base).href;

  const ICON_BACK = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4m7-7-7 7 7 7"></path></svg>';
  const ICON_FILTER = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 5h20"></path><path d="M6 12h12"></path><path d="M9 19h6"></path></svg>';

  // ---------- Pagefind ----------

  let engine;                  // Promise<{ pagefind, pages, synonyms, sections }>
  function load() {
    engine ??= (async () => {
      const pagefind = await import(asset("pagefind/pagefind.js"));
      await pagefind.options({ excerptLength: 40 });
      const [{ pages = {}, synonyms = [], sections = {} }] = await Promise.all([
        fetch(asset("pagefind/titles.json")).then(r => r.ok ? r.json() : {}).catch(() => ({})),
        pagefind.init(),
      ]);
      return { pagefind, pages, synonyms, sections };
    })();
    engine.catch(() => { engine = undefined; });
    return engine;
  }

  // 忽略大小写、空格和连字符：Wi-Fi、WiFi、wi fi 算同一个词
  const norm = s => s.toLowerCase().replace(/[\s\-‐‑]+/g, "");
  const termsOf = q => q.toLowerCase().split(/\s+/).filter(Boolean);
  function tier(title, query, aliases = []) {
    const t = norm(title), n = norm(query), terms = termsOf(query);
    if (!n) return 4;
    if (aliases.length) return Math.min(tier(title, query), ...aliases.map(a => tier(a, query) + .5));
    if (t === n) return 0;
    if (t.startsWith(n)) return 1;
    if (t.includes(n)) return 2;
    if (terms.length > 1 && terms.every(w => t.includes(w))) return 3;
    return 4;
  }

  // 和搜索词相同的小标题：[{ id 页面, text, anchor }]，文字相同的排在别名相同的前面
  function matchSections(sections, query) {
    const n = norm(query), hits = [];
    if (!n) return hits;
    for (const [id, items] of Object.entries(sections)) {
      for (const [text, anchor, ...aliases] of items) {
        const exact = norm(text) === n;
        if (exact || aliases.some(a => norm(a) === n)) hits.push({ id, text, anchor, exact });
      }
    }
    return hits.sort((a, b) => b.exact - a.exact);
  }

  // 同义词（scripts/search-synonyms.txt）：把搜索词里的写法逐个换成同组的其它写法，合并各次的结果，
  // 再只留下构建时核对过、确实含有其中一种写法的页面。
  async function searchAll({ pagefind, pages, synonyms }, query, filters, sectionHits) {
    let queries = [query];
    const contains = [];       // 每个命中的同义词组：含有它的页面
    for (const [terms, ids] of synonyms) {
      const known = new Set(terms.map(norm));
      const swap = q => known.has(norm(q)) ? terms
        : terms.map(term => q.split(/\s+/).map(word => known.has(norm(word)) ? term : word).join(" "));
      if (![query, ...query.split(/\s+/)].some(word => known.has(norm(word)))) continue;
      queries = [...new Set(queries.flatMap(swap))];
      contains.push(new Set(ids));
    }
    const found = new Map();   // id → 得分最高的那条结果
    for (const { results } of await Promise.all(queries.map(q => pagefind.search(q, { filters })))) {
      for (const result of results) {
        if (contains.every(ids => ids.has(result.id)) && !(found.get(result.id)?.score >= result.score)) found.set(result.id, result);
      }
    }
    // 别名（页面的或小标题的）命中、正文里却没有这个词的页面：用标题把它找出来
    const wanted = new Set(sectionHits.map(hit => hit.id));
    const missing = norm(query).length < 2 ? [] : Object.entries(pages)
      .filter(([id, [, aliases]]) => !found.has(id) && (wanted.has(id) || aliases.some(a => tier(a, query) < 4))).slice(0, 10);
    await Promise.all(missing.map(async ([id, [title]]) => {
      const result = (await pagefind.search(title, { filters })).results.find(r => r.id === id);
      if (result) found.set(id, result);
    }));
    return { results: [...found.values()].sort((a, b) => b.score - a.score), marks: contains.length ? queries : [] };
  }

  // 各标签在这批结果里出现几次
  function countTags(results, pages) {
    const counts = {};
    for (const { id } of results) for (const tag of pages[id]?.[2] || []) counts[tag] = (counts[tag] || 0) + 1;
    return counts;
  }

  // ---------- 彩蛋 ----------
  // 搜索词去掉首尾空格后和键完全相等时，不查索引，结果区只显示这句话。
  // 值是节点列表：字符串，或 [文字, 站内路径] 表示链接。再加一条就多写一行。
  const EGGS = new Map([
    ["92a054", ["根据 ", ["相关法律法规", "censorship/index.html#相关法律"], " 该内容不予显示"]],
  ]);
  const eggNodes = parts => parts.map(part => typeof part === "string" ? part :
    Object.assign(document.createElement("a"), { textContent: part[0], href: asset(part[1]) }));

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
    const terms = [...new Set([query, ...state.marks].flatMap(termsOf))].sort((a, b) => b.length - a.length);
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
  const state = { query: "", marks: [], direct: new Set(), tags: new Set(), results: [], shown: 0, seq: 0, active: -1 };

  function build() {
    const host = document.createElement("div");
    host.style.cssText = "position: fixed; height: 100%; top: 0; z-index: 4";
    const root = host.attachShadow({ mode: "open" });
    root.innerHTML = `
      <link rel="stylesheet" href="${esc(asset("css/search-dialog.css"))}">
      <link rel="stylesheet" href="${esc(asset("css/ripple.css"))}">
      <dialog data-gg-search-dialog class="r" aria-label="站内搜索" aria-modal="true">
        <div class="s"></div>
        <div class="n">
          <div class="w">
            <div class="k">
              <button type="button" class="e" data-close aria-label="关闭搜索">${ICON_BACK}</button>
              <div class="c"><input type="text" name="search" role="combobox" aria-label="搜索" aria-autocomplete="list"
                aria-controls="gg-results" aria-expanded="false" autocapitalize="off" autocomplete="off" autocorrect="off"
                spellcheck="false" placeholder="搜索" dir="auto"></div>
              <button type="button" class="e" data-filters aria-label="筛选" aria-controls="gg-filters" aria-expanded="false">${ICON_FILTER}</button>
            </div>
            <div class="a" tabindex="-1">
              <div class="u" role="status" aria-live="polite" aria-atomic="true"></div>
              <div class="examples" hidden>
                <span>试试搜索</span>
                <button type="button">炉石传说</button>
                <button type="button">英雄联盟</button>
                <button type="button">游戏版号</button>
              </div>
              <ol class="f" id="gg-results" role="listbox" aria-label="搜索结果"></ol>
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
      examples: $(".examples"), status: $(".u"), list: $(".f"), scroller: $(".a"), sentinel: $(".z"),
      filters: $(".o"), tagList: $(".F"), filterButton: $("[data-filters]"),
      isStyled: () => styled, whenStyled,
    };

    ui.backdrop.addEventListener("click", close);
    $("[data-close]").addEventListener("click", close);
    ui.dialog.addEventListener("cancel", e => { e.preventDefault(); close(); });
    const wide = matchMedia("(min-width: 681px)");
    setFiltersOpen(wide.matches);
    wide.addEventListener("change", e => setFiltersOpen(e.matches));
    ui.filterButton.addEventListener("click", () => setFiltersOpen(ui.filters.classList.contains("g")));

    // 结果链接在 Shadow DOM 里，Zensical 的 navigation.instant 认不出来，会整页重载。
    // 普通点击时关掉对话框，换成在页面里点一个同地址的链接，让它走局部更新。
    ui.scroller.addEventListener("click", e => {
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
    ui.examples.addEventListener("click", e => {
      const button = e.target.closest("button");
      if (!button) return;
      clearTimeout(timer);
      ui.input.value = button.textContent;
      ui.input.focus();
      search(ui.input.value);
    });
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
    ui.filters.inert = !open;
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
    ui.dialog.toggleAttribute("data-gg-reduce", document.documentElement.hasAttribute("data-gg-reduce"));
    ui.backdrop.classList.remove("x");
    ui.panel.classList.remove("g");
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
    const delay = document.documentElement.hasAttribute("data-gg-reduce") || matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 250;
    closeTimer = setTimeout(() => { closeTimer = null; ui.dialog.close(); }, delay);
  }

  // ---------- 搜索 ----------

  function unavailable(seq) {
    if (seq !== state.seq) return;
    state.results = [];
    ui.list.replaceChildren();
    const link = document.createElement("a");
    link.href = document.querySelector("a[data-gg-search-open]").href;
    link.textContent = "浏览条目索引";
    ui.status.replaceChildren("全文搜索暂时不可用。", link);
  }

  function search(query) {
    const seq = ++state.seq;
    runSearch(query, seq).catch(() => unavailable(seq));
  }

  async function runSearch(query, seq) {
    state.results = [];
    state.query = query.trim();
    ui.input.setAttribute("aria-expanded", "false");
    ui.examples.hidden = Boolean(state.query || state.tags.size);
    const egg = EGGS.get(state.query);
    ui.scroller.classList.toggle("egg", Boolean(egg));
    if (egg) {
      state.active = -1;
      ui.input.removeAttribute("aria-activedescendant");
      ui.list.replaceChildren();
      ui.scroller.scrollTop = 0;
      ui.status.replaceChildren(...eggNodes(egg));
      renderTags();
      return;
    }
    const index = await load(), { pagefind, pages } = index;
    if (seq !== state.seq) return;
    const filters = state.tags.size ? { tag: [...state.tags] } : {};
    const sectionHits = matchSections(index.sections, state.query);
    let response;
    if (state.query) response = await searchAll(index, state.query, filters, sectionHits);
    else if (state.tags.size) response = await pagefind.search(null, { filters });
    const totals = response ? null : await pagefind.filters();
    if (seq !== state.seq) return;      // 输入已经变了

    const results = response?.results || [];
    state.marks = response?.marks || [];
    const ranked = results
      .map((result, index) => {
        const [title = "", aliases] = pages[result.id] || [];
        return { result, index, tier: tier(title, state.query, aliases) };
      })
      .sort((a, b) => a.tier - b.tier || a.index - b.index);
    // 直达的小标题排在标题或别名相同的页面（0、0.5 档）后面、其它页面前面
    const direct = sectionHits.flatMap(section => {
      const result = results.find(r => r.id === section.id);
      return result ? [{ section, data: () => result.data() }] : [];
    });
    const same = ranked.filter(entry => entry.tier <= .5).length;
    state.results = ranked.map(entry => entry.result);
    state.results.splice(same, 0, ...direct);
    state.direct = new Set(direct.map(({ section }) => `${section.id}#${section.anchor}`));
    state.shown = 0;
    state.active = -1;
    ui.input.removeAttribute("aria-activedescendant");
    ui.list.replaceChildren();
    ui.scroller.scrollTop = 0;
    ui.status.textContent = response
      ? (results.length ? `找到 ${results.length} 个页面` : "没有找到符合条件的页面")
      : "";
    renderTags(response ? countTags(results, pages) : totals?.tag);
    await renderMore();
  }

  let rendering;  // 旧查询仍在加载时，新查询也要能开始渲染
  async function renderMore() {
    if (rendering === state.seq || state.shown >= state.results.length) return;
    rendering = state.seq;
    const seq = state.seq;
    const batch = state.results.slice(state.shown, state.shown + PAGE_SIZE);
    let pages;
    try {
      pages = await Promise.all(batch.map(r => r.data()));
    } catch {
      unavailable(seq);
      return;
    }
    if (seq !== state.seq) return;
    rendering = undefined;
    state.shown += batch.length;
    const html = pages.map((page, i) => batch[i].section ? renderSection(page, batch[i].section) : renderPage(page, batch[i].id)).join("");
    ui.list.insertAdjacentHTML("beforeend", html);
    ui.input.setAttribute("aria-expanded", "true");
    if (state.active === -1 && ui.list.querySelector("a")) setActive(0);
    // 结果太少、没撑满滚动区时，哨兵一直可见，IntersectionObserver 不会再触发
    if (ui.scroller.scrollHeight <= ui.scroller.clientHeight + 200) renderMore();
  }

  const pathOf = page => clean(page.meta.path || "").split(" › ").filter(Boolean);
  const anchorOf = url => decodeURIComponent(url.split("#")[1] || "");

  // 直达的小标题。这一节里没有命中词时（只命中别名），摘要取这一节的开头
  function renderSection(page, { text, anchor }) {
    const hit = page.sub_results.find(s => anchorOf(s.url) === anchor && s.locations?.length);
    const start = page.anchors?.find(a => a.id === anchor)?.location;
    const words = page.raw_content?.split("\u200b") || [];
    const excerpt = hit ? hit.excerpt : start === undefined ? "" : esc(words.slice(start, start + 40).join(""));
    const url = `${page.url.split("#")[0]}#${encodeURIComponent(anchor)}`;
    return item(url, markTitle(text, state.query), [...pathOf(page), clean(page.meta.title), text], excerpt);
  }

  function renderPage(page, id) {
    const title = clean(page.meta.title || page.url);
    const path = pathOf(page);
    const q = state.query;
    // 页面本身：摘要取正文第一个小节（标题之前那段）的命中，没有就用整页摘要
    const top = page.sub_results.find(s => !s.url.includes("#"));
    let excerpt = top ? top.excerpt : page.excerpt;
    if (norm(plain(excerpt)) === norm(title)) excerpt = "";   // 只命中了标题，和原生一样不显示摘要
    const items = [item(page.url, markTitle(title, q), [...path, title], excerpt)];
    // 页面里的小节：标题含搜索词的优先，其次按命中次数
    const sections = page.sub_results
      .filter(s => s.url.includes("#") && s.locations?.length && !state.direct.has(`${id}#${anchorOf(s.url)}`))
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
      aria-labelledby="${id}-title" aria-describedby="${id}-path" href="${esc(new URL(url, location.origin).href)}"><div class="C">
      <h2 id="${id}-title" class="v">${titleHtml}</h2>
      <menu class="l" id="${id}-path">${path.map(p => `<li>${esc(p)}</li>`).join("")}</menu>
      <div class="p">${state.query ? markExcerpt(excerpt) : ""}</div></div></a></li>`;
  }

  function renderTags(counts = {}) {
    // 选中的标签一直显示；其余只列出在当前结果里出现过的，按数量排序
    const tags = Object.entries(counts)
      .filter(([tag, n]) => n > 0 || state.tags.has(tag))
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    for (const tag of state.tags) if (!(tag in counts)) tags.unshift([tag, 0]);
    // 筛选后保留已有按钮，让触屏轻点的波纹能继续淡出。
    const existing = new Map([...ui.tagList.children].map(li => [li.firstElementChild.dataset.tag, li]));
    const focused = ui.tagList.querySelector("button:focus");
    ui.tagList.replaceChildren(...tags.map(([tag, n], i) => {
      let li = existing.get(tag);
      if (!li) {
        li = document.createElement("li");
        li.role = "presentation";
        li.innerHTML = '<button type="button" class="t"><span class="q"></span><span class="A"></span></button>';
        li.firstElementChild.dataset.tag = tag;
        li.querySelector(".q").textContent = tag;
      }
      const button = li.firstElementChild;
      button.classList.toggle("h", state.tags.has(tag));
      button.setAttribute("aria-pressed", String(state.tags.has(tag)));
      button.tabIndex = i ? -1 : 0;
      button.querySelector(".A").textContent = n;
      return li;
    }));
    if (focused?.isConnected) focused.focus({ preventScroll: true });
    ui.filterButton.querySelector(".y")?.remove();
    ui.filterButton.setAttribute("aria-label", state.tags.size ? `筛选，已选 ${state.tags.size} 个标签` : "筛选");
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
    if (!opener || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    e.stopPropagation();  // 在即时导航接管索引链接之前打开搜索
    open();
  }, true);
  for (const button of document.querySelectorAll("[data-gg-search-open]")) {
    button.addEventListener("pointerenter", prepare, { once: true });
    button.addEventListener("focus", prepare, { once: true });
  }
  document.addEventListener("keydown", e => {
    if (e.defaultPrevented || e.isComposing || e.repeat || document.querySelector("#gg-settings[open]")) return;
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      isOpen() ? close() : open();
      return;
    }
    // 单键只用于打开。Shadow DOM 外的 target 是宿主，真正的输入框在事件路径里。
    if (ui?.dialog.open || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey ||
        !["/", "s", "f"].includes(e.key)) return;
    if (e.composedPath().some(node => node instanceof Element &&
        (node.isContentEditable || node.matches('input, textarea, select, [role="textbox"], [role="searchbox"], [role="combobox"]')))) return;
    e.preventDefault();
    open();
  });
  // 点结果跳到同一页的其它小节、或经 navigation.instant 换页时，页面不会重新加载，要自己关掉对话框
  addEventListener("hashchange", close);
  window.location$?.subscribe(() => close());
})();
