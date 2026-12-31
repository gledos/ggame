"""用本机 Chrome 的虚拟时钟检查 Minecraft 告示牌动画。"""

import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(browser, base, width):
    reduced = width == 390
    page = browser.new_page(viewport={"width": width, "height": 900},
                            reduced_motion="reduce" if reduced else "no-preference",
                            color_scheme="dark" if reduced else "light")
    errors = []
    page.on("pageerror", errors.append)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
    # 只记录示例自身的字幕和清屏次数，不向发布脚本加测试接口。
    page.add_init_script("""
        window.frames = 0;
        window.captions = [];
        const proto = CanvasRenderingContext2D.prototype;
        const clear = proto.clearRect, text = proto.fillText;
        proto.clearRect = function (...args) {
            if (this.canvas.parentElement?.id === 'sign-demo') {
                window.frames++;
                window.captions = [];
            }
            return clear.apply(this, args);
        };
        proto.fillText = function (value, ...args) {
            if (this.canvas.parentElement?.id === 'sign-demo') window.captions.push(value);
            return text.call(this, value, ...args);
        };
    """)
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    page.clock.install(time=now)
    page.clock.pause_at(now + timedelta(seconds=1))
    page.goto(base + "game/Minecraft.html#sign-demo", wait_until="domcontentloaded")
    panel = page.locator("#sign-demo")
    canvas = panel.locator("canvas")
    button = panel.locator("button")
    expect(canvas).to_be_visible()
    expect(page.locator("body")).to_have_attribute("data-md-color-scheme", "slate" if reduced else "default")
    panel.evaluate("el => el.scrollIntoView({block:'center', behavior:'instant'})")
    page.wait_for_function("window.frames > 0", polling=50)
    assert panel.evaluate("el => el.scrollWidth <= el.clientWidth && el.clientWidth <= innerWidth")
    if reduced:
        expect(button).to_have_attribute("aria-label", "重播告示牌演示")
        assert not page.evaluate("window.captions")
        button.evaluate("b => b.click()")
    expect(button).to_have_attribute("aria-label", "暂停告示牌演示")
    page.clock.run_for(64)
    page.clock.fast_forward(900)
    assert "输入「草方块」" in page.evaluate("window.captions")
    button.evaluate("b => b.click()")
    expect(button).to_have_attribute("aria-label", "继续播放告示牌演示")
    frozen = canvas.evaluate("c => c.toDataURL()")
    page.clock.fast_forward(600)
    assert frozen == canvas.evaluate("c => c.toDataURL()")
    button.evaluate("b => b.click()")
    page.clock.run_for(32)
    page.clock.fast_forward(1200)
    assert "换成 7 px 的寒蝉点阵体" in page.evaluate("window.captions")
    before = page.evaluate("window.frames")
    page.clock.run_for(180)
    assert page.evaluate("window.frames") == before
    # 以播放时间取样，暂停时间不计入。虚拟时钟在首帧和恢复时各留一帧。
    position = 900 + 1200 + 180 + 64
    for at, caption in [(3600, "拆成 8 行像素"), (4600, "每 2 × 2 个像素分成一组"),
                        (6400, "U+2599"), (8000, "换成四行块元素")]:
        page.clock.fast_forward(at - position)
        position = at
        assert caption in page.evaluate("window.captions"), caption
    page.clock.fast_forward(10400 - position)
    expect(button).to_have_attribute("aria-label", "暂停告示牌演示")
    page.clock.fast_forward(200)
    expect(button).to_have_attribute("aria-label", "重播告示牌演示")

    # 逐行读取两块牌上的 20 个点，检查分牌、空白和横竖笔画。
    rows = canvas.evaluate("""c => [178,462].map(center => Array.from({length:8}, (_,y) =>
        Array.from({length:20}, (_,x) => {
            const [r,g,b,a] = c.getContext('2d').getImageData(
                (center-114+12*x)*c.width/640, (72+12*y)*c.height/360, 1, 1).data;
            return a === 255 && Math.max(r,g,b) < 50 ? '1' : '0';
        }).join('')))""")
    assert rows[0] == [f"{n:016b}0000" for n in
                       (0x2810, 0xfefe, 0x4420, 0x7c3c, 0x1024, 0xfe44, 0x108c, 0)]
    assert rows[1] == [f"{n:08b}" + "0"*12 for n in (0x48, 0x5e, 0xea, 0x4a, 0x7e, 0xc8, 0x16, 0)]
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    server = Path(__file__).resolve().parents[2] / "scripts/serve-preview.py"
    url = subprocess.check_output([sys.executable, str(server), "--auto"], text=True).strip()
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        for width in (1440, 390):
            check(chrome, url, width)
            print(f"告示牌演示通过，视口宽 {width}px")
        chrome.close()
