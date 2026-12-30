"""浏览器端验证构建密文、错误口令、取消、解锁和刷新。"""
from pathlib import Path
import json
import subprocess
import sys

from urllib.parse import quote

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "extensions"))
from wiki_content import DOCS, read_meta


def check(browser, base, path, password, width):
    page = browser.new_page(viewport={"width": width, "height": 900})
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
    errors = []
    page.on("pageerror", errors.append)
    page.goto(base + quote(path))
    mask = page.locator(".gg-masked")
    field = page.locator("#gg-reading-password")
    expected = page.locator("[data-reading-toc]").count()
    if mask.locator(".footnote").count():
        expect(mask.locator(".footnote")).to_be_visible()
    mask.press("Enter")
    field.fill(password + "x")
    field.press("Enter")
    expect(page.locator("#gg-reading-error")).not_to_be_empty()
    field.press("Escape")
    mask.click()
    field.fill(password)
    field.press("Enter")
    expect(mask).to_have_count(0)
    expect(page.locator(".md-nav--secondary")).to_have_count(expected)
    expect(page.locator(".gg-ink")).to_have_count(0)
    page.reload()
    expect(mask).to_be_visible()
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    base = subprocess.check_output([sys.executable, ROOT / "scripts/serve-preview.py", "--auto"], text=True).strip()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for url in json.loads((ROOT / "site/no-crawl.json").read_text(encoding="utf-8")):
            path = url.lstrip("/")
            meta = read_meta((DOCS / path).with_suffix(".md"))
            if meta.get("reading_password"):
                for width in (1440, 390):
                    check(browser, base, path, meta["reading_password"], width)
        browser.close()
