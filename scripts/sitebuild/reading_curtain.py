"""最后加密排版完毕的正文和两侧目录。公开页面只留下近似字宽的占位稿。"""
from base64 import b64encode
import hashlib
import json
import re
import secrets
import unicodedata

from bs4 import BeautifulSoup, Comment
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .site import BuildError

AFTER = ("asset_versions", "feed_fulltext")
START = "<!--gg-reading-start-->"
END = "<!--gg-reading-end-->"
ROUNDS = 600_000


def filler(char):
    if char.isspace() or char in "，。！？、；：（）《》「」":
        return char
    if unicodedata.east_asian_width(char) in ("F", "W"):
        return "口"
    if char in "ilI.,:;'!|":
        return "i"
    if char in "MWmw":
        return "m"
    return "0" if char.isdigit() else "x"


def placeholder(html):
    soup = BeautifulSoup(html, "html.parser")
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()
    for tag in soup.select("script, style, iframe, audio, video, source, template, noscript"):
        tag.decompose()
    for tag in soup.find_all(True):
        # 只保留排版和选项卡需要的属性，图片保留宽高，不发起原图请求。
        for attr in list(tag.attrs):
            if attr in ("class", "width", "height", "align", "open", "colspan", "rowspan", "data-tabs"):
                continue
            if attr == "style" and re.fullmatch(r"--w:\d+;--r:\d+\.\d+", tag[attr]):
                continue
            if attr in ("id", "name", "for", "checked", "type") and tag.name in ("input", "label"):
                continue
            del tag[attr]
        if tag.name == "img":
            tag["alt"] = ""
            tag["src"] = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'/%3E"
    for node in list(soup.find_all(string=True)):
        classes = node.parent.get("class", [])
        if not node.strip() or "footnote-ref" in classes or "footnote-backref" in classes:
            continue
        ink = soup.new_tag("span", attrs={"class": "gg-ink"})
        ink.string = "".join(map(filler, node))
        node.replace_with(ink)
    return str(soup)


def extract_toc(html):
    """只替换目录的原文，避免重新序列化整个网页改动主题脚本和其它标记。"""
    soup = BeautifulSoup(html, "html.parser")
    # 目录可能嵌在主导航内，只取包住目录列表的最近一层 nav。
    navs = soup.select("nav.md-nav--secondary, nav:has(> [data-md-component=toc])")
    for node in soup.select("[data-md-component=toc]"):
        if node.find_parent("nav") not in navs:
            raise BuildError("目录结构变化，不能完整加密")
    offsets = [0] + [m.end() for m in re.finditer("\n", html)]
    toc = []
    for nav in reversed(navs):
        start = offsets[nav.sourceline - 1] + nav.sourcepos
        end = html.find("</nav>", start)
        if end == -1 or nav.find("nav"):
            raise BuildError("目录边界异常")
        end += len("</nav>")
        toc.append(html[start:end])
        html = html[:start] + '<nav data-reading-toc hidden></nav>' + html[end:]
    return html, toc[::-1]


def seal(html, password):
    before, start, rest = html.partition(START)
    body, end, after = rest.partition(END)
    if not start or not end or not body or html.count('data-sealed=""') != 1 or START in rest or END in after:
        raise BuildError("阅读黑幕的正文边界或密文位置异常")
    before, toc = extract_toc(before)
    payload = json.dumps({"body": body, "toc": toc}, ensure_ascii=False).encode()
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ROUNDS, dklen=32)
    data = b64encode(salt + nonce + AESGCM(key).encrypt(nonce, payload, None)).decode()
    return before.replace('data-sealed=""', f'data-sealed="{data}"') + placeholder(body) + after


def run(site):
    count = 0
    for page in site:
        if page.reading_password:
            page.html = seal(page.html, page.reading_password)
            count += 1
    return f"{count} 页"
