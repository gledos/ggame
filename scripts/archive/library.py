"""手头有哪些资料、各属于哪一页：条目、本机 Zotero、ggame-handoff 的批次快照。search.py、similar.py、spare.py 共用，不单独运行。

提取的文字存在 ~/.local/share/ggame-archive/search-text/，删掉会重建。改了提取办法，或者在 site_rules 的 THREADS 里加了网站，把 RULES 加一。
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import warnings
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path

import site_rules
import zotero_cache

ROOT = Path(__file__).resolve().parents[2]
ZOTERO = Path.home() / "Zotero" / "storage"
TEXTS = Path.home() / ".local" / "share" / "ggame-archive" / "search-text"
RULES = 2  # 改了提取办法就加一，旧的文本重新提取
CITED = re.compile(r"https?://(?:[^\s<>\"()，。、；》」]|\([^\s()]*\))+")  # 网址本身可能带成对的括号
HEAD = re.compile(r"\A(?:(?:URL|TITLE|AUTHOR|DATE) .*\n|\{.*\}\n)+")  # read.py 写的文件头


@dataclass
class Hit:
    """一个文件里的命中。"""

    path: Path
    where: str
    text: str
    url: str = ""
    title: str = ""
    date: str = ""
    key: str = ""
    pages: set[str] = field(default_factory=set)


def same(url: str) -> str:
    """去掉存档前缀、协议、www、锚点和末尾的斜线，用来认出同一网址。"""
    url = re.sub(r"^https?://web\.archive\.org/web/\d+(?:\w\w_)?/", "", url.strip())
    url = re.sub(r"^https?://archive\.\w+/[\d.\-]{8,}/", "", url)
    return urllib.parse.unquote(re.sub(r"^(?:https?://)?(?:www\.)?|#(?!!).*$", "", url)).rstrip("/")


# 提取文字

def extract(path: Path, url: str = "") -> str:
    """PDF 每页之间用换页符隔开。读不出文字时返回空的。"""
    body = path.read_bytes()
    if body[:5] == b"%PDF-":
        import pypdfium2

        with pypdfium2.PdfDocument(body) as pdf:
            pages = [page.get_textpage().get_text_range() for page in pdf]
        # PDF 按版面断行，中文句子要接回来才搜得到
        pages = [re.sub(r"(?<=[\u3000-\u9fff\uff00-\uffef])[\r\n]+(?=[\u3000-\u9fff\uff00-\uffef])", "", page) for page in pages]
        return "\f".join(pages) if "".join(pages).strip() else ""
    if path.suffix.lower() == ".pdf":
        return ""
    warnings.filterwarnings("ignore", module="urllib3")
    import trafilatura

    from judge import decode_html

    html = decode_html(re.sub(rb"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", b"", body))  # 去掉单页文件里的图片
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    link = re.search(r'(?i)<link[^>]*rel="?canonical"?[^>]*href="?(https?://[^\s">]+)', html)
    url = url or (unescape(link[1]) if link else "")
    whole = trafilatura.html2txt(html, clean=True)
    text = "" if site_rules.is_thread(url, html) else trafilatura.extract(html, include_comments=True, favor_recall=True) or ""
    # 没认出正文，或者只认出一小块（网页上别的字还很多）时，宁可多要菜单也不漏
    if len(text) < max(80, len(whole) * 0.06):
        text = whole
    return f"URL {url}\nTITLE {' '.join(unescape(title[1]).split()) if title else ''}\n{text}" if text.strip() else ""


def stored(path: Path) -> Path:
    info = path.stat()
    return TEXTS / (hashlib.sha256(f"{RULES}\n{path}\n{info.st_mtime_ns}\n{info.st_size}".encode()).hexdigest()[:32] + ".txt")


def extract_to(path: Path, out: Path, url: str) -> None:
    try:
        text = extract(path, url)
    except Exception:  # 坏文件什么错都可能报，记成空的，用 --unread 列出来
        text = ""
    part = out.with_suffix(f".{hashlib.sha256(str(path).encode()).hexdigest()[:8]}.part")
    part.write_text(text, encoding="utf-8", errors="ignore")
    part.replace(out)


def prepare(paths: list[Path], urls: dict[Path, str] | None = None) -> dict[Path, Path]:
    """原文件对应的文本文件，没提取过的现在提取。urls 是已经知道的原网址，用来认网站。"""
    TEXTS.mkdir(parents=True, exist_ok=True)
    ready = {path: stored(path) for path in paths}
    if new := [path for path, text in ready.items() if not text.exists()]:
        print(f"第一次读 {len(new)} 个网页和 PDF，提取文字……", file=sys.stderr)
        with ProcessPoolExecutor(4) as pool:
            list(pool.map(extract_to, new, [ready[path] for path in new], [(urls or {}).get(path, "") for path in new], chunksize=4))
    return ready


# 三处资料里有哪些文件

def handoff() -> Path:
    common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True, check=True).stdout.strip()
    return Path(common).parent.parent / "ggame-handoff" / "条目质量"


def zotero_files() -> tuple[dict[Path, Path], list[Path]]:
    """已有文本的（原文件: 文本），和还要提取的。Zotero 自己的全文索引能用就用。"""
    done, todo = {}, []
    for folder in ZOTERO.iterdir() if ZOTERO.is_dir() else ():
        if not folder.is_dir():
            continue
        files = [f for f in folder.iterdir() if not f.name.startswith(".")]
        pages = [f for f in files if f.suffix.lower() in (".html", ".htm", ".pdf")]
        pdf = any(f.suffix.lower() == ".pdf" for f in pages)
        if not pdf and (cache := folder / ".zotero-ft-cache").exists():
            done[pages[0] if pages else cache] = cache
        else:
            todo += pages  # PDF 自己提取，才知道页码
    return done, todo


def parent_of(items: dict[str, dict], key: str) -> tuple[str, dict]:
    """附件的上级条目；本身就是上级的返回自己，没有的返回空的。"""
    item = items.get(key, {})
    parent = item.get("parentItem", "")
    return (parent, items[parent]) if parent in items else (key, item)


def zotero_urls(paths: list[Path], items: dict[str, dict]) -> dict[Path, str]:
    """附件上级条目的原网址。"""
    return {path: parent_of(items, path.parent.name)[1].get("url", "") for path in paths}


def handoff_files(base: Path) -> tuple[dict[Path, Path], list[Path]]:
    done, todo = {}, []
    for top in ("依据", "工作区"):
        for folder, _, names in (base / top).walk():
            have = set(names)
            for name in names:
                stem, _, kind = name.rpartition(".")
                if "坏页" in name or kind not in ("txt", "html", "pdf"):
                    continue
                if kind == "txt":
                    if stem + ".pdf" not in have:
                        done[folder / name] = folder / name
                elif kind == "pdf" or stem + ".txt" not in have:
                    todo.append(folder / name)
    return done, todo


def header(text: str) -> tuple[str, str, str]:
    """read.py 写在文本开头的网址、标题和日期。"""
    if text.startswith("{"):
        try:
            head = json.loads(text.split("\n", 1)[0])
            return head.get("o") or head.get("l") or "", head.get("t") or "", ""
        except (ValueError, AttributeError):
            return "", "", ""
    top = "\n".join(text[:3000].split("\n")[:5])
    found = [re.search(rf"^{name} (.+)$", top, re.M) for name in ("URL", "TITLE", "DATE")]
    url, title, date = (m[1].strip() if m else "" for m in found)
    return url or ((m := re.match(r"https?://\S+", text)) and m[0]) or "", title, date


def readable() -> list[Hit]:
    """给 similar.py：Zotero 的网页和 PDF，加上 Zotero 里没有的批次快照，只要正文。同一网址的批次快照只取最长的一份。"""
    items, _ = zotero_cache.load()
    done, todo = zotero_files()
    files = [path for path in {*done, *todo} if path.suffix.lower() in (".html", ".htm", ".pdf") and (not items or path.parent.name in items)]
    hits = []
    for path, text in prepare(files, zotero_urls(files, items)).items():
        _, item = parent_of(items, path.parent.name)
        hits.append(Hit(path, "zotero", text.read_text(encoding="utf-8"), item.get("url", ""), item.get("title", ""), item.get("date", ""), path.parent.name))
    seen, longest = {same(hit.url) for hit in hits if hit.url and hit.text}, {}
    done, todo = handoff_files(handoff())
    saved = {path: page for path in done if (page := path.with_suffix(".html")).exists()}  # 有网页的重新挑正文，文本只用来读网址
    texts = prepare([*todo, *saved.values()])
    for path in [*done, *todo]:
        text = done[path].read_text(encoding="utf-8", errors="ignore") if path in done else texts[path].read_text(encoding="utf-8")
        url, title, date = header(text)
        name = same(url)
        if not name or name in seen:  # 没有网址的多是工作文件，不是来源
            continue
        if path in saved:
            text = texts[saved[path]].read_text(encoding="utf-8") or text
        if name not in longest or len(text) > len(longest[name].text):
            longest[name] = Hit(path, "handoff", text, url, title, date)
    return hits + list(longest.values())


# 各属于哪一页

def page_names(folders: dict[str, list[str]]) -> dict[str, str]:
    """Zotero 文件夹对应的页面，只认 ggame_mac 下面的。"""
    def path(key: str) -> list[str]:
        parts = []
        while key in folders:
            name, key = folders[key]
            parts.append(name)
        return parts[::-1]

    paths = {key: path(key) for key in folders}
    return {key: "/".join(parts[1:]) for key, parts in paths.items() if parts[0] == "ggame_mac" and len(parts) > 1}


def evidence_pages(base: Path) -> dict[tuple[str, str], set[str]]:
    """（批次, 快照名）用在哪些页，从逐句依据里读。"""
    used: dict[tuple[str, str], set[str]] = {}
    for file in (base / "依据").glob("*.json"):
        try:
            rows = json.loads(file.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for row in rows if isinstance(rows, list) else ():
            if not isinstance(row, dict) or not isinstance(row.get("page"), str):
                continue
            for proof in row.get("ev") or ():
                if isinstance(proof, list) and proof and isinstance(proof[0], str):
                    used.setdefault((file.stem, proof[0]), set()).add(row["page"].removesuffix(".md"))
    return used


def evidence_of(path: Path, base: Path, used: dict[tuple[str, str], set[str]]) -> set[str]:
    batch = path.relative_to(base).parts[1].removesuffix("-快照文本")
    return set(used.get((batch, path.stem), ()))


def pages() -> dict[str, str]:
    docs = ROOT / "docs"
    return {str(f.relative_to(docs).with_suffix("")): f.read_text(encoding="utf-8") for f in sorted(docs.rglob("*.md"))}


def citations(texts: dict[str, str]) -> dict[str, set[str]]:
    """每个网址在哪些页里出现过。"""
    cited: dict[str, set[str]] = {}
    for page, text in texts.items():
        for url in set(CITED.findall(text)):
            cited.setdefault(same(url), set()).add(page)
    return cited
