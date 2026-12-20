// 在回放中保留推文的文字，跳过嵌入脚本和首页计数器。模板内容不会触发浏览器预加载。
function mountLiveEmbeds() {
    for (const template of document.querySelectorAll("template[data-gg-live]")) {
        template.replaceWith(document.importNode(template.content, true));
    }
}
if (!document.documentElement.hasAttribute("data-gg-archive")) {
    const root = document.documentElement;
    // archive.today 可能在原域名执行脚本后再冻结画面。静置时不遮住正文。
    const events = ["pointerdown", "keydown", "wheel", "pointermove"];
    function interact(event) {
      if (!event.isTrusted || (event.type === "pointermove" && !event.movementX && !event.movementY)) return;
      root.dataset.ggActive = "";
      for (const type of events) window.removeEventListener(type, interact, true);
    }
    for (const type of events) window.addEventListener(type, interact, { capture: true, passive: true });

    if (window.document$) window.document$.subscribe(mountLiveEmbeds);
    else mountLiveEmbeds();
}

var consent = __md_get("__consent")
if (consent && consent.custom) {
    // 参考来源
    // https://squidfunk.github.io/mkdocs-material/setup/ensuring-data-privacy/#custom-cookies
    // https://stackoverflow.com/questions/59729701/how-to-make-adsense-load-when-cookie-consent-given
    var src = "//pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4466761780007995";
    var newScript = document.createElement("script");
    newScript.type = "text/javascript";
    newScript.setAttribute("async", "true");
    newScript.setAttribute("src", src);
    document.body.appendChild(newScript);
}
