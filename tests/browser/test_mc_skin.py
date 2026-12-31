"""在本地构建页检查皮肤示例、标注和无 3D 库时的正面预览。"""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(browser, base, *, fallback):
    width = 390 if fallback else 1440
    page = browser.new_page(viewport={"width": width, "height": 920}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", errors.append)

    def intercept(route):
        url = route.request.url
        if not url.startswith(base) or (fallback and "/js/skinview3d-" in url):
            route.abort()
        else:
            route.continue_()

    page.route("**/*", intercept)
    page.goto(base + "game/Minecraft.html#skin-demo", wait_until="domcontentloaded")
    panel = page.locator("#skin-demo")
    panel.scroll_into_view_if_needed()
    expect(panel.locator("[data-case]")).to_have_text(["正常领口", "领口过低", "短裙"])
    expect(page.get_by_text("不能露出肚子和后背", exact=False).first).to_be_attached()
    if fallback:
        expect(panel.locator(".mc-angles")).to_have_text("正面预览")
        expect(panel.locator(".mc-fallback")).to_be_visible()
    else:
        expect(panel.locator(".mc-webgl[data-engine]")).to_be_visible()

    def verify(topic, skin, rows):
        expect(panel.locator('[data-case][aria-pressed=true]')).to_have_attribute("data-case", topic)
        expect(panel.locator('[data-skin][aria-pressed=true]')).to_have_attribute("data-skin", skin)
        expect(panel.locator(".mc-credit a")).to_have_attribute("href", "https://www.minecraftskins.net/" + skin)
        expect(panel.locator(".mc-zoom rect[fill=none]")).to_have_count(2 if rows else 0)
        if rows:
            expect(panel.locator(".mc-zoom text").last).to_have_text(str(rows))
        if not fallback:
            assert bool(panel.locator("polygon").get_attribute("points")) == bool(rows)
        assert panel.evaluate("el => el.scrollWidth <= el.clientWidth")

    compare = panel.locator(".mc-compare")
    verify("base", "autumnscarf", 1)
    compare.click()
    verify("neck", "bleu", 2)
    panel.locator('[data-skin="illaria"]').click()
    verify("base", "illaria", 1)
    panel.locator('[data-case="legs"]').click()
    verify("legs", "illaria", 5)
    compare.click()
    verify("legs", "illaria", 0)
    panel.locator('[data-skin="bleu"]').click()
    verify("legs", "bleu", 0)
    compare.click()
    verify("legs", "bleu", 5)
    if not fallback:
        panel.locator('[data-turn="180"]').click()
        expect(panel.locator("polygon")).to_have_attribute("points", "")
        panel.locator('[data-turn="0"]').click()
        verify("legs", "bleu", 5)
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    server = Path(__file__).resolve().parents[2] / "scripts/serve-preview.py"
    url = subprocess.check_output([sys.executable, str(server), "--auto"], text=True).strip()
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"])
        for fallback in (False, True):
            check(chrome, url, fallback=fallback)
            print("正面预览通过" if fallback else "3D 预览通过")
        chrome.close()
