// 图像比较滑块：页面里有 <img-comparison-slider> 时才加载 img-comparison-slider。
// 条目里照常写 <img-comparison-slider markdown=1>，两张图加 { .off-glb slot="first" } / slot="second"，
// 不用再在条目里写 <script> 和 <link>。写法和原因见 docs/mkdocs/图像比较滑块.md，外观在 md3.css。
//
// 库按版本号放在 media.gledos.science/lib/（和 media-polyfill.js 的两个库一样），升级时上传新版本目录再改这里。
// 库的 styles.css 只有「渲染好之前先隐藏」几行，已经抄进 md3.css，所以只加载脚本。
// 把手换成 MD3 滑块那样的竖条：加载前给每个滑块塞一个 slot="handle" 的空元素，样式在 md3.css。
// 滑块渲染好之前是隐藏的，所以这一步不会让页面跳动。
(() => {
  "use strict";
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const SRC = "https://media.gledos.science/lib/img-comparison-slider@8.0.7/index.js";
  let loading;
  // 只需加载一次：之后换页换进来的滑块，浏览器会自动套用已注册的自定义元素。image-viewer.js 也用它
  const load = window.ggLoadCompare = () => loading ??= new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = SRC;
    script.onload = resolve;
    script.onerror = () => { loading = null; reject(new Error("滑块没能加载")); };
    document.head.append(script);
  });

  // 仅从无图页开始浏览时需要。先把相对路径按初始页面解析，避免换页后目录改变。
  const path = document.currentScript.dataset.viewer;
  if (path && window.document$ && window.HTMLDialogElement) {
    const src = new URL(path, document.baseURI).href;
    let loadingViewer = false, pending;
    const earlyClick = e => {
      const a = e.target.closest?.("article a.glightbox");
      if (!a || e.button || e.ctrlKey || e.shiftKey || e.metaKey || e.altKey) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      pending = a;
    };
    document$.subscribe(() => {
      pending = null;
      if (loadingViewer || !document.querySelector("article a.glightbox")) return;
      loadingViewer = true;
      const script = document.createElement("script");
      script.src = src;
      addEventListener("click", earlyClick, true);
      script.onload = script.onerror = event => {
        removeEventListener("click", earlyClick, true);
        // 失败时保留原图链接，下一次换页再试。
        if (event.type === "error") loadingViewer = false;
        if (pending?.isConnected) pending.click();
        pending = null;
      };
      document.head.append(script);
    });
  }

  function start() {
    const sliders = document.querySelectorAll("img-comparison-slider");
    if (!sliders.length) return;
    for (const slider of sliders) {
      if (slider.querySelector(":scope > [slot=handle]")) continue;
      const handle = document.createElement("span");
      handle.slot = "handle";
      handle.className = "gg-compare-handle";
      slider.append(handle);
    }
    load().catch(() => {});
  }

  start();
  if (window.document$) window.document$.subscribe(start);
})();
