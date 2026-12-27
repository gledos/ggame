"""构建后在本机 Chrome 回归换页。运行 uv run --with playwright python scripts/test_instant_navigation.py"""
import subprocess
import sys
from pathlib import Path


def main():
    from playwright.sync_api import expect, sync_playwright

    server = Path(__file__).with_name("serve-preview.py")
    base = subprocess.check_output([sys.executable, str(server), "--auto"], text=True).strip()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        errors = []
        page.on("pageerror", errors.append)

        # 等站点地图就绪，再从目录点进长表。整页重载会丢失原窗口上的标记。
        with page.expect_response("**/sitemap.xml") as sitemap:
            page.goto(base + "allowlist/游戏审批结果/index.html")
        sitemap.value.finished()
        page.evaluate("window.sameDocument = true")
        page.locator('article a[href*="2017-10~2017-12.html"]').first.click()
        expect(page.locator('article [id="2017年10月"]')).to_be_in_viewport()
        assert page.evaluate("window.sameDocument"), "长表链接触发了整页加载"
        page.go_back()
        expect(page.locator('article a[href*="2017-10~2017-12.html"]').first).to_be_visible()

        page.goto(base + "activities/灰度色调日.html")
        tip = page.locator(".md-tooltip2--active[role=dialog]")
        refs = page.locator("article a.footnote-ref:visible")
        refs.first.hover()
        expect(tip).to_be_visible()
        tip.locator("a:visible").first.hover()
        expect(tip).to_be_visible()
        page.mouse.move(0, 0)
        expect(tip).to_have_count(0)
        refs.nth(1).focus()
        expect(tip).to_be_visible()
        refs.nth(1).blur()
        expect(tip).to_have_count(0)
        page.locator("article a.headerlink[title]").first.hover()
        expect(page.locator(".md-tooltip2--active[role=tooltip]")).to_be_visible()
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
