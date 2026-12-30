"""把音频排成播放器（构建后运行）。

条目里写的是一个 <div class="gg-audio" markdown>，里面只有普通的 Markdown（写法见 docs/mkdocs/图片和媒体.md「音频」）：
封面图片（可省略）、一行粗体标题、一行来源、几个文件链接，后面的全是节目介绍（可省略）。订阅、Markdown 导出里就是这些内容。

这里按扩展名认出链接：
- 写着时长和大小的那个音频是供下载的原件；其它音频给播放器用，Opus 排在前面，浏览器不支持时用下一个。只有一个音频时两用。
- .vtt、.lrc 是转录稿或歌词，按钮上的字就是链接文字，链接的标题（引号里的字）是稿子的说明。

介绍里方括号括起来的时间（[1:00:38]）变成能点的跳转；写在列表项开头的同时是章节，进度条上的缺口、当前章节名都从这里来。
介绍收起时用 hidden="until-found"，浏览器的页内查找仍能找到里面的字。

按钮、介绍都在构建时写进 HTML，页面打开时不会跳动；js/audio.js 只管点击，点播放之前不下载音频。
每个播放器里都放着浏览器自带的 <audio controls>：没有脚本、存档回放、或脚本 4 秒还没接手时，由 css/media.css 换成它。

排在 Pagefind 之后，理由和 video_embeds.py 一样。写法不对时让构建失败。
"""

import re
from html import escape, unescape
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from .video_embeds import PLAY, embed_pages

AFTER = ("pagefind_index",)
START = '<div class="gg-audio">'
BLOCK = re.compile(re.escape(START) + r"((?:(?!</?div\b).)*)</div>", re.S)  # 里面不能再有 <div>
ANY = re.compile(r'<div\b[^>]*\bclass="[^"]*\bgg-audio\b')
LINK = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.S)
TIME = r"(?:\d+:)?\d{1,2}:\d{2}"
MARK = re.compile(rf"\[({TIME})\]")
# 章节：列表项开头的 [时间] 和后面的标题；标题后面的脚注、链接留在外面
CHAPTER = re.compile(rf"<li>(\s*(?:<p>)?)\s*\[({TIME})\]\s*((?:(?!</?(?:a|sup|p|li|ul|ol|br)\b).)+)", re.S)
ORIGINAL = re.compile(rf"(?<![\d:])({TIME})(?![\d:]).*?\d\s*[KMG]B")  # 1:09:21，101.3 MB
# 播放器会照 type 挑能播的，所以要写明编码；Opus 在前
AUDIO = {".webm": "audio/webm; codecs=opus", ".opus": "audio/ogg; codecs=opus", ".ogg": "audio/ogg", ".m4a": "audio/mp4; codecs=mp4a.40.2",
         ".mp3": "audio/mpeg", ".flac": "audio/flac", ".wav": "audio/wav"}
MEDIA = "https://media.gledos.science/ggame/"
SCRIPT = (".vtt", ".lrc")


def icon(path: str) -> str:
    return f'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{path}"/></svg>'


# Material Design Icons：pause、rewind-15、fast-forward-30、volume-high、volume-off、link-variant、download、crosshairs-gps
PAUSE = icon("M14 19h4V5h-4M6 19h4V5H6z")
BACK = icon("M12.5 3c4.65 0 8.58 3.03 9.97 7.22L20.1 11c-1.05-3.19-4.06-5.5-7.6-5.5-1.96 0-3.73.72-5.12 1.88L10 10H3V3l2.6 2.6C7.45 4 9.85 3 12.5 3M10 12v10H8v-8H6v-2zm2 0h6v2h-4v2h2a2 2 0 0 1 2 2v2c0 1.11-.89 2-2 2h-4v-2h4v-2h-4z")
AHEAD = icon("M11.5 3c-4.65 0-8.58 3.03-9.97 7.22L3.9 11c1.05-3.19 4.06-5.5 7.6-5.5 1.96 0 3.73.72 5.12 1.88L14 10h7V3l-2.6 2.6C16.55 4 14.15 3 11.5 3M19 14v6c0 1.11-.89 2-2 2h-2a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2m-4 0v6h2v-6zm-4 6a2 2 0 0 1-2 2H5v-2h4v-2H7v-2h2v-2H5v-2h4a2 2 0 0 1 2 2v1.5A1.5 1.5 0 0 1 9.5 17a1.5 1.5 0 0 1 1.5 1.5z")
LOUD = icon("M14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.84-5 6.7v2.07c4-.91 7-4.49 7-8.77s-3-7.86-7-8.77M16.5 12c0-1.77-1-3.29-2.5-4.03V16c1.5-.71 2.5-2.24 2.5-4M3 9v6h4l5 5V4L7 9z")
QUIET = icon("M12 4 9.91 6.09 12 8.18M4.27 3 3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.26c-.67.51-1.42.93-2.25 1.17v2.07c1.38-.32 2.63-.95 3.68-1.81L19.73 21 21 19.73l-9-9M19 12c0 .94-.2 1.82-.54 2.64l1.51 1.51A8.9 8.9 0 0 0 21 12c0-4.28-3-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71m-2.5 0c0-1.77-1-3.29-2.5-4.03v2.21l2.45 2.45c.05-.2.05-.42.05-.63")
COPY = icon("M10.59 13.41c.41.39.41 1.03 0 1.42-.39.39-1.03.39-1.42 0a5.003 5.003 0 0 1 0-7.07l3.54-3.54a5.003 5.003 0 0 1 7.07 0 5.003 5.003 0 0 1 0 7.07l-1.49 1.49c.01-.82-.12-1.64-.4-2.42l.47-.48a2.98 2.98 0 0 0 0-4.24 2.98 2.98 0 0 0-4.24 0l-3.53 3.53a2.98 2.98 0 0 0 0 4.24m2.82-4.24c.39-.39 1.03-.39 1.42 0a5.003 5.003 0 0 1 0 7.07l-3.54 3.54a5.003 5.003 0 0 1-7.07 0 5.003 5.003 0 0 1 0-7.07l1.49-1.49c-.01.82.12 1.64.4 2.43l-.47.47a2.98 2.98 0 0 0 0 4.24 2.98 2.98 0 0 0 4.24 0l3.53-3.53a2.98 2.98 0 0 0 0-4.24.973.973 0 0 1 0-1.42")
SAVE = icon("M5 20h14v-2H5m14-9h-4V3H9v6H5l7 7z")
HERE = icon("M12 8a4 4 0 0 1 4 4 4 4 0 0 1-4 4 4 4 0 0 1-4-4 4 4 0 0 1 4-4m-8.95 5H1v-2h2.05C3.5 6.83 6.83 3.5 11 3.05V1h2v2.05c4.17.45 7.5 3.78 7.95 7.95H23v2h-2.05c-.45 4.17-3.78 7.5-7.95 7.95V23h-2v-2.05C6.83 20.5 3.5 17.17 3.05 13M12 5a7 7 0 0 0-7 7 7 7 0 0 0 7 7 7 7 0 0 0 7-7 7 7 0 0 0-7-7")
FIND = '<svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'  # 和站内搜索栏同一个
RATES = "".join(f'<button type="button" role="menuitemradio" aria-checked="{str(r == "1").lower()}" tabindex="-1" value="{r}">{r}×</button>' for r in ("0.75", "1", "1.25", "1.5", "1.75", "2"))
# audio.js 没能运行（下载失败、浏览器太旧）时换成浏览器自带的播放器
RESCUE = ('<script>(function(c){setTimeout(function(){if(!/gg-audio--on/.test(c.className))c.className+=" gg-audio--raw"},4000)})'
          "(document.currentScript.parentNode)</script>")


def seconds(time: str) -> int:
    total = 0
    for part in time.split(":"):
        total = total * 60 + int(part)
    return total


def clock(total: int) -> str:
    """4161 → 1:09:21，206 → 3:26；js/audio.js 里有同样的写法。"""
    minutes, rest = divmod(total, 60)
    return f"{minutes // 60}:{minutes % 60:02}:{rest:02}" if total >= 3600 else f"{minutes}:{rest:02}"


def text(html: str) -> str:
    return " ".join(unescape(re.sub(r"<[^>]+>", "", html)).split())


def slider(css: str, label: str, attrs: str, inside: str = "") -> str:
    """MD3 滑块（样式是 md3.css 的 .gg-slider），--at 是滑到几成，由脚本更新。"""
    return (f'<span class="gg-slider {css}"><span class="gg-slider__rest"></span><span class="gg-slider__done"></span>{inside}'
            f'<input type="range" min="0" value="0" step="any" aria-label="{label}" {attrs}></span>')


def button(css: str, label: str, inner: str) -> str:
    return f'<button type="button" class="{css}" aria-label="{label}" title="{label}">{inner}</button>'


def player(body: str, number: int) -> str:
    img = re.search(r"<img\b[^>]*>", body)
    title = re.search(r"<p>\s*<strong>(.*?)</strong>\s*</p>", body, re.S)
    if not title:
        raise ValueError("音频缺少标题：单独一段，写成 **标题**")
    name = escape(text(title[1]))

    playable, original, script, end = [], None, None, 0
    for link in LINK.finditer(body):
        attrs, inner = link.groups()
        href = re.search(r'\shref="([^"]*)"', attrs)
        kind = PurePosixPath(urlsplit(unescape(href[1])).path).suffix.lower() if href else ""
        if kind in SCRIPT or kind in AUDIO:
            end = body.index("</p>", link.end()) + 4  # 文件链接那一段到这里为止，后面是介绍
        if kind in SCRIPT:
            note = re.search(r'\stitle="([^"]*)"', attrs)
            script = href[1], escape(text(inner)), note[1] if note else ""
        elif kind in AUDIO:
            found = ORIGINAL.search(text(inner))
            if found:
                original = href[1], escape(text(inner)), seconds(found[1]), kind
            else:
                playable.append((href[1], kind))
    if not original:
        raise ValueError(f"音频「{text(title[1])}」缺少供下载的文件，链接文字里要写时长和大小，例如 [下载 MP3（3:26，3.6 MB）](…)")
    href, label, length, kind = original
    order = list(AUDIO)
    sources = "".join(f'<source src="{src}" type="{escape(AUDIO[k])}">'
                      for src, k in sorted(playable or [(href, kind)], key=lambda item: order.index(item[1])))

    # 来源：标题和文件链接之间的段落
    by = "".join(p for p in re.findall(r"<p>(.*?)</p>", body[title.end():end], re.S)
                 if not any(f'href="{u}"' in p for u in (href, script and script[0], *(s for s, _ in playable))))
    many = f"&amp;n={number}" if number > 1 else ""  # 一页里第二个以后的播放器，时间链接要带上编号

    # 介绍：认出时间和章节
    chapters: list[int] = []
    names: list[str] = []

    def moment(time: str) -> tuple[str, str]:
        start = seconds(time)
        if start >= length:
            raise ValueError(f"音频「{text(title[1])}」的介绍里，[{time}] 超过了总时长")
        return f'href="#t={clock(start)}{many}" data-t="{start}"', clock(start)

    def chapter(m: re.Match) -> str:
        link, shown = moment(m[2])
        if chapters and seconds(m[2]) <= chapters[-1]:
            raise ValueError(f"音频「{text(title[1])}」的章节没有按时间排列：[{m[2]}] {text(m[3])}")
        chapters.append(seconds(m[2]))
        names.append(escape(text(m[3])))
        return f'<li>{m[1]}<a class="gg-audio__line" {link}><time>{shown}</time><span>{m[3].strip()}</span></a>'

    about = CHAPTER.sub(chapter, body[end:].strip())
    about = MARK.sub(lambda m: "<a {}>{}</a>".format(*moment(m[1])), about)
    ticks = "".join(f'<span class="gg-slider__tick" style="--tick:{start / length:.5f}"></span>' for start in chapters if start)
    toggles, panels = [], []

    def panel(key: str, label: str, inner: str, attrs: str = "") -> None:
        ident = f"gg-audio-{number}-{key}"
        toggles.append(f'<button type="button" aria-expanded="false" aria-controls="{ident}">{label}</button>')
        panels.append(f'<div class="gg-audio__panel" id="{ident}" data-panel="{key}"{attrs}>{inner}</div>')

    if about:
        panel("about", "节目介绍" if chapters else "介绍", about, attrs=' hidden="until-found"')
    if script:
        src, word, note = script
        # 稿子一开始就露出当前的一句（data-peek），说明和搜索框在展开后才出现
        panel("script", word,
              f'<div class="gg-audio__tools"><div><p class="gg-audio__note">{note + " " if note else ""}<a href="{src}">打开{word}文件</a></p>'
              f'<div class="gg-audio__find"><label class="gg-searchbar">{FIND}<input type="search" placeholder="在{word}里搜索" aria-label="在{word}里搜索" autocomplete="off"></label>'
              f'<span class="gg-audio__count"></span></div></div></div>'
              f'<ol class="gg-audio__list" aria-label="{word}" data-src="{src}"></ol>'
              f'<button type="button" class="gg-icon-btn gg-icon-btn--label gg-audio__here" hidden>{HERE}回到当前句</button>',
              attrs=" data-peek")

    # 封面很小，和页面同一帧画出来，刷新时不会空一下
    picture = re.sub(r'\sdecoding="[^"]*"', "", img[0]).replace("<img", '<img decoding="sync"', 1) if img else ""
    cover = f'<div class="gg-audio__cover">{picture}</div>' if img else ""
    total = clock(length)
    opening = names[0] if chapters and not chapters[0] else ""  # 开头那一章的名字先写好，免得页面打开后才冒出来
    # 媒体域名上带 ?download 的地址，Cloudflare 会让浏览器保存文件，不在标签页里播放（见 maintaining/发布.md）
    save = f'href="{href}?download"' if href.startswith(MEDIA) and "?" not in href else f'href="{href}" target="_blank" rel="noopener"'
    group = f'<div class="gg-button-group gg-button-group--s gg-audio__toggles">{"".join(toggles)}</div>' if toggles else ""
    return (
        f'<section class="gg-audio" aria-label="音频：{name}" data-length="{length}" data-number="{number}">'
        f'<div class="gg-audio__head">{cover}<div><p class="gg-audio__title">{title[1]}</p><p class="gg-audio__by">{by}</p></div></div>'
        f'<audio controls preload="none" aria-label="{name}">{sources}</audio>'
        f'<div class="gg-audio__ui">'
        + slider("gg-slider--wave gg-audio__seek", "播放进度", f'max="{length}" aria-valuetext="0:00，共 {total}"', ticks)
        + f'<p class="gg-audio__times"><span class="gg-audio__now">0:00</span><span class="gg-audio__chapter">{opening}</span><span>{total}</span></p>'
        f'<div class="gg-audio__keys"><button type="button" class="gg-icon-btn gg-audio__rate" aria-label="播放速度，1×" title="播放速度" aria-haspopup="menu" aria-expanded="false" popovertarget="gg-audio-{number}-rate">1×</button>'
        f'<div class="gg-menu" id="gg-audio-{number}-rate" role="menu" aria-label="播放速度" popover>{RATES}</div>'
        + button("gg-icon-btn", "后退 15 秒", BACK).replace("<button", '<button data-skip="-15"')
        # 不写 title：主题会把它做成提示条，盖住下面的报错，播放时也不会跟着改字
        + f'<button type="button" class="gg-audio__play" aria-label="播放">{PLAY}{PAUSE}</button>'
        + button("gg-icon-btn", "前进 30 秒", AHEAD).replace("<button", '<button data-skip="30"')
        + '<span class="gg-audio__side">' + button("gg-icon-btn gg-audio__copy", "复制当前时间的链接", COPY)
        + '<span class="gg-audio__volume">' + button("gg-icon-btn gg-audio__mute", "静音", LOUD + QUIET)
        + slider("", "音量", 'max="1"').replace('<span class="gg-slider ">', '<span class="gg-slider" style="--at: 1">').replace('value="0"', 'value="1"') + "</span></span></div></div>"
        f'<div class="gg-audio__foot">{group}<a class="gg-icon-btn gg-audio__save" {save}>{SAVE}<span class="gg-audio__label"><span>{label}</span></span></a></div>'
        f'<div class="gg-audio__stage">{"".join(panels)}</div>{RESCUE}</section>')


def convert(html: str) -> tuple[str, int]:
    number = 0

    def one(match: re.Match) -> str:
        nonlocal number
        number += 1
        return player(match[1], number)

    return BLOCK.subn(one, html)


def run(site):
    return embed_pages(site, "音频", lambda html: len(ANY.findall(html)), lambda page: convert(page.html),
                       '写成 <div class="gg-audio" markdown>，里面不能再有 <div>')
