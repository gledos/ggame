// 只增强显式标记的数值滑块。音频的进度和缓冲由 audio.js 管理。
(() => {
  for (const row of document.querySelectorAll("[data-gg-slider]")) {
    const input = row.querySelector(':scope > input[type="range"]');
    if (!input) continue;
    const output = row.querySelector("output");
    const unit = row.dataset.ggSlider;
    const track = document.createElement("span");
    track.className = "gg-slider";
    track.innerHTML = '<span class="gg-slider__rest"></span><span class="gg-slider__done"></span>';
    input.replaceWith(track);
    track.append(input);

    function sync() {
      const min = Number(input.min || 0);
      const max = Number(input.max || 100);
      const at = max > min ? (input.valueAsNumber - min) / (max - min) : 0;
      track.style.setProperty("--at", at);
      const text = input.value + unit;
      if (output) output.value = text;
      if (unit) input.setAttribute("aria-valuetext", text);
    }
    input.addEventListener("input", sync);
    input.form?.addEventListener("reset", () => queueMicrotask(sync));
    sync();
  }
})();
