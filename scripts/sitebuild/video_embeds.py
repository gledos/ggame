"""把点击后加载的视频排成卡片（构建后运行）。

条目里独占一段的 [![说明](封面)](https://www.youtube.com/watch?v=…){ .gg-video }（封面可以省略，写成
[说明](网址){ .gg-video }）只是一个普通链接。这里给它加上播放按钮、说明和「在 YouTube 打开」，
并按网址算出播放器地址写进 data-embed；js/video.js 在点击时才用它，页面里没有别的 YouTube 资源。
外框在构建时就排好，点击前后大小不变。没有脚本时，卡片仍是能打开的链接。

排在 Pagefind 之后，搜索摘要里不出现按钮的文字。订阅里仍是原来的链接。
写法不对（不是独占一段、认不出 YouTube 视频）时让构建失败，免得发布一个点不动的视频。
"""

import posixpath
import re
from collections.abc import Callable
from html import escape, unescape
from urllib.parse import parse_qs, quote, urlsplit

from .site import BuildError, Page, Site

AFTER = ("pagefind_index",)
GFW = "censorship/技术/GFW.html"  # 连不上时的提示链接到这个条目
LINK = r'<a\b(?=[^>]*\sclass="(?:[^"]*\s)?gg-video(?:\s[^"]*)?")[^>]*>'
ANY = re.compile(LINK)
VIDEO = re.compile(rf"<p>\s*({LINK})((?:(?!</a>|</p>).)*)</a>\s*</p>", re.S)
PLAY = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M8 5.14v14l11-7z"/></svg>'
OPEN = ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M14 3v2h3.59l-9.83 9.83 1.41 1.41L19 6.41V10h2V3m-2 16H5V5h7V3H5'
        'a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7h-2z"/></svg>')


def seconds(value: str) -> int:
    """65、65s、1m5s、1h2m3s → 秒数；认不出的当作 0。"""
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?", value)
    return sum(int(n or 0) * unit for n, unit in zip(m.groups(), (3600, 60, 1))) if m else 0


def embed(href: str) -> str | None:
    """YouTube 网址 → youtube-nocookie.com 的播放器地址。"""
    url = urlsplit(href)
    host = (url.hostname or "").removeprefix("www.").removeprefix("m.")
    query = parse_qs(url.query)
    if host == "youtu.be":
        video = url.path.strip("/")
    elif host in ("youtube.com", "youtube-nocookie.com"):
        m = re.fullmatch(r"/(?:embed|shorts|live|v)/([^/]+)/?", url.path)
        video = m[1] if m else query.get("v", [""])[0] if url.path == "/watch" else ""
    else:
        return None
    if not re.fullmatch(r"[\w-]{11}", video, re.A):
        return None
    start = seconds((query.get("t") or query.get("start") or parse_qs(url.fragment).get("t") or ["0"])[0])
    return f"https://www.youtube-nocookie.com/embed/{video}" + (f"?start={start}" if start else "")


def card(match: re.Match, gfw: str) -> str:
    link, inner = match.groups()
    href = re.search(r'\shref="([^"]*)"', link)[1]
    player = embed(unescape(href))
    if not player:
        raise ValueError(f"认不出 YouTube 视频：{unescape(href)}")
    img = re.search(r"<img\b[^>]*>", inner)
    alt = re.search(r'\salt="([^"]*)"', img[0]) if img else None
    title = (alt[1] if alt else "") if img else re.sub(r"<[^>]+>", "", inner)
    title = escape(unescape(title).strip()) or "YouTube 视频"
    link = f'{link[:-1]} data-embed="{escape(player)}" data-gfw="{gfw}" aria-label="播放视频：{title}">'
    return (f'<div class="gg-video-row"><div class="gg-video-card"><div class="gg-video__frame">'
            f'{link}{img[0] if img else ""}<span class="gg-video__play">{PLAY}</span></a></div>'
            f'<div class="gg-video__info"><p class="gg-video__title">{title}</p>'
            f'<a class="gg-text-btn gg-video__open" href="{href}">{OPEN}在 YouTube 打开</a></div></div></div>')


def embed_pages(site: Site, what: str, count: Callable[[str], int], convert: Callable[[Page], tuple[str, int]], rule: str) -> str:
    """逐页把条目里的写法换成排好的组件，audio_embeds.py 也用它。count 数出一页里有几处，convert 返回改好的 HTML 和改了几处。
    写法不对（convert 抛出 ValueError，或有几处没认出来）时列出页面，让构建失败。"""
    pages = done = 0
    wrong = []
    for page in site:
        total = count(page.html)
        if not total:
            continue
        try:
            html, n = convert(page)
        except ValueError as error:
            wrong.append(f"{page.path}：{error}")
            continue
        if n != total:
            wrong.append(f"{page.path}：有 {total - n} 处{what}没认出来，{rule}")
            continue
        page.html = html
        pages += 1
        done += n
    if wrong:
        raise BuildError(f"写法见 docs/mkdocs/图片和媒体.md「{what}」\n" + "\n".join(wrong))
    return f"{pages} 页，{done} 处{what}"


def run(site):
    if GFW not in site.pages:
        raise BuildError(f"找不到 {GFW}，条目改名后要一起改 scripts/sitebuild/video_embeds.py")

    def convert(page: Page) -> tuple[str, int]:
        gfw = quote(posixpath.relpath(GFW, posixpath.dirname(page.path) or "."))
        return VIDEO.subn(lambda m: card(m, gfw), page.html)

    return embed_pages(site, "视频", lambda html: len(ANY.findall(html)), convert, ".gg-video 要独占一段")
