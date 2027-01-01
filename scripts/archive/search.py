# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "pypdfium2>=4.30", "opencc>=1.1", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""在已有的资料里找来源：条目、本机 Zotero 的网页和 PDF、ggame-handoff 的批次快照，一次搜完。只读，不联网。

    uv run scripts/archive/search.py 网信办 约谈          几个词都要有，不分大小写和繁简
    uv run scripts/archive/search.py '下架|下線' VPN      用 | 隔开的有一个就行
    uv run scripts/archive/search.py '"App Store" 审核'   带空格的词用英文双引号括起来

    --in docs,zotero,handoff   只搜其中几处
    --page game/Steam          只看这一页引用过或存过的来源
    --limit 30                 最多列几条来源，默认 15
    --context 150              命中处前后各留多少字，默认 60
    --similar '一句话'         另外列出意思相近的来源，关键词搜不到、结果太少时用；可以只写这一项，不写关键词
    --unread                   只列出读不出文字的文件（打不开的、扫描的 PDF，空网页），不搜索

同一网址合并成一条，写出标题、日期、原网址、所属页面、命中的前后文和文件位置，PDF 写页码。
摘句里的手机号、证件号换成「〔号码〕」。引用前仍要打开原文看上下文。

没有现成文本的网页和 PDF，第一次会提取文字，存在 ~/.local/share/ggame-archive/search-text/，以后只处理新的。
文件不在本机的 Zotero 条目只能搜到标题。Zotero 没开时照样能搜，新存的可能没有标题和网址（见 zotero_cache.py）。
"""

from __future__ import annotations

import argparse
import functools
import itertools
import json
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import library  # noqa: E402
import zotero_cache  # noqa: E402
from library import Hit, same  # noqa: E402

PLACES = ("docs", "zotero", "handoff")
NEAR = 5  # 意思相近的列几条
NUMBER = re.compile(r"(?<!\d)(?:1[3-9]\d(?:[ -]?\d{4}){2}|\d{17}[\dXx])(?!\d)")
CODE = re.compile(r"[{};=<>\\]|\":")  # 样式表和脚本里才多的字符


@dataclass
class Source:
    """同一网址的所有命中。"""

    url: str = ""
    title: str = ""
    date: str = ""
    pages: set[str] = field(default_factory=set)
    hits: list[Hit] = field(default_factory=list)
    keys: list[str] = field(default_factory=list)
    score: float = 0

    @property
    def name(self) -> str:
        return same(self.url) or str(self.hits[0].path if self.hits else "")


@functools.cache
def converters() -> list:
    import opencc

    return [opencc.OpenCC(way) for way in ("t2s", "s2t", "s2twp", "s2hk")]


def variants(word: str) -> set[str]:
    return {word.lower()} | {converter.convert(word).lower() for converter in converters()}


def parse(words: list[str]) -> list[list[str]]:
    """每个词一组写法，组之间都要有，组内有一个就行。"""
    try:
        words = [part for word in words for part in (shlex.split(word) if '"' in word else word.split())]
    except ValueError as error:
        raise SystemExit("英文双引号没有成对") from error
    return [sorted(set().union(*map(variants, filter(None, word.split("|"))))) for word in words if word.strip("|")]


def matches(text: str, groups: list[list[str]]) -> bool:
    """text 要先转成小写。"""
    return all(any(word in text for word in group) for group in groups)


# 搜索

def read_matching(pairs: list[tuple[Path, Path]], groups: list[list[str]]) -> list[tuple[Path, str]]:
    wanted = [[word.encode() for word in group] for group in groups]

    def one(pair):
        try:
            body = pair[1].read_bytes()
        except OSError:
            return None
        low = body.lower()
        return (pair[0], body.decode("utf-8", "ignore")) if all(any(w in low for w in group) for group in wanted) else None

    with ThreadPoolExecutor(8) as pool:
        return [found for found in pool.map(one, pairs, chunksize=64) if found]


def describe(hits: list[Hit], groups: list[list[str]], items: dict[str, dict], owner: dict[str, str]) -> list[Hit]:
    """给 Zotero 的命中补上标题、日期、网址和所属页面，再加上只有标题对得上的，包括文件不在本机的。"""
    if not items:
        return hits
    out = []
    for hit in hits:
        if hit.key in items:  # 没有的在回收站里，或者已经删了
            fill(hit, *library.parent_of(items, hit.key), owner)
            out.append(hit)
    have = {hit.key for hit in out}
    for key, item in items.items() if groups else ():
        title = item.get("title", "").lower()
        if title and key not in have and "parentItem" not in item and matches(title, groups):
            fill(hit := Hit(Path(), "zotero", ""), key, item, owner)
            out.append(hit)
    return out


def fill(hit: Hit, key: str, item: dict, owner: dict[str, str]) -> None:
    hit.key, hit.title, hit.date, hit.url = key, item.get("title", ""), item.get("date", ""), item.get("url", "")
    hit.pages |= {owner[key] for key in item.get("collections", []) if key in owner}


def quote(text: str) -> str:
    return "…" + NUMBER.sub("〔号码〕", text) + "…"


def snippets(text: str, groups: list[list[str]], width: int, count: int = 2) -> list[str]:
    """挑不同的词离得最近的几处，避开样式表和脚本。"""
    text = library.HEAD.sub("", text)
    patterns = [re.compile("|".join(map(re.escape, group)), re.I) for group in groups]
    spots = sorted(m.span() for p in patterns for m in itertools.islice(p.finditer(text), 200))
    ranked = []
    for start, end in spots:
        left, right = max(0, start - width), end + width
        piece = text[left:right]
        ranked.append((sum(bool(p.search(piece)) for p in patterns) - len(CODE.findall(piece)) / 5, -start, left, right))
    chosen: list[tuple[int, int]] = []
    for _, _, left, right in sorted(ranked, reverse=True):
        if len(chosen) < count and all(right <= a or left >= b for a, b in chosen):
            chosen.append((left, right))
    paged = "\f" in text
    return [(f"第 {text.count(chr(12), 0, min(right, left + width)) + 1} 页：" if paged else "")
            + quote(" ".join(text[left:right].split())) for left, right in sorted(chosen)]


def merge(hits: list[Hit], cited: dict[str, set[str]], groups: list[list[str]]) -> list[Source]:
    sources: dict[str, Source] = {}
    for hit in hits:
        one = sources.setdefault(same(hit.url) or hit.key or str(hit.path), Source())
        one.url = one.url or hit.url
        if hit.where == "zotero":  # Zotero 的书目信息核对过，优先
            one.title, one.date, one.url = hit.title or one.title, hit.date or one.date, hit.url or one.url
            if hit.key and hit.key not in one.keys:
                one.keys.append(hit.key)
        one.title, one.date = one.title or hit.title, one.date or hit.date
        one.pages |= hit.pages
        if hit.text:
            one.hits.append(hit)
    for name, one in sources.items():
        one.pages |= cited.get(name, set())
        title = one.title.lower()
        best = max((hit.text.lower() for hit in one.hits), key=len, default="")
        near = max((sum(any(w in s.lower() for w in g) for g in groups) for s in snippets(best, groups, 60, 1)), default=0)
        one.score = (30 * matches(title, groups) + 10 * near / max(len(groups), 1)
                     + min(sum(best.count(w) for g in groups for w in g), 20) / 4 + 5 * bool(one.url) + 2 * bool(one.keys))
    return sorted(sources.values(), key=lambda s: (s.score, s.date), reverse=True)


def similar(question: str, limit: int) -> list[Hit]:
    """交给 similar.py 另开进程，平时搜索就不用装那些很大的依赖。"""
    script = Path(__file__).with_name("similar.py")
    result = subprocess.run(["uv", "run", "-q", str(script), "--ask", question, "--limit", str(limit)], stdout=subprocess.PIPE, text=True)
    if result.returncode:
        raise SystemExit("按意思找没有成功，原因见上面")
    return [Hit(Path(row["path"]), row["where"], row["text"], row["url"], row["title"], row["date"], row["key"]) for row in json.loads(result.stdout)]


# 打印

def show(number: int, one: Source, said: list[str]) -> None:
    print(f"\n{number}. {NUMBER.sub('〔号码〕', one.title) or '（没有标题）'}　{one.date or '日期不明'}")
    print(f"    {one.url or '（没有记下网址）'}")
    print(f"    页面：{'、'.join(sorted(one.pages)) or '没有页面引用'}" + (f"　Zotero：{'、'.join(one.keys)}" if one.keys else ""))
    print(*("    " + s for s in said), sep="\n")
    files = list({hit.path.name: hit.path for hit in one.hits}.values())  # 依据和工作区里常有同一份
    print(*(f"    文件：{path}" for path in files[:2]), sep="\n", end="\n" if files else "")
    if len(files) > 2:
        print(f"    另有 {len(files) - 2} 份")


def show_pages(docs: dict[str, str], groups: list[list[str]], limit: int, context: int) -> None:
    found = [(page, text) for page, text in docs.items() if matches(text.lower(), groups)]
    found.sort(key=lambda pair: sum(pair[1].lower().count(w) for g in groups for w in g), reverse=True)
    print(f"# 条目：{len(found)} 页")
    for page, text in found[:limit]:
        print(f"\n{page}　docs/{page}.md")
        print(*("    " + s for s in snippets(text, groups, context, 1)), sep="\n")
    if len(found) > limit:
        print("\n还有：" + "、".join(page for page, _ in found[limit:limit + 40]))


def show_sources(sources: list[Source], groups: list[list[str]], limit: int, context: int) -> None:
    print(f"\n# 来源：{len(sources)} 条" + (f"，列出前 {limit} 条，多加一个词或用 --limit 看别的" if len(sources) > limit else ""))
    for number, one in enumerate(sources[:limit], 1):
        said: list[str] = []
        for hit in one.hits:
            said += [s for s in snippets(hit.text, groups, context) if s not in said]
        show(number, one, said[:2] or ["只有标题对得上，正文没有这些词，或者文件不在本机"])


def show_similar(sources: list[Source], order: dict[int, int], context: int) -> None:
    """order 是每个命中的名次。"""
    print("\n# 意思相近：上面没有的前几条，常有不相关的，自己判断")
    for number, one in enumerate(sorted(sources, key=lambda s: min(order[id(hit)] for hit in s.hits))[:NEAR], 1):
        first = min(one.hits, key=lambda hit: order[id(hit)])
        show(number, one, [quote(first.text[:context * 3])])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("words", nargs="*")
    parser.add_argument("--in", dest="places", default=",".join(PLACES))
    parser.add_argument("--page", default="")
    parser.add_argument("--limit", type=int, default=15)
    parser.add_argument("--context", type=int, default=60)
    parser.add_argument("--similar", default="")
    parser.add_argument("--unread", action="store_true")
    args = parser.parse_args()
    places = args.places.split(",")
    if not set(places) <= set(PLACES):
        parser.error(f"--in 只能写 {'、'.join(PLACES)}，用英文逗号隔开")
    groups = parse(args.words)
    if not groups and not args.unread and not args.similar:
        parser.error("写上要找的词")
    only = args.page.removeprefix("docs/").removesuffix(".md")
    wanted = {only, f"备用/{only}"} if only else set()  # 备用资料见 spare.py

    base = library.handoff()
    found = {"zotero": library.zotero_files() if "zotero" in places else ({}, []),
             "handoff": library.handoff_files(base) if "handoff" in places else ({}, [])}
    items, folders = zotero_cache.load() if "zotero" in places else ({}, {})
    texts = {where: done | library.prepare(todo, library.zotero_urls(todo, items)) for where, (done, todo) in found.items()}
    unread = [path for where, (_, todo) in found.items() for path in todo if not texts[where][path].stat().st_size]
    if args.unread:
        print(*unread, sep="\n")
        return 0

    docs, owner = library.pages(), library.page_names(folders)
    cited, used = library.citations(docs), library.evidence_pages(base) if "handoff" in places else {}

    def collect(hits: list[Hit], groups: list[list[str]]) -> list[Source]:
        """补上书目和所属页面，合并成来源，只留 --page 要的。"""
        for hit in hits:
            if hit.where == "handoff":
                hit.pages |= library.evidence_of(hit.path, base, used)
        zotero = describe([hit for hit in hits if hit.where == "zotero"], groups, items, owner)
        sources = merge(zotero + [hit for hit in hits if hit.where == "handoff"], cited, groups)
        return [one for one in sources if not wanted or wanted & one.pages]

    listed: set[str] = set()
    if groups:
        show_pages({page: text for page, text in docs.items() if "docs" in places and (not only or page == only)}, groups, args.limit, args.context)
        hits = [Hit(path, "zotero", text, key=path.parent.name) for path, text in read_matching(list(texts["zotero"].items()), groups)]
        hits += [Hit(path, "handoff", text, *library.header(text)) for path, text in read_matching(list(texts["handoff"].items()), groups)]
        sources = collect(hits, groups)
        show_sources(sources, groups, args.limit, args.context)
        listed = {one.name for one in sources[:args.limit]}
    if args.similar:
        # 只看一页或一处时，合条件的可能排在很后面，要全部排一遍再挑
        near = [hit for hit in similar(args.similar, 40 if not only and {"zotero", "handoff"} <= set(places) else 100_000) if hit.where in places]
        order = {id(hit): n for n, hit in enumerate(near)}
        show_similar([one for one in collect(near, []) if one.hits and one.name not in listed], order, args.context)
    if unread and groups:
        print(f"\n有 {len(unread)} 个文件读不出文字，没有搜到，用 --unread 列出。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
