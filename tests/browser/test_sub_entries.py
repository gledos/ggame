"""子条目卡片（{{ sub_entries }}）绕开信息框的排版：各种宽度下不压到信息框、不横向溢出，信息框只挡住一点时整节下移。"""
import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[2] / "site"

MEASURE = """() => {
  const info = document.querySelector("article details.inline.end").getBoundingClientRect();
  const cards = [...document.querySelectorAll(".gg-sub-entries .blog-post")].map(card => card.getBoundingClientRect());
  const column = document.querySelector("article > h2").getBoundingClientRect();
  const hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  const rows = {};
  for (const card of cards) (rows[Math.round(card.top)] ||= []).push(Math.round(card.height));
  return {
    count: cards.length,
    overlap: cards.filter(card => hit(card, info)).length,
    beside: cards.filter(card => card.top < info.bottom).length,
    outside: cards.filter(card => card.right > innerWidth).length,
    narrowest: Math.round(Math.min(...cards.map(card => card.width))),
    page: document.documentElement.scrollWidth - innerWidth,
    uneven: Object.values(rows).filter(row => new Set(row).size > 1).length,
    gap: Math.round(cards[0].top - document.getElementById("子条目").getBoundingClientRect().bottom),
    // 信息框（连同下外边距）挡住最后一行单张卡片多少，占卡片高度的几成。不到一半的应该已经下移让开
    blocked: (() => {
      const edge = info.bottom + parseFloat(getComputedStyle(document.querySelector("article details.inline.end")).marginBottom);
      const beside = cards.filter(card => card.top < edge - 1);
      const last = beside[beside.length - 1];
      return last && beside.length < cards.length ? (edge - last.top) / last.height : 1;
    })(),
    rows: Object.values(rows).map(row => row.length).join("+"),
  };
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=SITE))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as play:
    browser = play.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    page.goto(f"http://127.0.0.1:{server.server_port}/company/Apple/index.html", wait_until="domcontentloaded")
    page.wait_for_selector(".gg-sub-entries")
    for width in (360, 390, 700, *range(720, 1600, 40), 1920):
        page.set_viewport_size({"width": width, "height": 900})
        page.wait_for_timeout(120)
        found = page.evaluate(MEASURE)
        print(width, found)
        assert found["count"] >= 5 and not (found["overlap"] or found["outside"] or found["uneven"]) and found["page"] <= 0, width
        if width >= 720:
            assert found["blocked"] > .49, f"{width}：只差一点就能排两张，却没有下移"
        assert found["gap"] < 60, f"{width}：标题下面空了一块"
        assert found["narrowest"] >= 200, f"{width}：卡片被压窄了"
        if width < 720:
            assert set(found["rows"].split("+")) == {"1"}, f"{width}：手机上应该一行一张"
    browser.close()
print("通过")
