"""从 ggame 脚注提取有明确依据的网页元数据。"""
from __future__ import annotations

import datetime
import html
import re
import urllib.parse

from footnote import readable_url


def missing_fields(item: dict, candidate: dict, *, domain_placeholder=False, title_placeholder=False) -> dict:
    """只补空值。历史导入工具以原网址域名代填网站名，需明确允许才替换。"""
    changes = {}
    for key in ("creators", "date", "websiteTitle", "title", "publisher"):
        value = candidate.get(key)
        if not value or (isinstance(value, str) and not value.strip()):
            continue
        old = item.get(key)
        if old == value:
            continue
        is_slug = title_placeholder and key == "title" and old == fallback_title(item["url"])
        is_host = (domain_placeholder and key == "websiteTitle"
                   and old == urllib.parse.urlsplit(item.get("url", "")).netloc)
        if not old or is_slug or is_host:
            changes[key] = value
    return changes


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"\\([*\[\]])", r"\1", text))).strip()


def date_value(text: str) -> str:
    try:
        full = text + {4: "-01-01", 7: "-01"}.get(len(text), "")
        d = datetime.date.fromisoformat(full)
    except ValueError:
        return ""
    if d.isoformat() == full and d <= datetime.date.today():
        return text
    return ""


def citation(line: str):
    """只识别带参照日期、原文链接在前的脚注和相关链接。"""
    line = re.sub(r"^\s*(?:\[\^[^\]]+\]:|>\s*\+)\s*", "", line, count=1)
    head, sep, rest = line.partition("（参照 ")
    if not sep or not re.match(r"\d{4}-\d\d-\d\d", rest):
        return
    match = re.fullmatch(
        r"(?:(?P<author>[^,，\[\]<>]{1,90})[,，] +)?[《「『*«„〈]\s*"
        r"\[(?P<title>.+?)\]\((?P<url>https?://[^\s]+?)\)\s*[》」』*»“〉]"
        r"(?P<tail>[^\[\]]*)[.。]\s*", head)
    if not match:
        return
    author, title, url, tail = match.groups()
    parts = [x.strip() for x in re.split("[,，]", tail) if x.strip()]
    result = {}
    if parts and (date := date_value(parts[-1])):
        result["date"] = date
        parts.pop()
    if len(parts) == 1 and valid_name(parts[0]) and not re.search(r"\d{4}[-年/]|https?:", parts[0]):
        result["websiteTitle"] = clean(parts[0])
    if author and valid_name(author):
        people = [clean(x) for x in author.split("、")]
        if all(people):
            result["creators"] = [{"creatorType": "author", "name": x} for x in people]
    return readable_url(url), clean(title), result


def valid_name(value: str) -> bool:
    return (0 < len(value.strip()) <= 60 and not re.search(
        r"[\[\]<>|{}*\\]|〇〇|佚名|匿名作者|作者不详|^未知$|^无$|^\d{4}(-\d\d)?$|https?://|[\r\n]", value))


def fallback_title(url: str) -> str:
    return urllib.parse.unquote(urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]) or url


def snapshot_fields(path, url: str, title: str) -> dict:
    """只读本地 HTML 头部，按原网址或原题核实。排除存档时间、修改时间和拦截页。"""
    with path.open("rb") as f:
        raw = f.read(512 * 1024).decode("utf-8", errors="replace")
    head = re.split(r"</head\s*>|<body\b", raw, maxsplit=1, flags=re.I)[0]
    head = re.sub(r"<!--.*?-->|<(script|style)\b.*?</\1\s*>", "", head, flags=re.I | re.S)
    tags = {}
    for m in re.finditer(r"<meta\s+([^>]{1,3000})>", head, re.I):
        attrs = {k.lower(): html.unescape(v.strip()) for k, _, v in
                 re.findall(r'''\b([\w:-]+)\s*=\s*(["'])(.*?)\2''', m[1], re.S)}
        key = (attrs.get("property") or attrs.get("name") or "").lower()
        value = attrs.get("content", "")
        if value and "�" not in value:
            tags.setdefault(key, set()).add(value)
    def one(*keys):
        values = set().union(*(tags.get(k, set()) for k in keys))
        return values.pop() if len(values) == 1 else ""
    headline = one("og:title")
    if re.search("验证码|安全验证|登录|access denied|captcha|403 forbidden|sign in", headline, re.I):
        return {}
    canonical = one("og:url")
    if canonical:
        if readable_url(canonical) != readable_url(url):
            return {}
    elif not headline or clean(headline) != clean(title) or len(title) < 8:
        return {}
    result = {}
    site = one("og:site_name")
    author = one("author", "article:author")
    published = one("article:published_time", "datepublished")
    if (valid_name(site) and len(site) <= 35 and "wordpress site" not in site.lower()
            and site != headline and site != "U.S." and "www." not in site):
        result["websiteTitle"] = site
    if valid_name(author) and not re.search(r"@|[,，;；、]|aggregator|admin|wordpress|unknown|editor|作者[:：]", author, re.I):
        result["creators"] = [{"creatorType": "author", "name": author}]
    if re.fullmatch(r"\d{4}-\d\d-\d\d(?:[T ].*)?", published) and date_value(published[:10]):
        result["date"] = published[:10]
    return result


def source_fields(line: str, path, url: str, title: str) -> dict:
    """供旧快照导入使用。原文、标题同时对应时优先使用脚注的明确著录。"""
    result = snapshot_fields(path, url, title)
    ref = citation(line)
    if ref and ref[:2] == (readable_url(url), clean(title)):
        result.update(ref[2])
    return result
