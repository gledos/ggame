"""网页里的图有没有存下来：截存前先让图都加载出来，存完再找漏掉的。"""

from __future__ import annotations

import re
import urllib.parse

import lxml.html
import trafilatura

from judge import without_embeds
from metadata import decode_html

REAL = ("data-actualsrc", "data-original", "data-lazy-src", "data-src")  # 滚动到才加载的图，真正的网址写在这些属性里。先取网页上显示的，知乎的原图太大

# 换成真正的网址，再从头滚到尾，等图加载完（最多约十秒）。有的网页滚到底会不断加载新内容，所以只滚一开始的高度
LOAD = """(async () => {
  const wait = ms => new Promise(done => setTimeout(done, ms));
  for (const img of document.images) {
    img.loading = "eager";
    const real = %s.map(name => img.getAttribute(name)).find(link => /^(https?:)?\\/\\//.test(link || ""));
    if (real && (!img.currentSrc || img.currentSrc.startsWith("data:"))) { img.removeAttribute("srcset"); img.src = real; }
  }
  const height = document.documentElement.scrollHeight, step = Math.max(innerHeight, height / 25);
  for (let y = 0; y < height; y += step) { scrollTo(0, y); await wait(80); }
  scrollTo(0, 0);
  const loading = [...document.images].filter(img => !img.complete);
  await Promise.race([wait(8000), Promise.all(loading.map(img => new Promise(done => { img.onload = img.onerror = done; })))]);
  return true;
})()""" % list(REAL)


def size(img) -> tuple[int, int]:
    """图在版面上的宽和高，取写着的最大值。"""
    style = img.get("style") or ""
    def side(name: str) -> int:
        written = [img.get(name) or "", img.get("data-raw" + name) or "", *re.findall(rf"(?<![\w-]){name}:\s*([\d.]+)px", style)]
        return max((int(float(n)) for n in written if re.fullmatch(r"\d+(?:\.\d+)?", n)), default=0)
    return side("width"), side("height")


def kept(tree) -> int:
    """真的存下来的大图有几张。"""
    return sum(size(img)[0] >= 200 and size(img)[1] >= 80 and len(img.get("src") or "") > 5 for img in tree.xpath(".//img")) - missing(tree)


def missing(tree) -> int:
    """只剩占位符的大图有几张。占位符是很短的 data: 图，版面上的宽高却还在；小图标和统计用的点不算。"""
    count = 0
    for img in tree.xpath(".//img"):
        src = img.get("src") or ""
        if "--sf-img" in (img.get("style") or ""):  # SingleFile 把重复的图写进样式里，图还在
            continue
        width, height = size(img)
        count += (not src or src.startswith("data:") and len(src) < 400) and width >= 200 and height >= 80
    return count


def missing_in(body: bytes) -> int:
    html = decode_html(body)
    return missing(lxml.html.document_fromstring(html)) if "<img" in html.lower() else 0


def in_article(body: bytes, base: str) -> list[str]:
    """正文里的图的网址。"""
    html = decode_html(without_embeds(body))
    if "<img" not in html.lower():
        return []
    tree, found = lxml.html.document_fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", html)), []
    for img in tree.xpath("//img"):
        link = next((img.get(name) for name in (*REAL, "src") if (img.get(name) or "").strip()), "").strip()
        if link and not link.startswith("data:"):
            found.append(urllib.parse.urljoin(base, link))
            img.set("src", f"https://image.invalid/{len(found) - 1}.jpg")  # 识别库只认有扩展名的
    text = trafilatura.extract(lxml.html.tostring(tree, encoding="unicode"), include_images=True, favor_recall=True) or ""
    return list(dict.fromkeys(found[int(n)] for n in re.findall(r"https://image\.invalid/(\d+)\.jpg", text)))
