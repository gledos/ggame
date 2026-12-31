"""在本机 Chrome 检查自然宽度表格的滚动范围和两侧渐隐。"""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check_edges(box, fraction, position, hidden_edges):
    # 等滚动时间线采样后再读样式。每个移出视口的渐变都让遮罩多出一段宽度。
    box.evaluate("""async (el, fraction) => {
        el.scrollLeft = (el.scrollWidth - el.clientWidth) * fraction;
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""", fraction)
    expect(box).to_have_css("mask-position", position)
    style = box.evaluate("""el => {
        const css = getComputedStyle(el);
        const fade = css.getPropertyValue('--gg-table-fade');
        return [css.maskImage, css.maskSize, parseFloat(fade) *
            parseFloat(getComputedStyle(document.documentElement).fontSize)];
    }""")
    image, size, fade_px = style
    assert image.startswith("linear-gradient(") and fade_px > 0, style
    extra = hidden_edges * fade_px
    assert size == (f"calc(100% + {extra:g}px) 100%" if extra else "100% 100%"), style


def check(browser, base):
    page = browser.new_page(viewport={"width": 390, "height": 850}, reduced_motion="reduce")
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
    page.goto(base + "game/Minecraft.html#语言选项", wait_until="domcontentloaded")
    box = page.locator(".gg-table-natural .md-typeset__scrollwrap").filter(has_text="MC-127416")
    table = box.locator("table")
    expect(table).to_be_visible()
    box.evaluate("el => el.scrollIntoView({block: 'center'})")
    expect(box).to_have_css("overflow-x", "auto")
    width = table.evaluate("t => t.offsetWidth")
    assert box.evaluate("el => el.scrollWidth > el.clientWidth")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    check_edges(box, 0, "100% 50%", 1)
    check_edges(box, .5, "50% 50%", 0)
    check_edges(box, 1, "0% 50%", 1)
    assert box.evaluate("el => el.scrollLeft + el.clientWidth === el.scrollWidth")
    expect(table.locator("th").last).to_be_in_viewport(ratio=.99)

    page.set_viewport_size({"width": 1440, "height": 900})
    assert table.evaluate("t => t.offsetWidth") == width
    assert box.evaluate("el => el.scrollWidth === el.clientWidth")
    check_edges(box, 0, "50% 50%", 2)
    page.emulate_media(media="print")
    expect(box).to_have_css("mask-image", "none")
    page.close()


if __name__ == "__main__":
    server = Path(__file__).resolve().parents[2] / "scripts/serve-preview.py"
    url = subprocess.check_output([sys.executable, str(server), "--auto"], text=True).strip()
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        check(chrome, url)
        chrome.close()
    print("自然宽度表格的横向滚动和渐隐通过")
