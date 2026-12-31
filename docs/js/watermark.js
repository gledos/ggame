// 图案只取决于条目。固定示例值不随访问者变化。
(() => {
  const root = document.querySelector("[data-watermark]");
  if (!root || root.dataset.ready) return;
  root.dataset.ready = "true";
  const kind = root.dataset.watermark;
  const id = "0123456789abcdef0123456789abcdef";
  const examples = {
    zhihu: [id, "1662249600"],
    douban: ["uid: anonymous   tid: 042857", "time: 2022-02-17 16:26:10.856879"],
    jandan: ["4271680"],
    qq: ["hiraishinNoJutsuShiki"],
    didi: [id],
    flyme: []
  };

  function pattern(lines, width, height, offset) {
    const text = lines.map((line, i) =>
      `<text x="50%" y="${offset + 18 * i}">${line}</text>`).join("");
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" font-family="monospace" font-size="14" text-anchor="middle">${text}</svg>`;
    return `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
  }

  const layer = document.createElement("div");
  layer.className = "gg-wm-print";
  layer.setAttribute("aria-hidden", "true");
  if (kind !== "all") {
    if (!Object.hasOwn(examples, kind)) return;
    if (kind === "flyme") layer.classList.add("gg-wm-qr");
    else layer.style.backgroundImage = pattern(examples[kind], 336, 75, 24);
    const link = root.previousElementSibling;
    if (link?.matches("a")) {
      const demo = document.createElement("a");
      demo.href = link.href.split("#")[0] + "#实例";
      demo.textContent = "查看实例";
      root.append("本页也有模拟水印。", demo);
    }
    root.closest("article").append(layer);
    return;
  }

  root.querySelector("p").remove();
  root.querySelector("[hidden]").hidden = false;
  const pane = root.querySelector(".gg-wm-window");
  const gain = root.querySelector("input[type=range]");
  layer.classList.add("gg-wm-qr");
  layer.style.setProperty("--wm-text", pattern(["ggame", "755739"], 240, 168, 135));
  root.closest("article").append(layer);
  pane.append(layer.cloneNode());
  function magnify() {
    pane.style.setProperty("--gain", gain.value / gain.max);
  }
  gain.addEventListener("input", magnify);
  magnify();
})();
