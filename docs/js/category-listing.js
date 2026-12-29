// 板块首页的条目清单（HTML 由 extensions/category_listing.py 生成）：排序、标签筛选、显示更多。
// 全部条目都在 HTML 里，第 20 篇之后先由 CSS 藏起来（data-gg-initial），打开页面时这里什么都不改，不会跳动。
//
// - 「最近更新」「创建时间」：点一下按它从新到旧排；再点一次倒过来。
// - 「标签」：展开筛选标签，算法和标签页共用 js/tag-facets.js。
// - 排序和筛选都对全部条目生效，然后从头显示 20 篇。
// - 点进条目再后退时，恢复离开时的排序、筛选和显示篇数（存在 sessionStorage，只在后退、前进时用）。
// - 以前的分页网址 #blog-pN（每页 50 篇）仍然有效：显示到那一页，并滚到那一页的第一篇。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const SHOWN = 20;   // 和 extensions/category_listing.py 的 LISTING_SHOWN、css/category-listing.css 一致
  const STEP = 40;    // 每次多显示几篇
  const OLD_PAGE = 50;
  const DEFAULT = { order: "date", ascending: false, tags: [], shown: SHOWN, open: false };
  const LABELS = { date: "最近更新", created: "创建时间" };

  const find = () => document.querySelector(".gg-listing");
  const cardsOf = listing => [...listing.querySelectorAll(".blog-post")];

  const maps = new WeakMap();   // 标签 → Set(条目卡片)
  function mapOf(listing) {
    if (!maps.has(listing)) {
      const map = new Map([...listing.querySelectorAll(".gg-filter-chip")].map(chip => [chip.dataset.tag, new Set()]));
      for (const card of cardsOf(listing)) {
        for (const link of card.querySelectorAll(".post-tags a")) map.get(link.getAttribute("href").split("#")[1])?.add(card);
      }
      maps.set(listing, map);
    }
    return maps.get(listing);
  }

  const states = new WeakMap();
  const stateOf = listing => states.get(listing) || DEFAULT;
  const storageKey = () => `gg-listing:${location.pathname}`;

  function save(listing, state) {
    states.set(listing, state);
    try { sessionStorage.setItem(storageKey(), JSON.stringify(state)); } catch { /* 禁用了存储：不恢复就是了 */ }
  }

  function setOpen(listing, open) {
    const button = listing.querySelector("[data-gg-listing-filter]");
    if (!button) return;
    button.setAttribute("aria-expanded", String(open));
    listing.querySelector(".gg-listing__filter").classList.toggle("gg-expand--open", open);
  }

  function apply(listing, change) {
    const before = stateOf(listing), state = { ...before, ...change };
    const list = listing.querySelector(".gg-listing__list");
    let cards = cardsOf(listing);

    if (state.order !== before.order || state.ascending !== before.ascending) {
      const value = card => card.dataset[state.order];
      cards.sort((a, b) => (value(a) < value(b) ? 1 : value(a) > value(b) ? -1 : 0) * (state.ascending ? -1 : 1));
      list.append(...cards);
      for (const card of cards) {     // 行首的日期跟着排序方式变
        const time = card.querySelector("time");
        time.dateTime = value(card);
        time.textContent = value(card).split(" ")[0];
      }
      for (const button of listing.querySelectorAll("[data-gg-order]")) {
        const active = button.dataset.ggOrder === state.order;
        button.setAttribute("aria-pressed", String(active));
        button.toggleAttribute("data-ascending", active && state.ascending);
      }
    }

    let result = null;
    if (mapOf(listing).size) {
      window.ggFacets.select(listing, state.tags);
      result = window.ggFacets.update(listing, mapOf(listing)).result;
      const chosen = listing.querySelector(".gg-listing__chosen");
      chosen.hidden = !state.tags.length;
      chosen.textContent = state.tags.length || "";
      listing.querySelector("[data-gg-tag-clear]").hidden = !state.tags.length;
      setOpen(listing, state.open);
    }

    listing.removeAttribute("data-gg-initial");
    const matched = result ? cards.filter(card => result.has(card)) : cards;
    const visible = new Set(matched.slice(0, state.shown));
    for (const card of cards) card.hidden = !visible.has(card);
    listing.querySelector(".gg-listing__count").textContent = result ? `${matched.length} / ${cards.length} 篇` : `${cards.length} 篇`;
    const more = listing.querySelector("[data-gg-listing-more]");
    if (more) {
      more.hidden = visible.size === matched.length;
      more.textContent = `显示更多（还有 ${matched.length - visible.size} 篇）`;
    }

    save(listing, state);
    return { matched, visible };
  }

  document.addEventListener("click", e => {
    const listing = e.target.closest(".gg-listing");
    if (!listing) return;
    const state = stateOf(listing);
    const order = e.target.closest("[data-gg-order]")?.dataset.ggOrder;
    const chip = e.target.closest(".gg-filter-chip");
    if (order) {
      const ascending = order === state.order && !state.ascending;
      apply(listing, { order, ascending, shown: SHOWN });
      window.ggAnnounce?.(`按${LABELS[order]}排序，${ascending ? "从旧到新" : "从新到旧"}`);
    } else if (e.target.closest("[data-gg-listing-filter]")) {
      apply(listing, { open: !state.open });
    } else if (chip || e.target.closest("[data-gg-tag-clear]")) {
      if (chip) window.ggFacets.toggle(listing, chip);
      const tags = chip ? [...listing.querySelectorAll('.gg-filter-chip[aria-pressed="true"]')].map(el => el.dataset.tag) : [];
      const { matched } = apply(listing, { tags, shown: SHOWN });
      if (!chip) listing.querySelector("[data-gg-listing-filter]").focus({ preventScroll: true });   // 「清除筛选」自己藏起来了
      window.ggAnnounce?.(tags.length ? `筛选出 ${matched.length} 篇条目` : `显示全部 ${matched.length} 篇条目`);
    } else if (e.target.closest("[data-gg-listing-more]")) {
      const { matched, visible } = apply(listing, { shown: state.shown + STEP });
      window.ggAnnounce?.(`已显示 ${visible.size} 篇，共 ${matched.length} 篇`);
      // 用键盘时，焦点跟到新出现的第一篇
      if (!e.detail) matched[state.shown]?.querySelector("h3 a").focus();
    }
  });

  // ---------- 后退、前进和旧的分页网址 ----------

  let traversed = performance.getEntriesByType("navigation")[0]?.type === "back_forward";
  window.addEventListener("popstate", () => { traversed = true; });
  document.addEventListener("click", e => {
    if (!e.target.closest("a[href]")) return;
    traversed = false;
    // 记下位置：后退时清单要先恢复成原来的长度，主题和浏览器自己恢复的位置会偏
    const listing = find();
    if (listing && states.has(listing)) save(listing, { ...stateOf(listing), y: scrollY });
  }, true);

  let banners;
  function initBanners() {
    banners?.abort();
    const images = document.querySelectorAll(".gg-entry__banner img");
    if (!images.length) return;
    banners = new AbortController();
    const { signal } = banners;
    for (const img of images) {
      const banner = img.parentElement;
      const art = img.classList.contains("gg-entry__art");
      const failed = () => (art ? banner : img).remove();
      const loaded = () => {
        if (!art || banner.dataset.scene !== "birch") return;
        import("./search-birch.js").then(({ mount }) => mount(banner, signal, img))
          .catch(() => { /* 保留静态背景 */ });
      };
      if (img.complete) {
        if (img.naturalWidth) loaded();
        else failed();
      } else {
        img.addEventListener("load", loaded, { once: true, signal });
        img.addEventListener("error", failed, { once: true, signal });
      }
    }
  }

  function restore() {
    initBanners();
    const listing = find(), back = traversed;
    traversed = false;
    if (!listing) return;
    const page = Number(location.hash.match(/^#blog-p(\d+)$/)?.[1]);
    if (page > 1) {
      const { matched } = apply(listing, { shown: page * OLD_PAGE });
      matched[(page - 1) * OLD_PAGE]?.scrollIntoView();
      return;
    }
    if (!back) return;
    try {
      const saved = JSON.parse(sessionStorage.getItem(storageKey()));
      if (!saved) return;
      // 标签区直接展开、不播动画：边展开边滚，位置会偏
      const panel = listing.querySelector(".gg-listing__filter");
      if (panel) panel.style.transition = "none";
      apply(listing, saved);
      setTimeout(() => {
        if (saved.y !== undefined) scrollTo({ top: saved.y, behavior: "instant" });
        if (panel) panel.style.transition = "";
      });
    } catch { /* 没有存过或读不出来 */ }
  }

  // 开了 navigation.instant 后，点站内链接只替换正文，要在每次换页后重新运行
  if (window.document$) window.document$.subscribe(restore);
  else restore();
})();
