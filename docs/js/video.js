// 点击后加载的 YouTube 视频（.gg-video）。写法见 docs/mkdocs/写作规范.md，样式在 css/media.css，
// 外框和播放器地址（data-embed）由 scripts/video_embeds.py 在构建时写好。
//
// 点之前只是带封面的普通链接，不向 YouTube 或 Google 发任何请求。点了以后在封面上放
// youtube-nocookie.com 的播放器并自动播放。按住 Cmd、Ctrl 等键或用中键点击照常开新标签页。
// 离开页面时撤掉播放器：即时换页会连正文一起换掉，整页跳转和往返缓存靠 pagehide。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const LATE = 10000;  // 这么久还没有播放器的回音，就提示可能没连上
  const playing = new Map();  // 播放器 iframe → 撤掉它的函数

  function loading(button) {
    if (window.ggMorphKeyframes && !document.getElementById("gg-loading-morph")) {
      const style = document.createElement("style");
      style.id = "gg-loading-morph";
      style.textContent = "@keyframes gg-loading-morph{" + window.ggMorphKeyframes() + "}";
      document.head.append(style);
    }
    const box = document.createElement("span");
    box.className = "gg-btn-loading";
    box.innerHTML = "<span><span></span></span>";
    button.append(box);
    return box;
  }

  function play(link) {
    const frame = link.parentElement;
    if (frame.querySelector("iframe")) return;
    const note = frame.parentElement.querySelector(".gg-video__note");
    const text = note.textContent;
    const url = new URL(link.dataset.embed);
    for (const [k, v] of Object.entries({ autoplay: 1, playsinline: 1, enablejsapi: 1, origin: location.origin })) url.searchParams.set(k, v);

    const iframe = document.createElement("iframe");
    iframe.title = link.getAttribute("aria-label").replace(/^播放视频/, "YouTube 播放器");
    iframe.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture; web-share";
    iframe.allowFullscreen = true;
    iframe.referrerPolicy = "strict-origin-when-cross-origin";  // 不带来源网址时 YouTube 会报错 153，拒绝播放
    iframe.src = url;
    const spinner = loading(link.querySelector(".gg-video__play"));
    note.setAttribute("aria-live", "polite");

    // 连不上时浏览器也会触发 load（显示它自己的错误页），所以另外向播放器打招呼（YouTube IFrame API 的消息格式），
    // 有回音才算连上
    let hello;
    const late = setTimeout(() => { note.textContent = "似乎没连上 YouTube，请检查代理"; }, LATE);
    const heard = event => {
      if (event.source !== iframe.contentWindow || event.origin !== url.origin) return;
      quiet();
      note.textContent = text;
      iframe.classList.add("gg-video__in");
    };
    const quiet = () => {
      clearInterval(hello);
      clearTimeout(late);
      removeEventListener("message", heard);
    };
    addEventListener("message", heard);
    iframe.addEventListener("load", () => {
      iframe.classList.add("gg-video__in");
      clearInterval(hello);
      let left = 10;
      const greet = () => {
        if (!iframe.isConnected) return quiet();
        if (!left--) return clearInterval(hello);
        iframe.contentWindow.postMessage('{"event":"listening","id":1,"channel":"widget"}', url.origin);
      };
      hello = setInterval(greet, 1000);
      greet();
    });

    playing.set(iframe, () => {
      quiet();
      iframe.remove();
      spinner.remove();
      link.inert = false;
      note.textContent = text;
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

  function start() {
    for (const iframe of playing.keys()) if (!iframe.isConnected) { playing.get(iframe)(); playing.delete(iframe); }
    for (const img of document.querySelectorAll("a.gg-video > img")) if (img.complete && !img.naturalWidth) img.classList.add("gg-video__broken");
  }
  if (window.document$) window.document$.subscribe(start);
  else start();
})();
