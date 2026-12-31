"""使用真实条目、内嵌像素画和最小滑块替身，离线检查灯箱引导及降级。"""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

SLIDER = """
customElements.define('img-comparison-slider',class extends HTMLElement{
    value=50;
    connectedCallback(){this.classList.add('rendered')}
    slide(delta){
        this.value=Math.max(0,Math.min(100,this.value+delta))
        this.dispatchEvent(new Event('slide'))
    }
})
"""


def scenario(browser, base, mode):
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, reduced_motion="reduce"
    )
    errors = []
    page.on("pageerror", errors.append)
    requests = []

    def intercept(route):
        url = route.request.url
        if "/img-comparison-slider@" in url:
            route.fulfill(content_type="text/javascript", body=SLIDER)
        elif not url.startswith(base):
            route.abort()
        else:
            if "/compare/" in url:
                requests.append(url)
                if (
                    mode == "js"
                    and ".wasm?" in url
                    or mode == "scalar"
                    and "simd.wasm?" in url
                ):
                    route.fulfill(status=404)
                    return
            route.continue_()

    page.context.route("**/*", intercept)
    if mode == "blocked":
        page.add_init_script("""const Native=Worker;window.Worker=class extends Native{
          constructor(url,...args){if(String(url).includes('image-align.js'))throw Error('blocked');super(url,...args)}
        }""")
    page.goto(base + "game/元气骑士.html", wait_until="domcontentloaded")
    first = page.locator('article img[alt="alchemist_4_4"]').first
    if mode == "manual":
        first.evaluate("img=>img.dataset.ggRegions='[[0.1,0.2,0.3,0.5]]'")
    first.click()
    slider = page.locator("#ggv[open] img-comparison-slider.rendered")
    expect(slider).to_be_visible()
    hint = page.locator('#ggv [data-k="hint"]')
    if mode == "blocked":
        slider.evaluate("s=>s.slide(10)")
        expect(slider).to_have_js_property("value", 60)
        expect(hint).to_be_hidden()
    else:
        expect(hint).to_be_visible()
        assert all("?v=" in url for url in requests)
        assert any("simd.wasm?" in url for url in requests)
        assert any("scalar.wasm?" in url for url in requests) == (
            mode in ("scalar", "js")
        )
        if mode == "js":
            expect(page.locator("#ggv span.spot").first).to_be_visible()
        else:
            glow = page.locator("#ggv canvas.glow")
            expect(glow).to_have_count(2)
            expect(glow.first).to_have_css("background-color", "rgba(0, 0, 0, 0)")
            assert glow.first.evaluate(
                "c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(x=>x)"
            )
        if mode == "manual":
            expect(slider).to_have_js_property("value", 20)
            slider.evaluate("s=>s.slide(95-s.value)")
            expect(page.locator("#ggv .spot.on")).to_have_count(0)
            expect(page.locator("#ggv .spot.on")).to_have_count(2, timeout=4000)
            banner = page.locator("#ggv .note.md-dialog--active")
            marks = page.locator("#ggv .spot.on")
            expect(hint).to_have_attribute("aria-pressed", "true")
            for motion, text, animation in (
                ("reduce", "变化提示已开启（已减少动效）", "none"),
                ("no-preference", "变化提示已开启（呼吸高亮）", "ggv-spot"),
            ):
                page.emulate_media(reduced_motion=motion)
                hint.click()
                expect(hint).to_have_attribute("aria-pressed", "false")
                expect(banner).to_have_text("变化提示已关闭")
                expect(marks).to_have_count(0)
                if motion == "reduce":
                    expect(banner).to_have_count(0, timeout=5500)
                    expect(marks).to_have_count(0)
                hint.click()
                expect(hint).to_have_attribute("aria-pressed", "true")
                expect(banner).to_have_text(text)
                expect(marks).to_have_count(2)
                expect(marks.first).to_have_css("animation-name", animation)
                if motion == "no-preference":
                    expect(marks.first).to_have_css("animation-iteration-count", "2")
            page.get_by_role("button", name="并排", exact=True).click()
            expect(page.locator("#ggv .spot")).to_have_count(0)
    page.keyboard.press("Escape")
    expect(page.locator("#ggv[open]")).to_have_count(0)
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    server = Path(__file__).resolve().parents[2] / "scripts/serve-preview.py"
    url = subprocess.check_output(
        [sys.executable, str(server), "--auto"], text=True
    ).strip()
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        for case in ("simd", "scalar", "js", "manual", "blocked"):
            scenario(chrome, url, case)
            print(case, "通过", flush=True)
        chrome.close()
