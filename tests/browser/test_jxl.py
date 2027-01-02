"""JPEG XL 回退的调度。只用本地预览，模拟慢图和解码结果。"""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

# 保留真实的模块 Worker 和页面调度。最后一张图永不返回，以便在换页时检查取消。
DECODER = """
export async function initWasm() {}
export async function decodeJxlFromUrl(url) {
  if (url.endsWith("/uncensored-library.jxl")) return new Promise(() => {});
  const canvas = new OffscreenCanvas(12, 18);
  canvas.getContext("2d").fillRect(0, 0, 12, 18);
  return canvas.convertToBlob();
}
"""


def main():
    server = Path(__file__).resolve().parents[2] / "scripts/serve-preview.py"
    base = subprocess.check_output([sys.executable, str(server), "--auto"], text=True).strip()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors = []
        page.on("pageerror", errors.append)

        def intercept(route):
            url = route.request.url
            if url.startswith(base):
                route.continue_()
            elif url.endswith("/jxl-polyfill.js"):
                route.fulfill(content_type="text/javascript", body=DECODER, headers={"Access-Control-Allow-Origin": "*"})
            else:
                route.abort()

        page.context.route("**/*", intercept)
        page.add_init_script("""
          // 即使测试浏览器支持原生 JXL，也让探针走失败分支。
          const src = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src");
          Object.defineProperty(HTMLImageElement.prototype, "src", {...src, set(url) {
            src.set.call(this, String(url).startsWith("data:image/jxl") ? "data:," : url);
          }});
          window.calls = [];
          window.stopped = 0;
          const send = Worker.prototype.postMessage, stop = Worker.prototype.terminate;
          Worker.prototype.postMessage = function(job, ...rest) {
            if (job.url) calls.push(job.url.split("/").pop());
            send.call(this, job, ...rest);
          };
          Worker.prototype.terminate = function() { stopped++; stop.call(this); };
        """)
        with page.expect_response("**/sitemap.xml") as sitemap:
            page.goto(base + "game/index.html")
        sitemap.value.finished()
        page.evaluate("""() => {
          const a = document.createElement("a");
          a.href = "/game/Minecraft.html";
          document.body.append(a);
          a.click();
        }""")
        ready = """selector => [...document.querySelectorAll(selector)].some(i =>
          i.src.startsWith("blob:") && i.naturalWidth === 12)"""
        cover = 'article a[href$="/java-pc.jxl"] img'
        page.wait_for_function(ready, arg=cover)
        assert page.evaluate('calls[0] === "java-pc.jxl" && !calls.includes("bedrock.jxl")')
        page.locator('label[for="__tabbed_1_2"]').hover()
        page.wait_for_function(ready, arg='article a[href$="/bedrock.jxl"] img')
        page.locator(cover).click()
        page.wait_for_function(ready, arg="dialog[open] figure img")
        page.keyboard.press("ArrowRight")
        page.wait_for_function('calls.includes("live-2020-map.jxl")')
        page.keyboard.press("Escape")
        page.wait_for_selector("dialog[open]", state="detached")
        page.locator('article a[href$="/uncensored-library.jxl"]').evaluate("a => a.scrollIntoView({behavior:'instant'})")
        page.wait_for_function('calls.includes("uncensored-library.jxl")')
        page.evaluate("history.back()")
        page.wait_for_function("stopped === 1 && location.pathname.endsWith('/game/index.html')")
        # 封面节点先出现，主题随后才恢复历史滚动位置。等换页完成再滚到封面。
        page.evaluate("""() => {
          window.forwardReady = false;
          const sub = document$.subscribe(() => {
            if (!location.pathname.endsWith('/game/Minecraft.html')) return;
            sub.unsubscribe();
            requestAnimationFrame(() => { window.forwardReady = true; });
          });
          history.forward();
        }""")
        page.wait_for_function("window.forwardReady")
        page.locator(cover).evaluate("i => i.scrollIntoView({behavior:'instant'})")
        page.wait_for_function(ready, arg=cover)
        assert page.evaluate('calls.filter(url => url === "java-pc.jxl").length === 1'), "后退再前进重复转码"
        # 来源编号是一条普通锚点链接。只跳一次，且能从脚注返回原图。
        page.locator(cover).click()
        before = page.evaluate("history.length")
        page.locator("dialog[open] .gg-lightbox-note").first.click()
        expect(page.locator("dialog[open]")).to_have_count(0)
        expect(page.locator('li[id="fn:covers"]:target')).to_be_in_viewport()
        assert page.evaluate("history.length") == before + 1
        page.locator('li:target a.footnote-backref').first.click()
        expect(page.locator('img[id="fnref:covers"]:target')).to_be_in_viewport()
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
