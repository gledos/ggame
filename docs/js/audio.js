// 音频播放器（.gg-audio）：播客和音乐。写法见 docs/mkdocs/图片和媒体.md「音频」，样式在 css/media.css，
// 按钮、章节、进度条的 HTML 由 scripts/sitebuild/audio_embeds.py 在构建时写好，这里只管操作。
//
// - 用真正的 <audio>，锁屏后照常播放；点播放之前不下载音频（preload="none"），那之前选的位置记在 at 里。
// - 节目介绍写在页面里，里面的 [时间] 构建时变成了链接，列表项开头的就是章节。
// - 转录稿（.vtt）和歌词（.lrc）一直露出当前的一句，跟着播放滚动，点按钮展开成整栏；播放器快进入屏幕时才下载。
//   每句是一个 #t=时间 的链接，点了跳过去，也能右键复制；平时露出的那一句，点了是展开整栏。
// - 正文里写 [文字](#t=1:00:38) 也会定位到那一处；一页有几个播放器时，第二个起写 #t=1:00:38&n=2。
// - 打开带 #t= 的网址只定位，不自动播放。
// - 离开页面时停止播放、断开下载：即时换页会换掉正文，但拿掉的 <audio> 还会接着响，所以要在这里停。
(() => {
  "use strict";
  const root = document.documentElement;
  if (root.hasAttribute("data-gg-archive")) return;

  const LATE = 10000;  // 等这么久还没声音，就提示可能没连上
  const SAVE = 5000;   // 下载按钮展开后，鼠标不在上面时，过这么久收回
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
  // 只露出一句时不能自己滚（手机上划过它会卡住页面），一直跟随。
  // 只滚这一栏自己，不动页面。items 是 [{ t, line }]，line 是那一句的 <a>
  function timeline(box, items, changed, shown) {
    let current = -1, follow = true, locked = false;
    const focusable = line => { box?.querySelector('[tabindex="0"]')?.setAttribute("tabindex", "-1"); if (line && !box?.closest("[data-peek]")) line.tabIndex = 0; };
    if (box) for (const { line } of items) line.tabIndex = -1;  // 上千句只占一个 Tab 位，里面用方向键走
    if (box) focusable(items[0]?.line);

    function scroll(instant) {
      const line = items[Math.max(current, 0)]?.line;
      if (!line?.isConnected || !box?.clientHeight || box.scrollHeight <= box.clientHeight) return;
      const top = box.scrollTop + line.getBoundingClientRect().top - box.getBoundingClientRect().top
        - Math.min(box.clientHeight * .35, Math.max(box.clientHeight - line.offsetHeight, 0) / 2);
      const far = Math.abs(top - box.scrollTop) > box.clientHeight * 1.5;
      box.scrollTo({ top, behavior: instant || far || still() ? "instant" : "smooth" });
    }
    const release = () => {
      if (!follow || box.scrollHeight <= box.clientHeight) return;
      follow = false;
      changed?.();
    };
    const browse = () => { if (!box.closest("[data-peek]")) release(); };
    box?.addEventListener("wheel", browse, { passive: true });
    box?.addEventListener("touchmove", browse, { passive: true });
    // 展开、收起时高度一直在变，当前句跟着留在原来的比例上
    if (box) new ResizeObserver(() => { if (follow && !locked) scroll(true); }).observe(box);
    box?.addEventListener("pointerdown", e => { if (e.target === box) release(); });  // 拖滚动条
    box?.addEventListener("keydown", e => {
      const lines = items.filter(item => !item.line.parentElement.hidden).map(item => item.line);
      const at = lines.indexOf(document.activeElement);
      const to = { ArrowDown: at + 1, ArrowUp: at - 1, PageDown: at + 10, PageUp: at - 10, Home: 0, End: lines.length - 1 }[e.key];
      if (at < 0 || to === undefined) return;
      e.preventDefault();
      browse();
      const line = lines[Math.min(Math.max(to, 0), lines.length - 1)];
      focusable(line);
      line.focus();
    });

    return {
      items,
      get away() { return !follow || locked; },
      // 稿内搜索时只显示找到的句子，不跟着滚
      lock(on) { locked = on; },
      resume(instant) {
        follow = true;
        changed?.();
        if (box && !box.contains(document.activeElement)) focusable(items[Math.max(current, 0)].line);
        if (!locked) scroll(instant);
      },
      show(t) {
        const next = indexAt(items, t);
        if (next === current) return;
        items[current]?.line.removeAttribute("aria-current");
        current = next;
        const line = items[current]?.line;
        line?.setAttribute("aria-current", "true");
        if (box && !box.contains(document.activeElement)) focusable(line || items[0]?.line);
        if (follow && !locked) scroll();
        shown?.(items[Math.max(current, 0)], current >= 0);
      },
    };
  }

  // ── 菜单 ──
  // .gg-menu（md3.css）：点按钮弹出，选一项。用浏览器自带的 popover：显示在最上层，不会被卡片裁掉，点外面、按 Esc 会关。
  // 这里补上位置、方向键和焦点。返回一个函数，换页时关掉菜单、去掉监听
  function menu(button, box, pick) {
    const items = [...box.children];
    let open;  // 打开期间的监听，关闭时一起去掉
    // 和按钮左边对齐，放在下面；下面放不下就翻到上面，右边放不下就往左挪
    const place = () => {
      const edge = 8, gap = 4, at = button.getBoundingClientRect(), width = root.clientWidth;
      if (at.bottom < 0 || at.top > innerHeight) return box.hidePopover();
      const below = innerHeight - at.bottom - gap - edge, above = at.top - gap - edge;
      const up = box.scrollHeight > below && above > below;
      box.style.maxHeight = `${Math.max(up ? above : below, 0)}px`;
      box.style.left = `${Math.max(Math.min(at.left, width - box.offsetWidth - edge), edge)}px`;
      box.style.top = up ? "auto" : `${at.bottom + gap}px`;
      box.style.bottom = up ? `${innerHeight - at.top + gap}px` : "auto";
      box.toggleAttribute("data-up", up);
    };
    const close = () => { open?.abort(); open = null; };
    box.addEventListener("beforetoggle", e => {
      button.setAttribute("aria-expanded", String(e.newState === "open"));
      close();
      if (e.newState !== "open") return;
      open = new AbortController();
      const { signal } = open;
      addEventListener("scroll", place, { passive: true, signal });
      addEventListener("resize", place, { signal });
      requestAnimationFrame(() => {  // 这时已经弹出，还没画出来
        if (signal.aborted) return;
        place();
        items.find(item => item.ariaChecked === "true")?.focus({ preventScroll: true });
      });
    });
    // 点外面关掉时，浏览器不把焦点还给按钮；读者点的是别的按钮、输入框时，焦点留在那里
    box.addEventListener("toggle", e => {
      const now = document.activeElement;
      if (e.newState === "closed" && (!now || now === document.body || box.contains(now))) button.focus({ preventScroll: true });
    });
    button.addEventListener("keydown", e => {
      if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
      e.preventDefault();
      box.showPopover?.();
    });
    box.addEventListener("keydown", e => {
      if (e.key === "Tab") return box.hidePopover();
      const count = items.length, at = items.indexOf(document.activeElement);
      const to = { ArrowDown: at + 1, ArrowUp: at < 0 ? count - 1 : at - 1, Home: 0, End: count - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault();
      items[(to + count) % count].focus();
    });
    const choose = item => {
      for (const other of items) other.setAttribute("aria-checked", String(other === item));
      pick(item);
    };
    box.addEventListener("click", e => {
      const item = e.target.closest("[role=menuitemradio]");
      if (!item) return;
      choose(item);
      box.hidePopover();
    });
    // 旧浏览器没有 popover：点一下换成下一项
    if (!box.showPopover) button.addEventListener("click", () => choose(items[(items.findIndex(item => item.getAttribute("aria-checked") === "true") + 1) % items.length]));
    return () => {
      close();
      if (box.isConnected && box.matches(":popover-open")) box.hidePopover();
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
    let slide = () => {};  // 平时的那一句太长时跟着播放滑动，稿子加载后才有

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
      slide();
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
      card.toggleAttribute("data-playing", on);  // 不用类名：稿子有上千行，祖先的类名一变就要全部重算样式
      card.toggleAttribute("data-moving", on && !busy);
      slide();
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
    audio.addEventListener("seeked", () => { buffered(); position(); slide(); });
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

    const rate = $(".gg-audio__rate");
    const closeRate = menu(rate, rate.nextElementSibling, item => {
      audio.defaultPlaybackRate = audio.playbackRate = Number(item.value);
      rate.firstChild.data = item.textContent;
      rate.setAttribute("aria-label", `播放速度，${item.textContent}`);
      slide();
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
    let fill = () => {};
    const idle = window.requestIdleCallback ? act => requestIdleCallback(act, { timeout: 2000 }) : act => setTimeout(act, 50);
    const script = $('[data-panel="script"]');
    const loadScript = () => loading ??= (async () => {
      const list = script.querySelector("ol"), count = script.querySelector(".gg-audio__count"), here = script.querySelector(".gg-audio__here"),
        search = script.querySelector("input"), src = list.dataset.src;
      const tell = child => {
        const row = document.createElement("li");
        row.className = "gg-audio__wait";
        row.append(child);
        list.replaceChildren(row);
      };
      tell("正在加载");
      let items;
      try {
        const answer = await fetch(src);
        if (!answer.ok) throw Error(answer.status);
        items = parse(await answer.text(), /\.lrc$/i.test(src));
        if (!items.length) throw Error("空的");
      } catch (error) {
        console.warn("转录稿没能加载：", error);
        loading = null;
        const again = document.createElement("button");
        again.type = "button";
        again.className = "gg-text-btn";
        again.textContent = "没能加载，点这里重试";
        again.addEventListener("click", loadScript);
        tell(again);
        return;
      }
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
      }
      list.replaceChildren();
      // 平时的那一句，盖在稿子上面
      const one = document.createElement("a"), frame = document.createElement("span"), words = document.createElement("span");
      one.className = "gg-audio__one";
      one.setAttribute("aria-expanded", "false");
      one.setAttribute("aria-controls", script.id);
      frame.append(words);
      one.append(frame);
      // 一行放不下时跟着这一句的时间滑动：开头停 20%，滑 60%，结尾停 20%。暂停、跳转、变速都跟着
      let now = items[0], sliding;
      slide = () => {
        sliding?.cancel();
        sliding = null;
        const style = getComputedStyle(frame);
        const over = Math.ceil(words.offsetWidth - frame.clientWidth + parseFloat(style.paddingLeft) + parseFloat(style.paddingRight));
        one.toggleAttribute("data-long", frame.clientWidth > 0 && over > 0);
        if (!one.hasAttribute("data-long") || still()) return;
        const next = items[items.indexOf(now) + 1]?.t ?? total();
        // 后面空着很久才有下一句时，不拖到那么慢
        const length = Math.max(Math.min(next - now.t, Math.max(4, now.text.length * .4)), .5) * 1000;
        sliding = words.animate([
          { translate: "0" }, { translate: "0", offset: .2, easing: "cubic-bezier(.3, .1, .7, .9)" },
          { translate: `${-over}px`, offset: .8 }, { translate: `${-over}px` },
        ], { duration: length, fill: "both" });
        sliding.currentTime = Math.min(Math.max(((audio.readyState ? audio.currentTime : at) - now.t) * 1000, 0), length);
        sliding.playbackRate = audio.playbackRate;
        if (!card.hasAttribute("data-moving") || audio.seeking || at < now.t) sliding.pause();
      };
      new ResizeObserver(() => slide()).observe(one);  // 展开又收起、窗口变宽变窄
      const shown = (item, said) => {
        one.href = link(item.t);
        one.dataset.t = item.t;
        one.toggleAttribute("data-said", said);
        now = item;
        if (words.textContent !== item.text) words.textContent = item.text;
        slide();
        if (one.offsetParent && !still()) frame.animate({ opacity: [0, 1], translate: ["0 .6rem", "0 0"] }, { duration: 250, easing: "cubic-bezier(.05, .7, .1, 1)" });
      };
      shown(items[0], false);
      const script_ = lists.script = timeline(list, items, () => { here.hidden = !script_.away; }, shown);
      script_.show(at);
      script.append(one);
      if (one.offsetParent && !still()) frame.animate({ opacity: [0, 1], translate: ["0 1.4rem", "0 0"] }, { duration: 450, easing: "cubic-bezier(.05, .7, .1, 1)" });
      // 平时只看得见一句，上千行趁空闲一批批放进去；点了展开就一次放完
      let put = 0;
      fill = count => {
        list.append(...items.slice(put, put + count).map(item => item.line.parentElement));
        put += count;
        if (put < items.length) return idle(() => fill(120));
        fill = () => {};
        script_.resume(true);
      };
      if (view === "script") fill(Infinity); else idle(() => fill(120));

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

    // 下面这一块显示什么：rest 是平时的样子（露出一句稿子；没有稿子就什么都不显示），"about"、"script" 是展开的一栏。
    // 稿子从一句变成整栏时变高，由样式过渡，时间从左边滑出来；介绍和稿子互换时，旧的滑出去、新的滑进来，高度一起变
    const stage = $(".gg-audio__stage"), rest = script ? "peek" : "";
    const panelOf = name => name === "about" ? about : name ? script : null;
    let view = rest;
    let settle = () => {};  // 动画没放完又点了：直接跳到放完的样子
    const hide = panel => { panel.hidden = panel === about ? "until-found" : true; };  // 收起的介绍仍能用页内查找找到
    function show(next, instant) {
      if (next === view) return;
      const from = panelOf(view), to = panelOf(next);
      view = next;
      eased();
      for (const button of toggles) button.setAttribute("aria-expanded", String(button.dataset.view === next));
      if (next === "peek") {
        const search = script.querySelector("input");
        if (search.value) { search.value = ""; search.dispatchEvent(new Event("input")); }
      }
      if (next === "script") { loadScript(); fill(Infinity); }
      if (from !== to) {
        const before = stage.getBoundingClientRect().height;
        settle();
        if (to) to.hidden = false;
        if (to === script) script?.toggleAttribute("data-peek", next === "peek");
        if (instant || still()) { if (from) hide(from); } else move(from, to, before);
      } else {
        script.toggleAttribute("data-peek", next === "peek");
        if (!instant && !still()) times(next === "script");
      }
      if (to === script) lists.script?.resume(true);
    }
    // 展开时，句子往右让开，时间滑出来；收起时反过来，放完再盖上单独的那一句。只动当前句附近看得见的几行
    let eased = () => {};
    function times(on) {
      const items = lists.script?.items;
      if (!items) return;
      const now = Math.max(indexAt(items, at), 0), aside = "-2.8rem";  // 时间的宽度加间隔，和 media.css 一致
      const timing = { duration: 400, easing: "cubic-bezier(.2, 0, 0, 1)", fill: "both", direction: on ? "normal" : "reverse" };
      const first = Math.max(Math.min(now - 5, items.length - 15), 0);
      const moves = items.slice(first, first + 15).flatMap(({ line, words }) => [
        words.animate({ translate: [aside, "0"] }, timing),
        line.firstElementChild.animate({ opacity: [0, 1], translate: ["-1rem", "0"] }, timing),
      ]);
      moves.push(items[now].line.animate({ backgroundColor: ["transparent", getComputedStyle(items[now].line).backgroundColor] }, timing));
      script.toggleAttribute("data-easing", !on);
      eased = () => {
        eased = () => {};
        for (const one of moves) one.cancel();
        script.removeAttribute("data-easing");
      };
      moves[0].onfinish = () => eased();
    }
    function move(from, to, before) {
      const side = (from || to) === about ? -1 : 1;  // 介绍在左，稿子在右
      const slide = from && to ? "1.6rem" : "0rem";
      const moves = [];
      stage.toggleAttribute("data-moving", true);
      if (from) {
        from.toggleAttribute("data-leaving", true);
        from.inert = true;
        moves.push(from.animate({ opacity: [1, 0], translate: ["0", `calc(${slide} * ${side})`] }, { duration: 140, easing: "cubic-bezier(.3, 0, .8, .15)", fill: "forwards" }));
      }
      if (to) moves.push(to.animate({ opacity: [0, 1], translate: [`calc(${slide} * ${from ? -side : side})`, "0"] }, { duration: 300, delay: from ? 90 : 0, easing: "cubic-bezier(.05, .7, .1, 1)", fill: "backwards" }));
      const grow = stage.animate({ height: [`${before}px`, `${stage.getBoundingClientRect().height}px`] }, { duration: 400, easing: "cubic-bezier(.2, 0, 0, 1)" });
      moves.push(grow);
      settle = () => {
        settle = () => {};
        for (const one of moves) one.cancel();
        stage.removeAttribute("data-moving");
        if (!from) return;
        from.removeAttribute("data-leaving");
        from.inert = false;
        hide(from);
      };
      grow.onfinish = () => settle();
    }
    const toggles = [...card.querySelectorAll(".gg-audio__toggles button")];
    for (const button of toggles) {
      const name = button.dataset.view = document.getElementById(button.getAttribute("aria-controls")).dataset.panel;
      button.addEventListener("click", () => show(view === name ? rest : name));
    }
    // 页内查找、脚注的返回箭头落到收起的介绍里时，浏览器会自己展开它，按钮跟着变
    about?.addEventListener("beforematch", () => show("about", true));

    // 稿子有几十 KB，播放器快进入屏幕时才下载
    const near = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      near.disconnect();
      loadScript();
    }, { rootMargin: "400px 0px" });
    if (script) near.observe(card);

    // 封面还没下载好时，好了再淡入，不突然冒出来
    const cover = $(".gg-audio__cover img");
    if (cover && !(cover.complete && cover.naturalWidth) && !still()) {
      const fade = cover.animate({ opacity: [0, 1] }, { duration: 300, easing: "ease-out", fill: "backwards" });
      fade.pause();
      cover.decode().catch(() => {}).then(() => fade.play());
    }

    // ── 下载 ──
    // 平时只有图标；点一下展开成格式、时长、大小，再点才下载。鼠标或键盘焦点不在上面时，过一会儿收回
    const save = $(".gg-audio__save");
    let folding;
    const fold = () => { clearTimeout(folding); save.classList.remove("gg-audio__save--open"); };
    const held = () => save.matches(":focus-visible") || matchMedia("(hover: hover)").matches && save.matches(":hover");  // 触屏点过以后 :hover 会一直留着
    const foldLater = () => {
      clearTimeout(folding);
      if (save.classList.contains("gg-audio__save--open")) folding = setTimeout(() => { if (!held()) fold(); }, SAVE);
    };
    save.addEventListener("click", e => {
      if (!save.classList.contains("gg-audio__save--open") && !(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) {
        e.preventDefault();
        save.classList.add("gg-audio__save--open");
        window.ggAnnounce?.("再点一次开始下载");
      }
      foldLater();
    });
    save.addEventListener("pointerleave", foldLater);
    save.addEventListener("blur", foldLater);
    save.addEventListener("keydown", e => { if (e.key === "Escape") fold(); });

    paint();
    card.classList.remove("gg-audio--raw");
    card.classList.add("gg-audio--on");
    requestAnimationFrame(() => requestAnimationFrame(() => card.toggleAttribute("data-ready", true)));  // 之后才有过渡动画
    return {
      card, audio, number, go,
      // 点了平时露出的那一句：展开整栏，焦点从它移到稿子里的当前句
      expand() {
        show("script");
        const { items } = lists.script;
        items[Math.max(indexAt(items, at), 0)].line.focus({ preventScroll: true });
      },
      // 从网址或正文链接过来：滚到播放器。稿子本来就露出一句；没有稿子的打开章节
      reveal() {
        if (!script && chapters.length) show("about");
        card.scrollIntoView({ behavior: still() ? "instant" : "smooth" });
      },
      stop() {
        clearTimeout(late);
        clearTimeout(folding);
        near.disconnect();
        closeRate();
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
    if (inside && link.matches(".gg-audio__one")) {
      e.preventDefault();
      e.stopPropagation();
      return inside.expand();
    }
    if (inside && link.dataset.t) inside.go(Number(link.dataset.t));  // 稿子里的句子用精确到毫秒的时间
    const player = link.dataset.t && inside || locate(link.hash);
    if (!player) return;
    e.preventDefault();
    e.stopPropagation();  // 主题会把它当成页内锚点
    if (!inside) player.reveal();
  }, true);
  addEventListener("hashchange", () => locate(location.hash)?.reveal());

  addEventListener("pagehide", () => { for (const { audio } of players) audio.pause(); });

  let first = !document.currentScript.hasAttribute("data-instant");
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
