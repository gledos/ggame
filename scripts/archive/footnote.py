#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["ruamel.yaml>=0.18"]
# ///
"""从本机 Zotero 条目生成 ggame 脚注。

用法：
    uv run scripts/archive/footnote.py 条目KEY [--attach 附件条目KEY ...] [--page docs/路径/页面.md]

格式和规则见 docs/mkdocs/脚注格式.md。脚本只读取 Zotero，不修改任何东西；
结果打印到标准输出，提示信息打印到标准错误。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from ruamel.yaml import YAML

API = "http://127.0.0.1:23119/api/users/0"
ROOT = Path(__file__).resolve().parents[2]
UNAVAILABLE = Path(__file__).resolve().parent / "archive_unavailable.yml"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

IA, AT, AT_SHORT = "Internet Archive", "Archive Today", "Archive Today（短链）"
TELEGRAM = "Telegram 转存"
UNTITLED_TYPES = {"forumPost"}
SITE_FIELDS = ("websiteTitle", "forumTitle", "blogTitle", "publicationTitle", "publisher", "institution")


def warn(message: str) -> None:
    print(f"footnote.py: {message}", file=sys.stderr)


def zotero_ready() -> bool:
    """Zotero 开着，而且能读到文库。"""
    try:
        with OPENER.open(API + "/collections?limit=1", timeout=10):
            return True
    except urllib.error.HTTPError as error:
        if error.code == 403:
            sys.exit("Zotero 开着，但不让脚本读取。请在设置里开启「允许此计算机上的其他应用程序与 Zotero 通信」。")
        return False  # 刚启动，文库还没载入
    except OSError:
        return False


def open_zotero(wait: int = 90) -> None:
    """Zotero 没开就在后台打开（不抢到前台），等它能用再返回。已经开着时马上返回。"""
    if zotero_ready():
        return
    if sys.platform != "darwin":
        sys.exit("连不上 Zotero，请先打开它。")
    warn("Zotero 没有响应，正在后台打开……")
    if subprocess.run(["open", "-g", "-a", "Zotero"], capture_output=True).returncode:
        sys.exit("打不开 Zotero，请确认它已安装。")
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        time.sleep(1)
        if zotero_ready():
            warn("Zotero 已就绪。")
            return
    sys.exit(f"已经打开 Zotero，但等了 {wait} 秒还连不上。请看一下它是不是停在某个对话框。")


def get(path: str):
    try:
        with OPENER.open(API + path, timeout=10) as response:
            return json.load(response)
    except OSError as error:
        sys.exit(
            f"footnote.py: 读不到 Zotero（{error}）。请确认 Zotero 正在运行，并已开启"
            "「允许此计算机上的其他应用程序与 Zotero 通信」。"
        )


def fetch(key: str) -> tuple[dict, dict, list[dict]]:
    item = get(f"/items/{key}")
    children = [child["data"] for child in get(f"/items/{key}/children")]
    return item["data"], item.get("meta", {}), children


def creator_name(creator: dict) -> str:
    if creator.get("name"):
        return creator["name"]
    last, first = creator.get("lastName", ""), creator.get("firstName", "")
    if re.search(r"[぀-ヿ㐀-鿿]", last + first):
        return last + first
    return " ".join(part for part in (first, last) if part)


def authors(data: dict) -> str:
    names = [creator_name(c) for c in data.get("creators", []) if c.get("creatorType") in (None, "author", "contributor")]
    return "、".join(name for name in names if name)


def iso_date(text: str) -> str:
    """把 Zotero 的日期整理成 YYYY-MM-DD、YYYY-MM 或 YYYY。"""
    text = (text or "").strip()
    match = re.match(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", text)
    if not match:
        return text
    year, month, day = match.groups()
    parts = [year] + [f"{int(p):02d}" for p in (month, day) if p and int(p)]
    return "-".join(parts)


# 书、影视、游戏、专辑等「作品」；其余（网页、报道、帖子）算文章
WORK_TYPES = {"book", "film", "videoRecording", "audioRecording", "computerProgram", "artwork",
              "tvBroadcast", "radioBroadcast", "podcast", "map"}


FRENCH_WORDS = {"le", "la", "les", "des", "du", "une", "et", "pour", "dans", "sur", "au", "aux", "est", "qui", "avec", "pas"}
GERMAN_WORDS = {"der", "die", "das", "und", "nicht", "mit", "für", "ist", "ein", "eine", "zum", "zur", "im", "vom", "auf", "den", "dem"}


def language(title: str, declared: str = "") -> str:
    """书名写法用的语言。Zotero 条目的「语言」字段（如 fr、de-DE、ja）优先；
    没填时按标题里的文字判断：假名→日文，谚文→韩文，没有汉字的拉丁字母按法文、德文、英文的特征判断。"""
    declared = (declared or "").lower()[:2]
    if declared in {"zh", "ja", "ko", "fr", "de", "en"}:
        return declared
    if re.search(r"[\u3040-\u30ff]", title):
        return "ja"
    if re.search(r"[\uac00-\ud7af\u1100-\u11ff]", title):
        return "ko"
    if re.search(r"[\u4e00-\u9fff]", title) or not re.search(r"[A-Za-zÀ-ž]", title):
        return "zh"
    words = set(re.findall(r"[a-zà-öø-ž]+", title.lower()))
    if re.search(r"[äöüß]", title, re.I) or len(words & GERMAN_WORDS) >= 2:
        return "de"
    if re.search(r"[éèêàçùâîôûœ«»]", title, re.I) or re.search(r"\b[ldjq]['’]", title.lower()) or len(words & FRENCH_WORDS) >= 2:
        return "fr"
    return "en"


def bracket(title: str, untitled: bool, item_type: str = "", declared: str = "") -> tuple[str, str, str]:
    """标题两边的符号（GWLM 2-3）：中文《》；日文作品『』、文章「」；韩文作品《》、文章〈〉；
    英文用斜体；法文作品斜体、文章 « »；德文用 „“。没有标题、摘录开头的内容用「」。"""
    if untitled:
        return "「", title.replace("「", "『").replace("」", "』"), "」"
    lang = language(title, declared)
    work = item_type in WORK_TYPES
    if lang == "ja":
        if work:
            return "『", title.replace("『", "「").replace("』", "」"), "』"
        return "「", title.replace("「", "『").replace("」", "』"), "」"
    if lang == "ko":
        if work:
            return "《", title.replace("《", "〈").replace("》", "〉"), "》"
        return "〈", title, "〉"
    if lang == "fr" and not work:
        return "«\u00a0", title, "\u00a0»"
    if lang == "de":
        return "„", title, "“"
    if lang in {"en", "fr"}:
        return "*", title.replace("*", r"\*"), "*"
    return "《", title.replace("《", "〈").replace("》", "〉"), "》"


def md_text(text: str) -> str:
    return text.replace("[", r"\[").replace("]", r"\]")


def readable_url(url: str) -> str:
    """还原百分号编码（中文等），保留会改变网址含义的保留字符（/ ? # & = % + 等）的编码。"""
    def decode(match: re.Match) -> str:
        raw = bytes.fromhex(match.group(0).replace("%", ""))
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            return match.group(0)
        return "".join(c if ord(c) > 127 or c.isalnum() or c in "-._~()!*'," else f"%{ord(c):02X}" for c in text)
    return re.sub(r"(?:%[0-9A-Fa-f]{2})+", decode, url)


# 2023年7月23日 Twitter 改名为 X。此前发布的推文写成 twitter.com 网址（仍会跳转到 x.com），
# 外链图标显示小鸟，网站名写 Twitter。
TWITTER_RENAMED = 1690070400  # 2023-07-23 00:00 UTC
TWEET_URL = re.compile(r"https?://(?:www\.|mobile\.)?(?:twitter|x)\.com/([^/?#]+)/status(?:es)?/(\d+)(.*)")


def tweet_time(tweet_id: int) -> int:
    """推文 ID（Snowflake）里的发布时间，Unix 秒。"""
    return ((tweet_id >> 22) + 1288834974657) // 1000


def old_tweet(url: str) -> str:
    """改名前的推文返回 twitter.com 网址，其余返回空。"""
    match = TWEET_URL.match(url)
    if not match or tweet_time(int(match.group(2))) >= TWITTER_RENAMED:
        return ""
    return f"https://twitter.com/{match.group(1)}/status/{match.group(2)}{match.group(3)}"


def md_url(url: str) -> str:
    """Markdown 链接里的网址：可读形式；只转义空格、尖括号和不成对的括号。"""
    url = readable_url(url).replace(" ", "%20").replace("<", "%3C").replace(">", "%3E")
    if url.count("(") != url.count(")"):
        url = url.replace("(", "%28").replace(")", "%29")
    return url


def archive_links(children: list[dict]) -> list[str]:
    links = {c.get("title"): c.get("url") for c in children if c.get("linkMode") == "linked_url" and c.get("url")}
    out = []
    if links.get(IA):
        out.append(f"[{IA}]({md_url(links[IA])})")
    if links.get(AT):
        short = links.get(AT_SHORT)
        title = f' "{short}"' if short else ""
        out.append(f"[{AT}]({md_url(links[AT])}{title})")
        if not short:
            warn("Archive Today 只有完整地址，缺少短地址（链接附件「Archive Today（短链）」）。")
    elif links.get(AT_SHORT):
        warn("只有 Archive Today 短地址，脚注需要完整地址；请补上链接附件「Archive Today」。")
    if links.get(TELEGRAM):
        out.append(f"[{TELEGRAM}]({md_url(links[TELEGRAM])})")
    return out


def only_telegram(links: list[str]) -> bool:
    """没有网络存档，至多有频道的转存。"""
    return all(link.startswith(f"[{TELEGRAM}]") for link in links)


def add_telegram(page: Path, url: str, link: str, beside: bool = False) -> str:
    """把频道的消息网址写进页面里这个来源的脚注，返回改好的那几行；没有可以改的返回空。
    只改括号里只有参照日期的：已经有别的存档链接的，由人决定怎么写。
    beside=True（网络存档漏了图，频道补一份）时，写在已有的存档链接后面。"""
    if not page.is_file():
        return ""
    text, changed = page.read_text(encoding="utf-8"), []
    forms = {form for form in (url, md_url(url), old_tweet(url), old_tweet(url) and md_url(old_tweet(url))) if form}

    def edit(match: re.Match) -> str:
        first = re.search(r"\]\((\S+?)(?: \"[^\"]+\")?\)", match[0])
        if not first or first[1] not in forms:
            return match[0]
        others = r"(?:, \[[^\]]+\]\([^)\s]+\))*" if beside and f"[{TELEGRAM}]" not in match[0] else ""
        line = re.sub(rf"([（(]参照 [\d-]+{others})([）)])", lambda m: f"{m[1]}, [{TELEGRAM}]({md_url(link)}){m[2]}", match[0], count=1)
        if line != match[0]:
            changed.append(line)
        return line

    text = re.sub(r"^\[\^[^\]]+\]: .*$", edit, text, flags=re.M)
    if changed:
        page.write_text(text, encoding="utf-8")
    return "\n".join(changed)


def policy_entry(url: str) -> tuple[str, str, str]:
    """返回 Internet Archive、Archive Today 的存档策略（可、否、略）和说明。
    名单可以写到路径（show.bilibili.com/platform）；几条都符合时用写得最细的一条，与先后无关。"""
    parts = urllib.parse.urlsplit(url)
    host, path = parts.hostname or "", parts.path.rstrip("/") + "/"
    best, found = (-1, -1), ("可", "可", "")
    for site, entry in YAML(typ="safe").load(UNAVAILABLE.read_text(encoding="utf-8")).items():
        domain, _, folder = site.rstrip("/").partition("/")
        if not (host == domain or host.endswith("." + domain)) or not path.startswith(f"/{folder}/" if folder else "/"):
            continue
        if (len(domain), len(folder)) > best:
            best, found = (len(domain), len(folder)), (entry["Internet Archive"], entry["Archive Today"], "；".join(entry.get("说明") or []))
    return found


def archive_policy(url: str) -> tuple[str, str]:
    """返回 Internet Archive、Archive Today 的存档策略（可、否、略）。"""
    return policy_entry(url)[:2]


def label_source(url: str) -> str:
    parts = urllib.parse.urlsplit(url)
    if parts.query:
        return re.sub(r"[^A-Za-z0-9]", "", parts.query)
    segment = parts.path.rstrip("/").rsplit("/", 1)[-1]
    segment = re.sub(r"\.[A-Za-z0-9]{1,5}$", "", segment)
    return re.sub(r"[^A-Za-z0-9]", "", segment) or re.sub(r"[^A-Za-z0-9]", "", parts.netloc)


def existing_footnotes(page: Path | None) -> dict[str, str]:
    if not page or not page.exists():  # 先存来源、后建页面
        return {}
    text = page.read_text(encoding="utf-8")
    return dict(re.findall(r"^\[\^([^\]]+)\]:\s*(.*)$", text, flags=re.M))


def choose_label(url: str, existing: dict[str, str]) -> tuple[str, bool]:
    """返回 (标签, 是否沿用已有脚注)。"""
    for label, body in existing.items():
        if re.match(r"(?:logo|covers?|posters?|photos?)(?![A-Za-z])", label):
            continue  # 图片的出处脚注由图片引用，正文引同一网址时另建一条
        first = re.search(r"\]\((\S+?)(?: \"([^\"]+)\")?\)", body)
        if first and url in (first.group(1), md_url(first.group(1)), first.group(2)):
            return label, True
    source = label_source(url)
    for length in range(min(5, len(source)) or 1, len(source) + 1):
        label = source[-length:]
        if label not in existing:
            return label, False
    base, number = source or "ref", 2
    while f"{base}-{number}" in existing:
        number += 1
    return f"{base}-{number}", False


def attachment_part(key: str, *, zotero_only: bool = False) -> str:
    data, _meta, children = fetch(key)
    title = data.get("title", "").removeprefix("附件：")
    url = data.get("url", "")
    if not url:
        warn(f"附件条目 {key} 没有原网址。")
    text = f"〈[{md_text(title.replace('〈', '《').replace('〉', '》'))}]({md_url(url)})〉"
    links = archive_links(children)
    if links:
        text += "（" + ", ".join(links) + "）"
    if only_telegram(links) and not zotero_only:
        warn(f"附件「{title}」还没有网络存档。")
    return text


def footnote(key: str, attach: list[str], page: Path | None, related: bool = False, *,
             zotero_only: bool = False) -> str:
    """生成一行脚注；related=True 时生成「相关链接」提示框里的一行（写法与脚注相同，只是没有标签）。"""
    data, meta, children = fetch(key)
    url = data.get("url", "")
    if not url:
        sys.exit(f"footnote.py: 条目 {key} 没有原网址。")

    if related:
        prefix = "> +   "
    else:
        existing = existing_footnotes(page)
        label, reused = choose_label(url, existing)
        if reused:
            body = existing[label]
            links = archive_links(children)
            if links and not re.search(r"web\.archive\.org/web/|https://archive\.(?:is|ph|today|li|md|vn|fo)/", body):
                def fill(match: re.Match) -> str:
                    """已经写着的频道转存链接留在最后，不重复。"""
                    kept = [match[2]] if match[2] and match[2] not in links else []
                    return f"（{match[1]}, {', '.join(links + kept)}）"

                added = re.sub(r"（(参照 [\d-]+)(?:, (\[Telegram[^\]]*\]\([^)]+\)))?）", fill, body, count=1)
                if added != body:
                    body = added if only_telegram(links) else added.replace("附言：无法保存到 Internet Archive 或 Archive Today。", "")
                    if any("web.archive.org/web/" in link for link in links):
                        body = body.replace("附言：无法保存到 Internet Archive。", "")
                    warn(f"页面里已有脚注 [^{label}]，但没有存档链接；下面这行已补上，用它替换原来那行。")
                    return f"[^{label}]: {body}"
            warn(f"这个来源在页面里已有脚注 [^{label}]，请沿用，不要新建。")
            return f"[^{label}]: {body}"
        prefix = f"[^{label}]: "

    opening, title, closing = bracket(data.get("title", ""), data.get("itemType") in UNTITLED_TYPES, data.get("itemType", ""),
                                     data.get("language", ""))
    site = next((data[f] for f in SITE_FIELDS if data.get(f)), "")
    if old_tweet(url):
        url, site = old_tweet(url), "Twitter"
    date = iso_date(meta.get("parsedDate") or data.get("date", ""))
    accessed = (data.get("accessDate") or "")[:10]
    if not accessed:
        warn("条目没有访问日期，参照日期留空。")

    fields = [authors(data), f"{opening}[{md_text(title)}]({md_url(url)}){closing}", site, date]
    line = prefix + ", ".join(f for f in fields if f) + "."

    links = archive_links(children)
    line += "（" + ", ".join([f"参照 {accessed}"] + links) + "）"

    if attach:
        parts = [attachment_part(k, zotero_only=zotero_only) for k in attach]
        line += "附件：" + ("".join("<br>" + part for part in parts) if len(parts) > 1 else parts[0])

    if only_telegram(links) and not zotero_only:
        status = archive_policy(url)
        if set(status) == {"否"}:
            line += "附言：无法保存到 Internet Archive 或 Archive Today。"
        elif "可" in status:
            warn("这个来源还没有网络存档；存好后把地址作为链接附件加进 Zotero 条目，再重新生成。")
    return line


def main() -> None:
    parser = argparse.ArgumentParser(description="从本机 Zotero 条目生成 ggame 脚注。")
    parser.add_argument("key", help="Zotero 条目的 KEY")
    parser.add_argument("--attach", nargs="*", default=[], metavar="KEY", help="网页附件对应的 Zotero 条目 KEY")
    parser.add_argument("--page", type=Path, help="脚注要放入的页面，用来检查标签是否重复")
    parser.add_argument("--related", action="store_true", help="生成「相关链接」提示框里的一行，而不是脚注")
    parser.add_argument("--zotero-only", action="store_true", help="来源仅需存入 Zotero，省略缺少网络存档的提示和附言")
    parser.add_argument("--copy", action="store_true", help="在 macOS 上复制到剪贴板")
    args = parser.parse_args()
    open_zotero()
    line = footnote(args.key, args.attach, args.page, args.related, zotero_only=args.zotero_only)
    if args.copy:
        if sys.platform != "darwin":
            parser.error("--copy 需要 macOS")
        subprocess.run(["/usr/bin/pbcopy"], input=line.encode(), check=True, env={"LANG": "en_US.UTF-8"})
    print(line)


if __name__ == "__main__":
    main()
