// 一次只接一张，等待队列留在页面，方便换页取消和灯箱插队。
let decoder;
self.onmessage = async ({ data: { base, url } }) => {
  try {
    if (!decoder) {
      const mod = await import(base + "jxl-polyfill.js");
      await mod.initWasm(base + "jxl_wasm_bg.wasm");
      decoder = mod.decodeJxlFromUrl;
    }
    self.postMessage({ blob: await decoder(url) });
  } catch (error) {
    self.postMessage({ error: String(error), unavailable: !decoder });
  }
};
