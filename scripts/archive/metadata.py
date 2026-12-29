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


def mostly_gbk(body: bytes) -> bool:
    """没写编码，或写着 utf-8 其实是 GBK：按 GBK 解得开，而且汉字多。个别坏字节的 UTF-8 网页不算。"""
    if body.decode("utf-8", "replace").count("\ufffd") < 20:
        return False
    text = body.decode("gb18030", "replace")
    return text.count("\ufffd") <= len(text) // 1000 and len(re.findall(r"[的是在了不有和人我中]", text)) >= 5


def decode_html(body: bytes) -> str:
    """按网页自己声明的编码解码。老的中文网页常是 GB2312、GBK 或 Big5。"""
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError:
        pass
    declared = re.search(rb"charset\s*=\s*[\"']?\s*([\w-]+)", body[:4096], re.I)
    name = declared[1].decode("ascii", "replace").lower() if declared else ""
    if name in ("gb2312", "gbk", "gb18030") or name in ("", "utf-8", "utf8") and mostly_gbk(body):
        name = "gb18030"
    try:
        return body.decode(name or "utf-8", errors="replace")
    except LookupError:
        return body.decode("utf-8", errors="replace")


def url_date(url: str) -> str:
    """网址路径里写明的发布日期，例如 /2018-04/27/、/2023/03/20/、/20260417/。比网页里的生成时间可靠。"""
    path = urllib.parse.urlsplit(url).path
    for match in re.finditer(r"/((?:19|20)\d\d)([-/]?)(\d\d)[-/]?(\d\d)(?=[/_.-]|$)", path):
        if int(match[1]) >= 1995 and (date := date_value(f"{match[1]}-{match[3]}-{match[4]}")):  # 更早的是编号碰巧像日期
            return date
    return ""


def published_date(page: str) -> str:
    """网页头部明确写着的首次发布时间（中国政府网等）。"""
    match = re.search(r'<meta name="?firstpublishedtime"? content="?(\d{4}-\d\d-\d\d)', page, re.I)
    return date_value(match[1]) if match else ""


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


def clean_author(value: str) -> str:
    """去掉作者名前的「作者：」「文／」等标示。识别库会把有的冒号改成分号。"""
    if re.match(r"\s*(?:admin|administrator|webmaster|管理员)\b", value, re.I):
        return ""  # 建站程序的默认账号，不是作者
    if re.match(r"\s*(?:责任编辑|责编|编辑|校对|审核)\s*[:：;；/／]", value):
        return ""  # 编辑不是作者
    return re.sub(r"^\s*(?:(?:本文)?作者|记者|撰文|文)\s*[:：;；/／]\s*", "", value).strip()


def is_domain(site: str, url: str) -> bool:
    """识别库读不到网站名时会填域名。只认这个网址自己的域名或上级域名。"""
    name = site.strip().lower().removeprefix("www.")
    host = (urllib.parse.urlsplit(url).hostname or "").lower().removeprefix("www.")
    return "." in name and (host == name or host.endswith("." + name))


def guessed_from_domain(site: str, url: str, page: str) -> bool:
    """识别库把域名或小写代号改成首字母大写当网站名（theregister → Theregister）；网页里并没有这样写。"""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return site.lower() in host.split(".") and site not in page


def is_site_itself(author: str, site: str, url: str) -> bool:
    """作者栏只是网站名或域名（BusinessToday.In），不是人。"""
    plain = lambda text: re.sub(r"[\W_]+", "", text).lower()  # noqa: E731
    host = (urllib.parse.urlsplit(url).hostname or "").lower().removeprefix("www.")
    return bool(plain(author)) and plain(author) in {plain(site), plain(host)}


def site_from_title(page: str, title: str) -> str:
    """从 <title> 的「文章标题 - 网站名」里取网站名，前半必须与文章标题完全相同。"""
    match = re.search(r"<title\b[^>]*>(.*?)</title\s*>", page, re.I | re.S)
    full, title = clean(match[1]) if match else "", clean(title)
    if not title or not full.startswith(title):
        return ""
    # 只剩一段才是网站名，「标题_栏目_网站」分不清哪段是，不取
    rest = re.fullmatch(r"\s*[-–—_|｜•·]+\s*([^-–—_|｜•·]+)", full[len(title):])
    return rest[1].strip() if rest and valid_name(rest[1]) and len(rest[1].strip()) <= 35 else ""


def short_site(name: str) -> str:
    """有的网站把整段简介写进网站名：太长时只取「|」前面的，还是太长就不用。"""
    name = name.strip()
    if len(name) > 40:
        name = re.split(r"\s*[|｜]\s*", name)[0].strip()
    return name if len(name) <= 60 else ""


def fallback_title(url: str) -> str:
    return urllib.parse.unquote(urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]) or url


def snapshot_fields(path, url: str, title: str) -> dict:
    """只读本地 HTML 头部，按原网址或原题核实。排除存档时间、修改时间和拦截页。"""
    with path.open("rb") as f:
        raw = decode_html(f.read(512 * 1024))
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
