"""看一个网页是正文、验证页、失效提示，还是只有脚本的空壳。只判断，不联网。"""

from __future__ import annotations

import datetime as dt
import json
import re
from html import unescape

import trafilatura

from metadata import decode_html

BLOCK_MARKERS = (
    "环境异常", "完成验证", "请完成验证", "安全验证", "人机验证", "验证码", "请登录", "登录后查看", "扫码登录", "阅读权限", "没有权限",
    "captcha", "are you a robot", "verify you are human", "just a moment", "access denied",
    "正在进行安全检测",  # 36氪
    "blocked by network security",  # Reddit
    "安全风控策略", "request was rejected",  # 哔哩哔哩 412
    "请求存在异常", "当前网络存在风险", "当前笔记暂时无法浏览",  # 知乎、小红书
    "请稍候", "請稍候", "sign in to continue", "log in to continue", "enable javascript", "403 forbidden", "404 not found",
)

WEAK = {"验证码", "请登录", "登录后查看", "扫码登录", "没有权限", "阅读权限", "完成验证", "安全验证", "请稍候", "請稍候"}  # 正常网页的边角里也常有
COMMON = WEAK - {"阅读权限"} | {"captcha", "access denied", "just a moment", "enable javascript", "sign in to continue", "log in to continue", "403 forbidden", "404 not found"}  # 文章里会谈到

# 正文里顺带一提的登录，如「如果您使用账户，请登录，以便……」。登录页没有别的内容，见 looks_blocked()
OPTIONAL_LOGIN = re.compile(r"(?:如果|如|若)[您你]?(?:使用|已经?有|已注册)[^，,。\n]{0,8}(?:账户|账号|帐户|帐号)[，,]?\s*请登录[^。\n]*")

GONE_TITLE = re.compile(r"\W*(?:(?:404|error|出错了?|很?抱歉|对不起|[您你](?:要)?访问的|该|此)\W*)*(?:条目|页面|网页|文章|内容|帖子|主题|视频|page)?\s*"
                        r"(?:(?:不存在|未找到|没有找到|已被删除|已删除|not found|404)(?:或者?|、|/)?)+\W*(?:\s*[-_|–—·].*)?"
                        r"|你似乎来到了没有知识存在的荒原.*", re.I)  # 知乎


def too_early(snapshot: str, since: str) -> bool:
    """快照比 since（年、年月或年月日）早一天以上，那时还没有所引的内容。时间戳是 UTC，差一天以内可能只是时区。"""
    taken = re.search(r"/(\d{4})\.?(\d\d)\.?(\d\d)-?\d{6}", snapshot)
    try:
        return bool(taken and since) and (dt.date.fromisoformat((since + "-01-01")[:10]) - dt.date(*map(int, taken.groups()))).days > 1
    except ValueError:
        return False


def normalize(text: str) -> str:
    """去掉空白和引号再比较：同一篇文章前后存的，弯引号和直引号常常不同。"""
    return re.sub(r"[\s\"'“”‘’「」『』]+", "", text).lower()


def coverage(original: str, snapshot: str) -> float:
    """原网页正文里的句段，有多少出现在存档里。"""
    snap = normalize(snapshot)
    pieces = [normalize(p) for p in re.split(r"[\n。！？!?]", original)]
    pieces = [p for p in pieces if len(p) >= 10]
    if not pieces:
        return 1.0 if normalize(original) in snap else 0.0
    return sum(p in snap for p in pieces) / len(pieces)


def without_embeds(body: bytes) -> bytes:
    """去掉单页文件里嵌着的图片和字体。识别库遇到超过 20 MB 的网页不报错，只返回空的。"""
    return re.sub(rb"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", b"", body)


def page_text(body: bytes) -> str:
    # 有的网页（中国政府网的页头）中途多写了 </html>，解析器读到那里就停，正文全丢；这两种结束标签本来就可以省略
    html = re.sub(r"(?i)</(?:html|body)\s*>", "", decode_html(without_embeds(body)))
    text = trafilatura.extract(html, include_comments=False, include_tables=True, favor_recall=True) or ""
    # 微信的短文没有标题，全文写在 og:title 里，由脚本显示；识别库只读到「微信扫一扫」之类
    if len(normalize(text)) < 200 and "mp.weixin.qq.com" in html:
        short = re.search(r'<meta property="?og:title"? content="([^"]{60,})"', html)
        if short:
            return unescape(short[1]).replace("\\n", "\n")
    return text


def is_pdf(body: bytes, content_type: str) -> bool:
    return body[:5] == b"%PDF-" or "pdf" in content_type


def bilibili_video(html: str) -> dict:
    """哔哩哔哩视频页的标题、简介、作者和发布日期；不是视频页就返回空字典。
    通用识别读到的是旁边的推荐视频和合集名，每次打开都不一样，不能用来核对。"""
    title = re.search(r"<title[^>]*>([^<]*)_哔哩哔哩_bilibili</title>", html)
    about = re.search(r'<meta[^>]*\bname="description"[^>]*\bcontent="([^"]*?), 视频播放量 .*?视频作者 (.*?), 作者简介', html, re.S)
    if not title or not about:
        return {}
    found = {"title": title[1], "about": about[1], "author": about[2], "date": ""}
    if stamp := re.search(r'"uploadDate":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)[^"]*Z"', html):
        day = dt.datetime.fromisoformat(stamp[1]) + dt.timedelta(hours=8)  # 原来是 UTC
        found["date"] = day.date().isoformat()
    return {key: unescape(value).strip() for key, value in found.items()}


def youtube_video(html: str) -> dict:
    """YouTube 视频页的标题、频道和视频编号；不是视频页，或视频已经看不了，就返回空字典。"""
    video = re.search(r'<meta[^>]*\bproperty="og:url"[^>]*\bcontent="[^"]*[?&;]v=([\w-]{11})|<link rel="canonical" href="[^"]*[?&;]v=([\w-]{11})', html)
    title = re.search(r'<meta[^>]*\b(?:name="title"|property="og:title")[^>]*\bcontent="([^"]+)"', html)
    author = re.search(r'"(?:ownerChannelName|author)":"((?:[^"\\]|\\.)+)"', html)
    if not video or not title or not author:
        return {}
    return {"id": video[1] or video[2], "title": unescape(title[1]).strip(), "author": json.loads(f'"{author[1]}"').strip()}


def looks_gone(body: bytes | None) -> bool:
    """网站正常返回，标题却写着「条目不存在」「Page not found」：原来的内容已经不在了。"""
    if not body or body[:5] == b"%PDF-":
        return False
    html = decode_html(without_embeds(body))
    # 有的网站（国家新闻出版署）<title> 只写站名，提示写在正文里；识别库会把它当成文章标题
    titles = [unescape(t) for t in re.findall(r"<title[^>]*>([^<]*)</title>", html, re.I)[:1]]
    if re.search("不存在|未找到|没有找到|删除|not found|404", html, re.I) and (meta := trafilatura.extract_metadata(html)):
        titles.append(meta.title or "")
    return any(GONE_TITLE.fullmatch(title.strip()) for title in titles)


def is_shell(body: bytes | None, content_type: str) -> bool:
    """下载到的网页只有脚本，没有正文。"""
    return bool(body and "html" in content_type and b"<script" in body.lower() and not looks_blocked(body) and not looks_gone(body)
                and not youtube_video(decode_html(body)) and len(normalize(page_text(body))) < 50)


BLOCK_TITLES = {"weixin official accounts platform", "sina visitor system", "访客不能直接访问", "环境异常", "你访问的页面不见了", "attention required! | cloudflare", "making sure you're not a bot!"}


def blocked_title(title: str) -> bool:
    """只看标题就知道是验证页、登录页。长标题里提到「验证码」的是文章。"""
    title = " ".join(title.lower().split())
    return title in BLOCK_TITLES or len(title) <= 24 and any(mark in title for mark in BLOCK_MARKERS)


def looks_blocked(body: bytes) -> bool:
    """下载到的是验证页、登录页之类，而不是正文。"""
    html = decode_html(body)
    if re.search(r"<title[^>]*>[^<]*(?:你访问的页面不见了|Sina Visitor System|Weixin Official Accounts Platform)", html):  # 小红书、微博的验证页，脚本或页脚很长
        return True
    if "CF_APP_WAF" in html or "aliyun_waf" in html:  # 阿里云防火墙的验证页（虎嗅），全是脚本，没有提示文字
        return True
    article = page_text(body)
    text = (article or html[:5000]).lower()
    rest = OPTIONAL_LOGIN.sub("", text)
    if len(normalize(rest)) >= 100:
        text = rest
    marks = {mark for mark in BLOCK_MARKERS if mark in text}
    # 读过的五千多份网页里，验证页的提示最长五百字；再长的都是文章在谈这些词，或者页脚里有（2026-12-29）
    return bool(marks) and len(normalize(text)) < (600 if article and marks <= COMMON else 2000)
