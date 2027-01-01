"""子条目卡片（{{ sub_entries }}）绕开信息框的排版，逐页量各种宽度：
不压到信息框、不横向溢出、同一行一样高，信息框只挡住一点时整节下移（js/sidebar-wrap.js 的 shiftCards）。"""
import functools
import http.server
import re
import threading
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PAGES = sorted(path.parent.relative_to(ROOT / "docs").as_posix() for path in (ROOT / "docs").rglob("index.md")
               if re.search(r"^\{\{ sub_entries ", path.read_text(encoding="utf-8"), re.M))
WIDTHS = (360, 390, 700, *range(720, 1600, 40), 1920)

MEASURE = """() => {
  const list = document.querySelector(".gg-sub-entries");
  const sidebar = [...document.querySelectorAll("article .inline.end")]
    .find(box => box.compareDocumentPosition(list) & Node.DOCUMENT_POSITION_FOLLOWING);
  const info = sidebar?.getBoundingClientRect();
  const cards = [...list.children].map(card => card.getBoundingClientRect());
  const hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  const rows = {};
  for (const card of cards) (rows[Math.round(card.top)] ||= []).push(Math.round(card.height));
  // 信息框（连同下外边距）挡住最后一行单张卡片多少，占卡片高度的几成。不到一半的应该已经下移让开
  let blocked = 1;
  if (sidebar && getComputedStyle(sidebar).float !== "none") {
    const edge = info.bottom + parseFloat(getComputedStyle(sidebar).marginBottom);
    const beside = cards.filter(card => card.top < edge - 1);
    if (beside.length && beside.length < cards.length) blocked = (edge - beside.at(-1).top) / beside.at(-1).height;
  }
  return {
    blocked,
    overlap: info ? cards.filter(card => hit(card, info)).length : 0,
    outside: cards.filter(card => card.right > innerWidth).length,
    page: Math.max(0, document.documentElement.scrollWidth - innerWidth),
    narrowest: Math.round(Math.min(...cards.map(card => card.width))),
    uneven: Object.values(rows).filter(row => new Set(row).size > 1).length,
    clipped: [...list.querySelectorAll("p")].filter(text => text.scrollHeight > text.clientHeight + 1).length,
    gap: Math.round(cards[0].top - list.previousElementSibling.getBoundingClientRect().bottom),
    rows: Object.values(rows).map(row => row.length),
    shift: parseFloat(list.previousElementSibling.style.marginTop) || 0,
  };
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(found, width):
    for name in ("overlap", "outside", "page", "uneven", "clipped"):
        assert not found[name], name
    assert found["narrowest"] >= 200, "卡片被压窄了"
    assert found["gap"] < 60, "标题下面空了一块"
    assert found["blocked"] > .49, "只差一点就能排两张，却没有下移"
    if width < 720:
        assert set(found["rows"]) == {1}, "手机上应该一行一张"


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT / "site"))
threading.Thread(target=server.serve_forever, daemon=True).start()
failed = 0
with sync_playwright() as play:
    browser = play.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    page.route(lambda url: "127.0.0.1" not in url, lambda route: route.abort())  # 排版不靠图片内容，不联网
    for name in PAGES:
        page.set_viewport_size({"width": WIDTHS[0], "height": 900})
        page.goto(f"http://127.0.0.1:{server.server_port}/{quote(name)}/index.html", wait_until="load")
        shifts = []
        for width in WIDTHS:
            page.set_viewport_size({"width": width, "height": 900})
            page.wait_for_timeout(80)
            for state in ("展开", "收起") if width in (960, 1280) else ("展开",):
                if state == "收起":
                    page.evaluate("document.querySelector('article details.inline.end')?.removeAttribute('open')")
                    page.wait_for_timeout(80)
                found = page.evaluate(MEASURE)
                if found["shift"]:
                    shifts.append(width)
                try:
                    check(found, width)
                except AssertionError as error:
                    failed += 1
                    print(f"✗ {name} {width} 信息框{state}：{error}　{found}")
            page.evaluate("document.querySelector('article details.inline.end')?.setAttribute('open', '')")
        print(f"{name}：{len(WIDTHS)} 种宽度，下移 {shifts}")
    browser.close()
if failed:
    raise SystemExit(f"{failed} 处不对")
print("通过")
