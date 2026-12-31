// 站内搜索：用 Pagefind 的索引（site/pagefind/，构建时生成），界面仿照 Zensical 原生搜索框。
//
// 外观：DOM 结构和类名照搬原生，样式是原生那份的副本（docs/css/search-dialog.css），放进 Shadow DOM。
// 原生的类名是压缩过的短名，对应关系：
//   r 对话框  s 背景遮罩（x 隐藏中）  n 面板（g 隐藏中）  w 左栏  k 顶栏  e 图标按钮  c 输入框
//   a 结果滚动区  u 结果数  f 结果列表  i 结果项（B 当前项）  C 结果内容  v 标题  l 路径  p 摘要
//   z 滚动到底的哨兵  o 筛选栏（g 收起）  j 筛选内容  R/X 标题  I 仅读屏可见  F 标签列表
//   t 标签按钮（h 已选）  q 标签名  A 数量  y 筛选按钮上的角标
//
// 排序：Pagefind 按词频排序，标题命中的加分偏弱。构建时 scripts/sitebuild/pagefind_titles.py 生成
// pagefind/titles.json（结果 id → [页面标题, 别名, 标签]，同义词组，以及可以直达的小标题），这里按标题分档重排：
// 标题等于搜索词 > 以搜索词开头 > 包含搜索词 > 包含全部词 > 其余；同档内保持 Pagefind 的顺序。
// 别名（front matter 的 search_aliases）按同样的办法分档，排在同档的标题后面。
// 搜索词等于板块首页的小标题，或等于小标题的别名（data-search-aliases）时，这一节排在最前，
// 只让位给标题或别名相同的页面。
//
// 板块内搜索：入口带 data-gg-search-section="文件夹" 和 data-gg-search-name="板块名" 时，输入框前面出现
// 「板块名 ×」，只搜这个板块（Pagefind 的筛选项 section，由 scripts/sitebuild/mark_pagefind_body.py 写入）；点掉就改搜全站。
//
// 搜索写法（parse()、find()）："词" 精确匹配，中文引号也行；#标签 按标签筛选；-词、-"词"、-#标签 排除。
// Pagefind 只认整句加引号，其余都在这里拆开、分别搜索再取交集或去掉。
//
// 加载反馈：150 毫秒内有结果就直接显示；更慢时输入框下面出现进度条，知道数量后先显示数量和骨架行；
// 往下滚加载下一批时进度条在列表底部；网络出错时保留搜索词，给出重试按钮。
(() => {
  "use strict";

  // 存档直接使用搜索入口的普通链接，不预加载 Pagefind 和弹窗样式。
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const PAGE_SIZE = 10;        // 每次渲染的页面数
  const SUB_RESULTS = 2;       // 每个页面下面最多列出几个小节
  const SLOW_MS = 150;         // 超过这么久还没有结果，才显示加载反馈（太早显示会一闪而过）
  const SKELETONS = 3;         // 骨架行最多几行
  const base = __md_scope;  // 主题已处理各级目录和 404 页的根路径
  const asset = path => new URL(path, base).href;

  const ICON_BACK = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4m7-7-7 7 7 7"></path></svg>';
  const ICON_FILTER = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 5h20"></path><path d="M6 12h12"></path><path d="M9 19h6"></path></svg>';

  // ---------- Pagefind ----------

  let engine;                  // Promise<{ pagefind, pages, synonyms, sections }>
  let failures = 0;
  function load() {
    engine ??= (async () => {
      // 浏览器会记住加载失败的模块，同一个地址再试还是失败；失败过就换个参数，重新加载一份
      const pagefind = await import(asset("pagefind/pagefind.js" + (failures ? `?retry=${failures}` : "")));
      await pagefind.options({ excerptLength: 40 });
      const [{ pages = {}, synonyms = [], sections = {} }] = await Promise.all([
        fetch(asset("pagefind/titles.json")).then(r => r.ok ? r.json() : {}),
        pagefind.init(),
      ]);
      return { pagefind, pages, synonyms, sections };
    })();
    const attempt = engine;
    attempt.catch(() => { if (engine === attempt) { engine = undefined; failures++; } });
    return attempt;
  }
  // 索引分片下载失败时，Pagefind 不报错，只当作没有结果。所以没有结果时先确认网络是通的（不通就抛出错误）
  const checkNetwork = () => fetch(asset("pagefind/pagefind-entry.json"), { cache: "no-store" })
    .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); });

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

  // 同义词（scripts/sitebuild/search-synonyms.txt）：把搜索词里的写法逐个换成同组的其它写法，合并各次的结果，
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

  // 拆开搜索词。text 是去掉引号、标签和排除词之后的文字，用来给标题分档、标出命中词。
  // 不认识的 #词 当普通的词搜（正在输入、还没打完的标签也是这样）
  function parse(query, { pages }) {
    const known = new Map(Object.values(pages).flatMap(([, , tags = []]) => tags).map(tag => [tag.toLowerCase(), tag]));
    const parsed = { words: [], phrases: [], tags: [], without: [], withoutTags: [] };
    const text = [];
    const normal = query.replace(/[“”„‟＂]/g, '"').replace(/＃/g, "#").replace(/(^|\s)[－−]/g, "$1-");
    for (const [token, sign, quoted] of normal.matchAll(/(-?)"([^"]+)"|[^\s"]+/g)) {
      const phrase = quoted?.trim();
      if (quoted !== undefined) {
        if (!phrase) continue;
        if (sign) parsed.without.push(phrase);
        else { parsed.phrases.push(phrase); text.push(phrase); }
        continue;
      }
      if (/^[-#]+$/.test(token)) continue;      // 刚打了符号，词还没打
      const minus = /^-[^-]/.test(token), word = minus ? token.slice(1) : token;
      const tag = word.startsWith("#") && known.get(word.slice(1).toLowerCase());
      if (tag) (minus ? parsed.withoutTags : parsed.tags).push(tag);
      else if (minus) parsed.without.push(word);
      else { parsed.words.push(word); text.push(word); }
    }
    return { ...parsed, text: text.join(" "), empty: !Object.values(parsed).some(list => list.length) };
  }

  // 按拆开的搜索词搜索。只有标签或排除词时，从全部页面里筛
  async function find(index, { words, phrases, without, withoutTags }, filters, sectionHits) {
    const { pagefind, pages } = index;
    const exact = phrase => pagefind.search(`"${phrase}"`, { filters });
    const [main, required, excluded] = await Promise.all([
      words.length ? searchAll(index, words.join(" "), filters, sectionHits) : phrases.length ? null : pagefind.search(null, { filters }),
      Promise.all(phrases.map(exact)),
      Promise.all(without.map(exact)),
    ]);
    const idsOf = ({ results }) => new Set(results.map(r => r.id));
    const need = required.map(idsOf), drop = excluded.map(idsOf);
    const results = (main || required[0]).results.filter(({ id }) => need.every(ids => ids.has(id)) &&
      !drop.some(ids => ids.has(id)) && !withoutTags.some(tag => pages[id]?.[2]?.includes(tag)));
    return { results, marks: main?.marks || [] };
  }

  // 各标签在这批结果里出现几次
  function countTags(results, pages) {
    const counts = {};
    for (const { id } of results) for (const tag of pages[id]?.[2] || []) counts[tag] = (counts[tag] || 0) + 1;
    return counts;
  }

  // ---------- 彩蛋 ----------
  // 搜索词去掉首尾空格后，SHA-256 的前 6 位和键相同时，不查索引，结果区只显示这句话。
  // 值是节点列表：字符串，或 [文字, 站内路径] 表示链接。再加一条就多写一行。
  const EGGS = new Map([
    ["92a054", ["根据 ", ["相关法律法规", "censorship/index.html#相关法律"], " 该内容不予显示"]],
  ]);
  // crypto.subtle 只在 https 和本机地址下有；没有时当作没有彩蛋
  const shortHash = async text => crypto.subtle && Array.from(
    new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)), 0, 3), b => b.toString(16).padStart(2, "0")).join("");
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
  const state = { query: "", text: "", typed: new Set(), marks: [], direct: new Set(), tags: new Set(), section: null, results: [], shown: 0, seq: 0, active: -1 };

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
              <div class="c"><button type="button" class="scope" data-scope hidden></button><input type="text" name="search" role="combobox" aria-label="搜索" aria-autocomplete="list"
                aria-controls="gg-results" aria-expanded="false" autocapitalize="off" autocomplete="off" autocorrect="off"
                spellcheck="false" placeholder="搜索" dir="auto"></div>
              <button type="button" class="e" data-filters aria-label="筛选" aria-controls="gg-filters" aria-expanded="false">${ICON_FILTER}</button>
              <div class="bar" data-bar aria-hidden="true" hidden></div>
            </div>
            <div class="a" tabindex="-1">
              <button type="button" class="random" data-gg-random>
                <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><circle cx="8.5" cy="8.5" r="1.3" fill="currentColor"/><circle cx="12" cy="12" r="1.3" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.3" fill="currentColor"/></svg>
                <span>随便看一篇</span>
                <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>
              </button>
              <div class="u" role="status" aria-live="polite" aria-atomic="true"></div>
              <div class="examples" hidden>
                <h3 id="gg-try-title">试试搜索</h3>
                <div class="chips" role="group" aria-labelledby="gg-try-title">
                  <button type="button">炉石传说</button>
                  <button type="button">Minecraft</button>
                  <button type="button">游戏版号</button>
                </div>
                <h3 id="gg-tips-title">搜索技巧</h3>
                <div class="tips" role="group" aria-labelledby="gg-tips-title">
                  <button type="button"><b>"青少年模式"</b> <span>精确匹配</span></button>
                  <button type="button"><b>#steam</b> <span>标签</span></button>
                  <button type="button"><b>微博 -游戏</b> <span>排除</span></button>
                </div>
              </div>
              <ol class="f" id="gg-results" role="listbox" aria-label="搜索结果"></ol>
              <div class="next" data-next hidden></div>
              <div class="z"></div>
            </div>
            <div class="keys" aria-hidden="true"><span><kbd>↑</kbd><kbd>↓</kbd> 选择</span><span><kbd>Enter</kbd> 打开</span><span><kbd>Esc</kbd> 关闭</span></div>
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
      random: $("[data-gg-random]"), examples: $(".examples"), status: $(".u"), list: $(".f"), scroller: $(".a"), sentinel: $(".z"),
      filters: $(".o"), tagList: $(".F"), filterButton: $("[data-filters]"),
      scope: $("[data-scope]"), bar: $("[data-bar]"), next: $("[data-next]"),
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

    ui.random.addEventListener("click", close);
    ui.scope.addEventListener("click", () => {
      setSection(null);
      ui.input.focus();
      search(ui.input.value);
    });
    ui.scroller.addEventListener("click", e => {
      const action = e.target.closest("button[data-action]")?.dataset.action;
      if (!action) return;
      if (action === "everywhere") setSection(null);
      ui.input.focus();
      action === "more" ? renderMore() : search(ui.input.value);
    });

    ui.examples.addEventListener("click", e => {
      const button = e.target.closest("button");
      if (!button) return;
      ui.input.value = (button.querySelector("b") || button).textContent;
      ui.input.focus();
      search(ui.input.value);
    });
    ui.input.addEventListener("input", () => {
      clearTimeout(timer);
      state.enter = false;
      if (ui.input.value.trim()) ui.random.hidden = true;
      timer = setTimeout(() => search(ui.input.value), 120);
    });
    ui.input.addEventListener("keydown", onKey);

    ui.tagList.addEventListener("click", e => {
      const button = e.target.closest("button[data-tag]");
      if (!button) return;
      const tag = button.dataset.tag;
      if (state.typed.has(tag)) {        // 输入框里写的 #标签：从输入框里去掉
        state.tags.delete(tag);
        ui.input.value = ui.input.value.split(/\s+/).filter(w => !/^[#＃]/.test(w) || w.slice(1).toLowerCase() !== tag.toLowerCase()).join(" ");
      } else state.tags.has(tag) ? state.tags.delete(tag) : state.tags.add(tag);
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
      if (entries.some(e => e.isIntersecting) && state.stalled !== state.seq && !isBusy()) renderMore();
    }, { root: ui.scroller, rootMargin: "200px" }).observe(ui.sentinel);
  }

  // 只搜某个板块：{ folder, name }，null 是全站
  function setSection(section) {
    state.section = section;
    ui.random.dataset.ggRandom = section?.folder || "";
    ui.random.querySelector("span").textContent = section ? `在「${section.name}」里随便看一篇` : "随便看一篇";
    ui.scope.hidden = !section;
    ui.scope.textContent = section?.name || "";
    ui.scope.setAttribute("aria-label", section ? `只搜「${section.name}」板块，按下改搜全站` : "");
    ui.input.placeholder = section ? `搜索${section.name}板块` : "搜索";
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

  function open(section = null) {
    prepare();
    const moved = section?.folder !== state.section?.folder;
    setSection(section);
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
    if (moved || !state.results.length) search(ui.input.value);
    else startBanner();
  }

  let banner;
  function stopBanner() {
    banner?.abort();
    banner = null;
  }

  function showBanner(link, meta) {
    const scene = meta.banner;
    if (!/^[a-z0-9-]+$/.test(scene)) return;
    const animated = scene === "birch";
    const media = "https://media.gledos.science/ggame/banner/";
    const title = link.querySelector(".v");
    const logo = new Image();
    logo.alt = "";
    logo.className = "banner-logo";
    const width = Number(meta.banner_width);
    if (width > 0 && width <= 100) logo.style.width = width + "%";
    if (meta.banner_shadow === "false") logo.classList.add("no-shadow");
    if (meta.banner_position === "right") link.classList.add("logo-right");
    logo.addEventListener("load", () => logo.classList.add("ready"), { once: true });
    logo.addEventListener("error", () => {
      logo.remove();
      title.classList.remove("logo-title");
    }, { once: true });
    link.dataset.scene = scene;
    title.classList.add("logo-title");
    if (!/^(full|infobox)-/.test(scene)) {
      title.after(logo);
      logo.src = media + (animated ? "minecraft-logo.png" : scene + "-logo.webp");
    }
    if (animated) {
      startBanner();
      return;
    }
    const art = new Image();
    art.alt = "";
    art.className = "banner-art";
    art.addEventListener("error", () => {
      art.remove();
      logo.remove();
      title.classList.remove("logo-title");
      link.classList.remove("logo-right");
      delete link.dataset.scene;
    }, { once: true });
    link.prepend(art);
    // 信息框横幅由构建生成，其余在媒体库。-auto 的另有一张浅色版
    const light = scene.endsWith("-auto") && document.body.dataset.mdColorScheme !== "slate";
    art.src = (scene.startsWith("infobox-") ? asset("assets/search/") : media) + scene + (light ? "-light.webp" : ".webp");
  }

  function startBanner() {
    const link = ui.list.querySelector('a[data-scene="birch"]');
    if (!link || banner || !isOpen()) return;
    banner = new AbortController();
    const { signal } = banner;
    import(asset("js/search-birch.js")).then(({ mount }) => {
      if (!signal.aborted) return mount(link, signal);
    }).catch(() => {
      if (!signal.aborted) stopBanner();
    });
  }

  function close() {
    if (!isOpen()) return;
    stopBanner();
    ui.backdrop.classList.add("x");
    ui.panel.classList.add("g");
    const delay = document.documentElement.hasAttribute("data-gg-reduce") || matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 250;
    closeTimer = setTimeout(() => { closeTimer = null; ui.dialog.close(); }, delay);
  }

  // ---------- 搜索 ----------

  let timer;                   // 停止输入 120 毫秒后才搜
  let slowTimer = null;        // 正在等结果（已显示或将要显示加载反馈）
  const isBusy = () => slowTimer !== null;

  // 连续输入时不重新计时：网络慢时每个字都会重新搜，重新计时的话就一直看不到反馈
  function startBusy() {
    if (isBusy()) return;
    slowTimer = setTimeout(() => {
      ui.bar.hidden = false;
      ui.list.classList.add("busy");
      ui.status.textContent = state.ready ? "正在搜索…" : "正在加载搜索索引…";
      showCount();
    }, SLOW_MS);
  }
  function stopBusy() {
    clearTimeout(slowTimer);
    slowTimer = null;
    ui.bar.hidden = true;
    ui.list.classList.remove("busy");
  }

  // 已经知道数量、内容还没到：显示数量和骨架行。没到 150 毫秒就先不动，内容很快会到
  function showCount() {
    if (!state.pending || ui.bar.hidden) return;
    ui.examples.hidden = true;
    ui.status.textContent = state.summary;
    ui.list.classList.remove("busy");
    ui.list.innerHTML = '<li class="skeleton" role="presentation" aria-hidden="true"><i></i><i></i><i></i></li>'
      .repeat(Math.min(SKELETONS, state.results.length));
    ui.scroller.scrollTop = 0;
  }

  const actionButton = (action, text) => {
    const button = Object.assign(document.createElement("button"), { type: "button", textContent: text });
    button.dataset.action = action;
    return button;
  };

  function unavailable(seq) {
    if (seq !== state.seq) return;
    stopBusy();
    state.enter = false;
    state.pending = false;
    state.results = [];
    ui.examples.hidden = true;
    ui.list.replaceChildren();
    const link = document.createElement("a");
    link.href = document.querySelector("a[data-gg-search-open]").href;
    link.textContent = "浏览条目索引";
    ui.status.replaceChildren("搜索没有加载出来，可能是网络不通。", actionButton("retry", "重试"), link);
  }

  function search(query) {
    clearTimeout(timer);
    const seq = ++state.seq;
    runSearch(query, seq).catch(() => unavailable(seq));
  }

  async function runSearch(query, seq) {
    stopBanner();
    state.results = [];
    state.pending = false;
    state.query = query.trim();
    state.text = "";
    state.typed = new Set();
    ui.next.hidden = true;
    ui.input.setAttribute("aria-expanded", "false");
    ui.random.hidden = Boolean(state.query || state.tags.size);
    ui.examples.hidden = ui.random.hidden || Boolean(state.section);
    const egg = state.query && EGGS.get(await shortHash(state.query));
    if (seq !== state.seq) return;      // 输入已经变了
    ui.scroller.classList.toggle("egg", Boolean(egg));
    if (egg) {
      stopBusy();
      state.enter = false;
      state.active = -1;
      ui.input.removeAttribute("aria-activedescendant");
      ui.list.replaceChildren();
      ui.scroller.scrollTop = 0;
      ui.status.replaceChildren(...eggNodes(egg));
      renderTags();
      return;
    }
    startBusy();
    const index = await load(), { pagefind, pages } = index;
    state.ready = true;
    if (seq !== state.seq) return;
    const parsed = parse(state.query, index);
    state.text = parsed.text;
    state.typed = new Set(parsed.tags);
    if (parsed.empty) ui.examples.hidden = Boolean(state.tags.size || state.section);
    const filters = {};
    if (chosenTags().size) filters.tag = [...chosenTags()];
    if (state.section) filters.section = state.section.folder;
    const sectionHits = matchSections(index.sections, state.text);
    let response;
    let totals;                         // 没有搜索词时，筛选栏里各标签的数量
    if (!parsed.empty) {
      response = await find(index, parsed, filters, sectionHits);
      if (!response.results.length && seq === state.seq) {
        await checkNetwork();
        response = await find(index, parsed, filters, sectionHits);   // 刚才没下载到的分片会重新下载
      }
    } else if (state.tags.size) response = await pagefind.search(null, { filters });
    else if (state.section) totals = countTags((await pagefind.search(null, { filters })).results, pages);
    else totals = (await pagefind.filters()).tag;
    if (seq !== state.seq) return;      // 输入已经变了

    const results = response?.results || [];
    state.marks = response?.marks || [];
    const ranked = results
      .map((result, index) => {
        const [title = "", aliases] = pages[result.id] || [];
        return { result, index, tier: tier(title, state.text, aliases) };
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
    renderTags(response ? countTags(results, pages) : totals);
    const where = state.section ? `在「${state.section.name}」里` : "";
    state.summary = `${where}找到 ${results.length} 个页面`;
    if (results.length) {
      state.pending = true;
      showCount();
      await renderMore();
      return;
    }
    stopBusy();
    state.enter = false;
    ui.list.replaceChildren();
    ui.scroller.scrollTop = 0;
    ui.status.replaceChildren(...!response ? (where ? [`输入关键词，只${where}搜索`] : [])
      : [`${where}没有找到符合条件的页面`, ...(where ? [actionButton("everywhere", "搜索全站")] : [])]);
  }

  let rendering;  // 旧查询仍在加载时，新查询也要能开始渲染
  async function renderMore() {
    if (rendering === state.seq || state.shown >= state.results.length) return;
    rendering = state.seq;
    const seq = state.seq, first = state.shown === 0;
    // 第一批的反馈在 startBusy()；后面几批的进度条在列表底部
    const nextTimer = first ? null : setTimeout(() => {
      if (seq !== state.seq) return;
      ui.next.replaceChildren(Object.assign(document.createElement("div"), { className: "bar" }));
      ui.next.hidden = false;
    }, SLOW_MS);
    const batch = state.results.slice(state.shown, state.shown + PAGE_SIZE);
    let pages;
    try {
      pages = await Promise.all(batch.map(r => r.data()));
    } catch {
      clearTimeout(nextTimer);
      if (rendering === seq) rendering = undefined;
      if (first) unavailable(seq);
      else if (seq === state.seq) {
        ui.next.replaceChildren("后面的结果没有加载出来。", actionButton("more", "重试"));
        ui.next.hidden = false;
        state.stalled = seq;            // 等点「重试」，不要一滚动就反复请求
      }
      return;
    }
    clearTimeout(nextTimer);
    if (seq !== state.seq) return;
    rendering = undefined;
    ui.next.hidden = true;
    if (first) {
      stopBusy();
      state.pending = false;
      ui.list.replaceChildren();
      ui.scroller.scrollTop = 0;
      ui.status.textContent = state.summary;
    }
    state.shown += batch.length;
    const html = pages.map((page, i) => batch[i].section ? renderSection(page, batch[i].section) : renderPage(page, batch[i].id)).join("");
    ui.list.insertAdjacentHTML("beforeend", html);
    if (first && !batch[0].section) {
      const meta = pages[0].meta;
      const names = [meta.title, ...(meta.banner_aliases || "").split("|")];
      if (meta.banner && state.text && names.some(name => name && norm(name) === norm(state.text))) {
        showBanner(ui.list.querySelector("a"), meta);
      }
    }
    ui.input.setAttribute("aria-expanded", "true");
    if (state.active === -1 && ui.list.querySelector("a")) setActive(0);
    if (state.enter) {                  // 结果出来之前就按了回车
      state.enter = false;
      links()[0]?.click();
      return;
    }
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
    return item(url, markTitle(text, state.text), [...pathOf(page), clean(page.meta.title), text], excerpt);
  }

  function renderPage(page, id) {
    const title = clean(page.meta.title || page.url);
    const path = pathOf(page);
    const q = state.text;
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
      <div class="p">${state.text ? markExcerpt(excerpt) : ""}</div></div></a></li>`;
  }

  // 选中的标签：在筛选栏里点的，加上在输入框里写的 #标签
  const chosenTags = () => new Set([...state.tags, ...state.typed]);

  function renderTags(counts = {}) {
    const chosen = chosenTags();
    // 选中的标签一直显示；其余只列出在当前结果里出现过的，按数量排序
    const tags = Object.entries(counts)
      .filter(([tag, n]) => n > 0 || chosen.has(tag))
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    for (const tag of chosen) if (!(tag in counts)) tags.unshift([tag, 0]);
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
      button.classList.toggle("h", chosen.has(tag));
      button.setAttribute("aria-pressed", String(chosen.has(tag)));
      button.tabIndex = i ? -1 : 0;
      button.querySelector(".A").textContent = n;
      return li;
    }));
    if (focused?.isConnected) focused.focus({ preventScroll: true });
    ui.filterButton.querySelector(".y")?.remove();
    ui.filterButton.setAttribute("aria-label", chosen.size ? `筛选，已选 ${chosen.size} 个标签` : "筛选");
    if (chosen.size) ui.filterButton.insertAdjacentHTML("beforeend", `<span class="y">${chosen.size}</span>`);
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
    else if (e.key === "Backspace" && state.section && !ui.input.value) {
      e.preventDefault();
      setSection(null);
      search("");
    }
    else if (e.key === "Enter" && ui.input.value.trim() && (isBusy() || ui.input.value.trim() !== state.query)) {
      // 列表还是上一个词的结果：等新结果出来再打开第一条
      e.preventDefault();
      if (ui.input.value.trim() !== state.query) search(ui.input.value);
      state.enter = true;
    }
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
    const { ggSearchSection: folder, ggSearchName: name } = opener.dataset;
    open(folder ? { folder, name } : null);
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
