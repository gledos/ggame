// 点击后加载的 YouTube 视频（.gg-video）。写法见 docs/mkdocs/图片和媒体.md，样式在 css/media.css，
// 外框和播放器地址（data-embed）由 scripts/sitebuild/video_embeds.py 在构建时写好。
//
// 点之前只是带封面的普通链接，不向 YouTube 或 Google 发任何请求。点了以后在封面上放
// youtube-nocookie.com 的播放器并自动播放。按住 Cmd、Ctrl 等键或用中键点击照常开新标签页。
// 连不上时在视频框里提示可能被 GFW 屏蔽，可以重试；之后又连上了，提示自动撤掉。
// 离开页面时撤掉播放器：即时换页会连正文一起换掉，整页跳转和往返缓存靠 pagehide。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const LATE = 10000;  // 这么久还没有播放器的回音，就提示没连上
  const playing = new Map();  // 播放器 iframe → 撤掉它的函数

  // 连不上的提示，盖满视频框，卡片高度不变
  function blocked(link) {
    const box = document.createElement("div");
    box.className = "gg-video__blocked";
    box.setAttribute("role", "alert");
    box.innerHTML = '<p>没连上 YouTube，可能被 <a>GFW</a> 屏蔽了</p><button type="button" class="gg-text-btn">重试</button>';
    box.querySelector("a").href = link.dataset.gfw;
    box.querySelector("button").addEventListener("click", () => {
      const iframe = box.parentElement.querySelector("iframe");
      playing.get(iframe)();
      playing.delete(iframe);
      play(link);
    });
    return box;
  }

  function play(link) {
    const frame = link.parentElement;
    if (frame.querySelector("iframe")) return;
    const url = new URL(link.dataset.embed);
    for (const [k, v] of Object.entries({ autoplay: 1, playsinline: 1, enablejsapi: 1, origin: location.origin })) url.searchParams.set(k, v);

    const iframe = document.createElement("iframe");
    iframe.title = link.getAttribute("aria-label").replace(/^播放视频/, "YouTube 播放器");
    iframe.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture; web-share";
    iframe.allowFullscreen = true;
    iframe.referrerPolicy = "strict-origin-when-cross-origin";  // 不带来源网址时 YouTube 会报错 153，拒绝播放
    iframe.src = url;
    const spinner = ggBtnLoading(link.querySelector(".gg-video__play"));

    // 从放进页面起每半秒向播放器打一次招呼（YouTube IFrame API 的消息格式），有回音才算连上，这时才露出播放器。
    // 不看 load 事件：连不上时浏览器显示错误页也会触发它；反过来，播放器里只要有一张图卡住，视频播着它也不来。
    // 视频不让播时播放器照样有回音，由 YouTube 自己说明原因。播放器的网页打开之前框里还是空白页，
    // 指定收信网址会在控制台报错，消息里又没有内容，所以用 "*"
    let notice;
    const late = setTimeout(() => { frame.append(notice = blocked(link)); }, LATE);
    const heard = event => {
      if (event.source !== iframe.contentWindow || event.origin !== url.origin) return;
      quiet();
      iframe.classList.add("gg-video__in");
      const focused = notice?.contains(document.activeElement);
      notice?.remove();
      if (focused) iframe.focus({ preventScroll: true });
    };
    const quiet = () => {
      clearInterval(hello);
      clearTimeout(late);
      removeEventListener("message", heard);
    };
    addEventListener("message", heard);
    const hello = setInterval(() => {
      if (!iframe.isConnected) return quiet();
      iframe.contentWindow.postMessage('{"event":"listening","id":1,"channel":"widget"}', "*");
    }, 500);

    playing.set(iframe, () => {
      quiet();
      iframe.remove();
      spinner.remove();
      notice?.remove();
      link.inert = false;
    });
    frame.append(iframe);
    link.inert = true;
    iframe.focus({ preventScroll: true });
  }

  addEventListener("click", event => {
    const link = event.target.closest?.("a.gg-video[data-embed]");
    if (!link || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    play(link);
  }, true);

  addEventListener("pagehide", () => {
    for (const stop of playing.values()) stop();
    playing.clear();
  });

  // 封面还没上传或取不到时藏起破图。浏览器不支持 JPEG XL 时先报错，media-polyfill.js 换上能显示的图后再露出来
  const cover = event => {
    if (event.target.matches?.("a.gg-video > img")) event.target.classList.toggle("gg-video__broken", event.type === "error");
  };
  addEventListener("error", cover, true);
  addEventListener("load", cover, true);

  // 在首次导航前解析相对路径。直接打开音频页时，模板已经引入 audio.js。
  const path = document.currentScript.dataset.audio;
  const audioSrc = path && new URL(path, document.baseURI).href;
  let requested = false;
  function loadAudio() {
    if (!audioSrc || requested || !document.querySelector(".gg-audio__ui")) return;
    requested = true;
    const script = document.createElement("script");
    script.src = audioSrc;
    script.dataset.instant = "";
    // 初次下载期间保留最后一次操作，离开页面后不再触发。
    let pending;
    function capture(event) {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
      const target = event.target.closest('.gg-audio__ui button, a[href^="#t="]');
      if (!target) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      pending = target;
    }
    document.addEventListener("click", capture, true);
    script.onload = () => {
      document.removeEventListener("click", capture, true);
      script.onload = script.onerror = null;
      if (pending?.isConnected) pending.click();
    };
    script.onerror = () => {
      document.removeEventListener("click", capture, true);
      requested = false;
      script.remove();
      for (const card of document.querySelectorAll(".gg-audio")) card.classList.add("gg-audio--raw");
    };
    document.head.append(script);
  }

  function start() {
    loadAudio();
    for (const iframe of playing.keys()) if (!iframe.isConnected) { playing.get(iframe)(); playing.delete(iframe); }
    for (const img of document.querySelectorAll("a.gg-video > img")) if (img.complete && !img.naturalWidth) img.classList.add("gg-video__broken");
  }
  if (window.document$) window.document$.subscribe(start);
  else start();
})();
