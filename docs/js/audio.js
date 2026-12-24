// 音频播放器（.gg-audio）：播客和音乐。写法见 docs/mkdocs/写作规范.md「音频」，样式在 css/media.css，
// 按钮、章节、进度条的 HTML 由 scripts/audio_embeds.py 在构建时写好，这里只管操作。
//
// - 用真正的 <audio>，锁屏后照常播放；点播放之前不下载音频（preload="none"），那之前选的位置记在 at 里。
// - 节目介绍写在页面里，里面的 [时间] 构建时变成了链接，列表项开头的就是章节。
// - 转录稿（.vtt）和歌词（.lrc）在第一次打开那一栏时才下载。每句是一个 #t=时间 的链接，点了跳过去，也能右键复制。
// - 正文里写 [文字](#t=1:00:38) 也会定位到那一处；一页有几个播放器时，第二个起写 #t=1:00:38&n=2。
// - 打开带 #t= 的网址只定位，不自动播放。
// - 离开页面时停止播放、断开下载：即时换页会换掉正文，但拿掉的 <audio> 还会接着响，所以要在这里停。
(() => {
  "use strict";
  const root = document.documentElement;
  if (root.hasAttribute("data-gg-archive")) return;

  const LATE = 10000;  // 等这么久还没声音，就提示可能没连上
  const players = [];
  let session;         // 锁屏上显示的是哪一个播放器

  const still = () => root.hasAttribute("data-gg-reduce") || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const two = n => String(n).padStart(2, "0");
  const seconds = text => text.split(":").reduce((sum, part) => sum * 60 + Number(part), 0);
  function clock(t) {
    t = Math.floor(t);
    const m = Math.floor(t / 60);
    return t >= 3600 ? `${Math.floor(m / 60)}:${two(m % 60)}:${two(t % 60)}` : `${m}:${two(t % 60)}`;
  }
  // items 按 t 从小到大排好，找出 t 这一刻是第几项；还没到第一项时是 -1
  function indexAt(items, t) {
    let low = 0, high = items.length;
    while (low < high) {
      const mid = (low + high) >> 1;
      if (items[mid].t <= t + .05) low = mid + 1; else high = mid;
    }
    return low - 1;
  }

  // ── 转录稿和歌词 ──
  function parse(text, lrc) {
    const items = [];
    if (lrc) {
      for (const line of text.split(/\r?\n/)) {
        const words = line.replace(/\[[^\]]*\]/g, "").trim();
        if (words) for (const m of line.matchAll(/\[(\d+:\d+(?:\.\d+)?)\]/g)) items.push({ t: seconds(m[1]), text: words });
      }
      return items.sort((a, b) => a.t - b.t);
    }
    for (const block of text.split(/\r?\n\r?\n/)) {
      const m = block.match(/^((?:\d+:)?\d+:\d+\.\d+) +-->.*\r?\n([^]+)/m);
      if (m) items.push({ t: seconds(m[1]), text: m[2].replace(/<[^>]*>/g, "").replace(/\s+/g, " ").trim() });
    }
    return items;
  }

  // 按时间排的句子（章节、转录稿）：标出当前的一句。章节写在介绍里，box 传 null，只标出、不滚动。
  // 转录稿有自己的滚动区 box，跟着滚动；读者自己滚动时停下，点「回到当前句」或跳到别处再接着跟。
  // 只滚这一栏自己，不动页面。items 是 [{ t, line }]，line 是那一句的 <a>
  function timeline(box, items, changed) {
    let current = -1, follow = true, locked = false;
    const focusable = line => { box?.querySelector('[tabindex="0"]')?.setAttribute("tabindex", "-1"); if (line) line.tabIndex = 0; };
    if (box) for (const { line } of items) line.tabIndex = -1;  // 上千句只占一个 Tab 位，里面用方向键走
    if (box) focusable(items[0]?.line);

    function scroll(instant) {
      const line = items[Math.max(current, 0)]?.line;
      if (!line || !box?.clientHeight || box.scrollHeight <= box.clientHeight) return;
      const top = box.scrollTop + line.getBoundingClientRect().top - box.getBoundingClientRect().top - box.clientHeight * .35;
      const far = Math.abs(top - box.scrollTop) > box.clientHeight * 1.5;
      box.scrollTo({ top, behavior: instant || far || still() ? "instant" : "smooth" });
    }
    const release = () => {
      if (!follow || box.scrollHeight <= box.clientHeight) return;
      follow = false;
      changed?.();
    };
    box?.addEventListener("wheel", release, { passive: true });
    box?.addEventListener("touchmove", release, { passive: true });
    box?.addEventListener("pointerdown", e => { if (e.target === box) release(); });  // 拖滚动条
    box?.addEventListener("keydown", e => {
      const lines = items.filter(item => !item.line.parentElement.hidden).map(item => item.line);
      const at = lines.indexOf(document.activeElement);
      const to = { ArrowDown: at + 1, ArrowUp: at - 1, PageDown: at + 10, PageUp: at - 10, Home: 0, End: lines.length - 1 }[e.key];
      if (at < 0 || to === undefined) return;
      e.preventDefault();
      release();
      const line = lines[Math.min(Math.max(to, 0), lines.length - 1)];
      focusable(line);
      line.focus();
    });

    return {
      items,
      get away() { return !follow || locked; },
      // 稿内搜索时只显示找到的句子，不跟着滚
      lock(on) { locked = on; },
      resume(instant) { follow = true; changed?.(); if (!locked) scroll(instant); },
      show(t) {
        const next = indexAt(items, t);
        if (next === current) return;
        items[current]?.line.removeAttribute("aria-current");
        current = next;
        const line = items[current]?.line;
        line?.setAttribute("aria-current", "true");
        if (box && !box.contains(document.activeElement)) focusable(line || items[0]?.line);
        if (follow && !locked) scroll();
      },
    };
  }

  // ── 播放器 ──
  function setup(card) {
    const $ = selector => card.querySelector(selector);
    const audio = $("audio"), play = $(".gg-audio__play"), seek = $(".gg-audio__seek"), range = seek.querySelector("input"),
      volume = $(".gg-audio__volume .gg-slider"), mute = $(".gg-audio__mute"), number = Number(card.dataset.number);
    const last = [...audio.querySelectorAll("source")].pop();
    const lists = {};
    let at = 0;            // 播到哪里；音频还没载入时，是读者选好的位置
    let dragging = false;
    let spinner, late, notice;

    const total = () => (Number.isFinite(audio.duration) && audio.duration) || Number(card.dataset.length);
    const link = t => `#t=${clock(t)}${number > 1 ? `&n=${number}` : ""}`;

    // ── 时间 ──
    function paint(t = at) {
      const length = total();
      seek.style.setProperty("--at", Math.min(t / length, 1));
      range.max = length;
      range.value = t;
      range.setAttribute("aria-valuetext", `${clock(t)}，共 ${clock(length)}`);
      $(".gg-audio__now").textContent = clock(t);
      const chapters = lists.chapters?.items;
      if (chapters) $(".gg-audio__chapter").textContent = chapters[indexAt(chapters, t)]?.text || "";
      if (!dragging) for (const list of Object.values(lists)) list.show(t);
    }
    function buffered() {
      const ranges = audio.buffered;
      let end = 0;
      for (let i = 0; i < ranges.length; i++) if (ranges.start(i) <= at + 1) end = Math.max(end, ranges.end(i));
      seek.style.setProperty("--buffered", Math.min(end / total(), 1));
    }
    function go(t) {
      at = Math.min(Math.max(t, 0), total());
      if (audio.readyState) audio.currentTime = at;
      paint();
      for (const list of Object.values(lists)) list.resume();
    }

    // ── 播放 ──
    function start() {
      for (const other of players) if (other.audio !== audio) other.audio.pause();
      if (audio.error || audio.networkState === audio.NETWORK_NO_SOURCE) audio.load();  // 上次没连上，重新试
      tell();
      audio.play().catch(() => {});  // 播不了时有 error 事件，在那里提示
    }
    const toggle = () => audio.paused ? start() : audio.pause();
    function sync() {
      const on = !audio.paused;
      const busy = on && audio.readyState < audio.HAVE_FUTURE_DATA;
      card.classList.toggle("gg-audio--playing", on);
      card.classList.toggle("gg-audio--moving", on && !busy);
      play.setAttribute("aria-label", on ? "暂停" : "播放");
      if (busy && !spinner) {
        spinner = window.ggBtnLoading(play);
        late = setTimeout(() => tell("还没连上，网络可能很慢。"), LATE);
      } else if (!busy && spinner) {
        clearTimeout(late);
        spinner.remove();
        spinner = null;
        if (on) tell();
      }
      if (session === audio && navigator.mediaSession) navigator.mediaSession.playbackState = on ? "playing" : "paused";
    }
    // 连不上的提示；不带文字时撤掉
    function tell(text) {
      if (!text) {
        const focused = notice?.contains(document.activeElement);
        notice?.remove();
        notice = null;
        if (focused) play.focus({ preventScroll: true });
        return;
      }
      if (!notice) {
        notice = document.createElement("div");
        notice.className = "gg-audio__notice";
        notice.setAttribute("role", "alert");
        notice.innerHTML = '<p></p><button type="button" class="gg-text-btn">重试</button>';
        notice.lastChild.addEventListener("click", () => {
          audio.pause();
          audio.load();
          start();
        });
        $(".gg-audio__ui").append(notice);
      }
      notice.firstChild.textContent = text;
    }

    play.addEventListener("click", toggle);
    for (const button of card.querySelectorAll("[data-skip]")) button.addEventListener("click", () => go(at + Number(button.dataset.skip)));
    for (const type of ["play", "pause", "playing", "waiting", "canplay", "ended"]) audio.addEventListener(type, sync);
    audio.addEventListener("play", () => claim());
    audio.addEventListener("loadedmetadata", () => { if (at) audio.currentTime = at; paint(); });
    audio.addEventListener("timeupdate", () => {
      if (!audio.readyState || audio.seeking) return;
      at = audio.currentTime;
      if (!dragging) paint();
    });
    audio.addEventListener("progress", buffered);
    audio.addEventListener("seeked", () => { buffered(); position(); });
    audio.addEventListener("error", e => {  // <source> 的 error 不冒泡，所以用捕获；前面几个失败了浏览器会接着试下一个
      if (e.target !== audio && e.target !== last) return;
      audio.pause();
      sync();
      tell(navigator.onLine ? "音频没能加载，请检查网络后重试。" : "没有连接网络，音频没能加载。");
    }, true);

    range.addEventListener("input", () => { dragging = true; paint(Number(range.value)); });
    range.addEventListener("change", () => { dragging = false; go(Number(range.value)); });
    for (const type of ["pointerup", "pointercancel", "blur"]) range.addEventListener(type, () => setTimeout(() => {
      if (dragging) { dragging = false; paint(); }  // 拖出去又拖回原位时没有 change
    }));
    range.addEventListener("keydown", e => {
      const step = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5, PageDown: -60, PageUp: 60 }[e.key];
      if (step) go(at + step);
      else if (e.key === " ") toggle();
      else return;
      e.preventDefault();
    });

    $(".gg-audio__rate").addEventListener("change", e => {
      audio.defaultPlaybackRate = audio.playbackRate = Number(e.target.value);
      position();
    });
    const loud = () => {
      const level = audio.muted ? 0 : audio.volume;
      volume.style.setProperty("--at", level);
      volume.querySelector("input").value = level;
      volume.querySelector("input").setAttribute("aria-valuetext", `${Math.round(level * 100)}%`);
      mute.setAttribute("aria-pressed", String(!level));
    };
    volume.querySelector("input").addEventListener("input", e => { audio.volume = Number(e.target.value); audio.muted = false; });
    mute.addEventListener("click", () => {
      if (!audio.volume) audio.volume = 1;
      else audio.muted = !audio.muted;
    });
    audio.addEventListener("volumechange", loud);
    loud();

    $(".gg-audio__copy").addEventListener("click", async () => {
      const url = location.href.split("#")[0] + link(at);
      let text = `已复制 ${clock(at)} 的链接`;
      try {
        await navigator.clipboard.writeText(url);
      } catch {
        history.replaceState(history.state, "", url);
        text = "不能写剪贴板，链接已放进地址栏";
      }
      if (window.alert$) window.alert$.next(text);  // 主题的提示条，和复制代码时一样
      window.ggAnnounce?.(text);
    });

    // ── 锁屏和耳机按键 ──
    const actions = {
      play: start,
      pause: () => audio.pause(),
      seekbackward: d => go(at - (d.seekOffset || 15)),
      seekforward: d => go(at + (d.seekOffset || 30)),
      seekto: d => go(d.seekTime),
    };
    function claim() {
      const media = navigator.mediaSession;
      if (!media || session === audio) return;
      session = audio;
      const cover = $(".gg-audio__cover img"), by = $(".gg-audio__by").cloneNode(true);
      by.querySelectorAll("sup").forEach(note => note.remove());  // 脚注编号
      media.metadata = new MediaMetadata({
        title: $(".gg-audio__title").textContent,
        artist: by.textContent,
        artwork: cover?.naturalWidth ? [{ src: cover.currentSrc || cover.src, sizes: `${cover.naturalWidth}x${cover.naturalHeight}` }] : [],
      });
      for (const [name, act] of Object.entries(actions)) try { media.setActionHandler(name, act); } catch { /* 浏览器不认识这个键 */ }
      position();
    }
    function position() {
      if (session !== audio || !audio.readyState || !navigator.mediaSession?.setPositionState) return;
      navigator.mediaSession.setPositionState({ duration: total(), position: Math.min(audio.currentTime, total()), playbackRate: audio.playbackRate });
    }
    audio.addEventListener("loadedmetadata", position);

    // ── 介绍、转录稿 ──
    const about = $('[data-panel="about"]');
    const chapters = [...card.querySelectorAll('[data-panel="about"] .gg-audio__line')];
    if (chapters.length) {
      lists.chapters = timeline(null, chapters.map(line => ({ t: Number(line.dataset.t), line, text: line.lastElementChild.textContent })));
    }

    let loading;
    const script = $('[data-panel="script"]');
    const loadScript = () => loading ??= (async () => {
      const list = script.querySelector("ol"), count = script.querySelector(".gg-audio__count"), here = script.querySelector(".gg-audio__here"),
        search = script.querySelector("input"), src = list.dataset.src;
      count.textContent = "正在加载";
      let items;
      try {
        const answer = await fetch(src);
        if (!answer.ok) throw Error(answer.status);
        items = parse(await answer.text(), /\.lrc$/i.test(src));
        if (!items.length) throw Error("空的");
      } catch (error) {
        console.warn("转录稿没能加载：", error);
        loading = null;  // 收起再打开就重试
        count.textContent = "没能加载，收起后再打开重试";
        return;
      }
      const all = document.createDocumentFragment();
      for (const item of items) {
        const row = document.createElement("li"), time = document.createElement("time");
        item.line = document.createElement("a");
        item.words = document.createElement("span");
        item.line.className = "gg-audio__line";
        item.line.href = link(item.t);
        item.line.dataset.t = item.t;
        time.textContent = clock(item.t);
        item.words.textContent = item.text;
        item.line.append(time, item.words);
        row.append(item.line);
        all.append(row);
      }
      list.replaceChildren(all);
      count.textContent = "";
      const script_ = lists.script = timeline(list, items, () => { here.hidden = !script_.away; });
      script_.show(at);

      // 搜索：一句话常被切成两三句，所以在连起来的全文里找，再标到各句上
      const lower = items.map(item => item.text.toLowerCase());
      const full = lower.join("");
      const starts = [];
      lower.reduce((sum, text) => { starts.push(sum); return sum + text.length; }, 0);
      let marked = [];
      function find() {
        const query = search.value.trim().toLowerCase();
        for (const item of marked) item.words.textContent = item.text;
        const hits = new Map();
        let found = 0;
        if (query) for (let from = full.indexOf(query), i = 0; from >= 0; from = full.indexOf(query, from + query.length)) {
          found++;
          while (i + 1 < items.length && starts[i + 1] <= from) i++;
          for (let k = i; k < items.length && starts[k] < from + query.length; k++) {
            if (!hits.has(k)) hits.set(k, []);
            hits.get(k).push([Math.max(from - starts[k], 0), Math.min(from + query.length - starts[k], lower[k].length)]);
          }
        }
        marked = [];
        items.forEach((item, k) => { item.line.parentElement.hidden = Boolean(query) && !hits.has(k); });
        for (const [k, spans] of hits) {
          const { words, text } = items[k];
          let end = 0;
          words.textContent = "";
          for (const [a, b] of spans) {
            const mark = document.createElement("mark");
            mark.textContent = text.slice(a, b);
            words.append(text.slice(end, a), mark);
            end = b;
          }
          words.append(text.slice(end));
          marked.push(items[k]);
        }
        count.textContent = query ? (found ? `${found} 处` : "没有找到") : "";
        if (query) window.ggAnnounce?.(count.textContent);
        script_.lock(Boolean(query));
        if (query) { list.scrollTop = 0; here.hidden = false; } else script_.resume(true);
      }
      search.addEventListener("input", e => { if (!e.isComposing) find(); });  // 拼音还没选字时不搜
      search.addEventListener("compositionend", find);
      here.addEventListener("click", () => {
        if (search.value) { search.value = ""; find(); } else script_.resume();
      });
      if (search.value) find();
    })();

    function open(button, on) {
      const panel = document.getElementById(button.getAttribute("aria-controls"));
      for (const other of card.querySelectorAll(".gg-audio__toggles button")) {
        const chosen = other === button && on;
        other.setAttribute("aria-expanded", String(chosen));
        const panel = document.getElementById(other.getAttribute("aria-controls"));
        panel.hidden = chosen ? false : panel === about ? "until-found" : true;  // 收起的介绍仍能用页内查找找到
      }
      if (!on) return;
      if (panel === script) loadScript().then(() => lists.script?.resume(true));
    }
    // 页内查找、脚注的返回箭头落到收起的介绍里时，浏览器会自己展开它，按钮跟着变
    about?.addEventListener("beforematch", () => open($(`[aria-controls="${about.id}"]`), true));
    for (const button of card.querySelectorAll(".gg-audio__toggles button")) {
      button.addEventListener("click", () => open(button, button.getAttribute("aria-expanded") !== "true"));
    }

    paint();
    card.classList.remove("gg-audio--raw");
    card.classList.add("gg-audio--on");
    return {
      card, audio, number, go,
      // 从网址或正文链接过来：打开稿子（没有就打开章节），滚到播放器
      reveal() {
        const buttons = [...card.querySelectorAll(".gg-audio__toggles button")];
        if (buttons.length && !buttons.some(b => b.getAttribute("aria-expanded") === "true")) open(buttons[buttons.length - 1], true);
        card.scrollIntoView({ behavior: still() ? "instant" : "smooth" });
      },
      stop() {
        clearTimeout(late);
        audio.pause();
        audio.querySelectorAll("source").forEach(source => source.remove());
        audio.load();  // 断开下载
        if (session !== audio) return;
        session = null;
        navigator.mediaSession.metadata = null;
        navigator.mediaSession.playbackState = "none";
        for (const name of Object.keys(actions)) try { navigator.mediaSession.setActionHandler(name, null); } catch { /* 同上 */ }
      },
    };
  }

  // ── 时间链接 ──
  function locate(hash) {
    const m = /^#t=([\d:]+)(?:&n=(\d+))?$/.exec(hash);
    const player = m && players.find(p => p.number === Number(m[2] || 1));
    if (player) player.go(seconds(m[1]));
    return player;
  }
  document.addEventListener("click", e => {
    const link = e.target.closest?.('a[href*="#t="]');
    if (!link || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || link.pathname !== location.pathname || link.host !== location.host) return;
    const inside = players.find(p => p.card.contains(link));
    if (inside && link.dataset.t) inside.go(Number(link.dataset.t));  // 稿子里的句子用精确到毫秒的时间
    const player = link.dataset.t && inside || locate(link.hash);
    if (!player) return;
    e.preventDefault();
    e.stopPropagation();  // 主题会把它当成页内锚点
    if (!inside) player.reveal();
  }, true);
  addEventListener("hashchange", () => locate(location.hash)?.reveal());

  addEventListener("pagehide", () => { for (const { audio } of players) audio.pause(); });

  let first = true;
  function start() {
    for (let i = players.length - 1; i >= 0; i--) if (!players[i].card.isConnected) players.splice(i, 1)[0].stop();
    for (const card of document.querySelectorAll(".gg-audio:not(.gg-audio--on)")) {
      if (!card.querySelector(".gg-audio__ui")) continue;
      try {
        players.push(setup(card));
      } catch (error) {  // 换回浏览器自带的播放器
        console.error("音频播放器没能启动：", error);
        card.classList.add("gg-audio--raw");
      }
    }
    const player = locate(location.hash);
    // 刷新时浏览器会回到原来的滚动位置，不再滚一次
    if (player && !(first && performance.getEntriesByType("navigation")[0]?.type === "reload")) requestAnimationFrame(() => player.reveal());
    first = false;
  }
  if (window.document$) window.document$.subscribe(start);
  else start();
})();
