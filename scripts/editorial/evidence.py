"""核对条目依据。在工作树根目录运行，平时用 check.py。

用法：python3 scripts/editorial/evidence.py 依据.json 快照文本目录… [--base 起点提交] [--qwen]

依据存在仓库外：[{"page": "板块/页面", "text": "条目里的句子", "ev": [["快照名", "摘句"], …]}, …]
动笔前先备料，同样的格式，只是还没有 text：{"page": …, "who": "谁说的", "limit": "原文的限定", "ev": …}，写进正文时补上 text
旧稿里不再写的说法也登记在这里：{"page": "板块/页面", "old": "旧句开头或其中一段", "why": "去向"}

1. 每句仍在条目里，每条摘句逐字出现在快照文本里
2. 句中的数字能在摘句、快照名或快照开头的网址、标题、日期里找到
3. 直角引号里的话能在摘句里找到
4. 没登记依据的句子。段落有脚注时，只列整句都没登记过的新句；表格、引文和提示框不查
5. 给了 --base：旧快照的参照日期换新了，依据里却没有引用过这份快照。
   没重新读到就保留旧日期；引的话不在这份快照里，就要补存
6. --qwen：本机 Qwen 逐句判断有没有说过头（eco 关着时跳过）
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

sys.path += [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import eco  # noqa: E402
from compare import moved, show  # noqa: E402

MONTHS = "january february march april may june july august september october november december".split()
DIGITS = {c: i for i, c in enumerate("〇一二三四五六七八九")} | {"零": 0, "两": 2}
# 14 位时间，或 Archive Today 的时间和五位短码
SNAPSHOT = re.compile(r"web\.archive\.org/web/(\d{14})|archive\.(?:today|ph|is|md|li|vn|fo)/(?:(\d{4}\.\d\d\.\d\d-\d{6})/|([0-9A-Za-z]{5})\b)")

squeeze = lambda s: re.sub(r"[\s\u200b]+", "", s)
unquoted = lambda s: re.sub(r"[「」『』“”‘’\"'《》〈〉]", "", squeeze(s))
bare = lambda s: re.sub(r"\[\^[^\]]+\]", "", re.sub(r"\]\([^)]*\)", "", s)).replace("[", "")
letters = lambda s: re.sub(r"[\W_]+", "", bare(s))


def chinese(text: str) -> int:
    """二〇二二、十四、二十三这样的数。"""
    if "十" not in text:
        return int("".join(str(DIGITS[c]) for c in text))
    tens, ones = text.split("十", 1)
    return (DIGITS[tens] if tens else 1) * 10 + (DIGITS[ones] if ones else 0)


def numbers(text: str) -> set[str]:
    """文字里写到的数字，英文月份、汉字数字和连写的日期也算。"""
    found = set(re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)))
    found |= {part for n in list(found) if len(n) in (8, 14) for part in (n[:4], n[4:6], n[6:8])}
    found |= {str(i) for i, m in enumerate(MONTHS, 1) if re.search(rf"\b({m}|{m[:3]}|{m[:4]})\b", text, re.I)}
    for n in re.findall(r"([〇零一二三四五六七八九]{2,4}|[一二两三四五六七八九]?十?[一二三四五六七八九]?)(?=[年月日号时点个名次条])", text):
        if n:
            found.add(str(chinese(n)))
    return {n.lstrip("0") or "0" for n in found}


def heading(text: str) -> str:
    """快照文本开头写着网址、标题和日期的几行。"""
    return "\n".join(line for line in text[:600].splitlines()[:6] if re.match(r"(?:URL|TITLE|DATE|AUTHOR)\b|\{", line))


def unregistered(page: str, registered: str) -> list[tuple[str, bool]]:
    """没登记依据的句子，和所在段落有没有脚注。有脚注的，只要有连着 8 个字登记过就不算。"""
    text = re.sub(r"\A---\n.*?\n---\n|<!--.*?-->|^```.*?^```", "", page, flags=re.S | re.M)
    out = []
    for block in re.split(r"\n\s*\n", text):
        noted = "[^" in block
        if re.match(r"\s*(?:[>#|!<]|\[[^\]]+\]:)" if noted else r"\s*(?:[>#|!<+]|\[[^\]]+\]:)", block):
            continue
        for s in re.findall(r"[^。！？\n]+[。！？]", block):
            own = letters(s)
            if len(own) >= 8 and not (any(own[i:i + 8] in registered for i in range(len(own) - 7)) if noted else own in registered):
                out.append((s.strip(), noted))
    return out


def dated(page: str) -> dict[str, tuple[str, str]]:
    """脚注里的快照 → (脚注标签, 参照日期)。"""
    found = {}
    for line in page.splitlines():
        label, day = re.match(r"\s*(\[\^[^\]]+\]):", line), re.search(r"参照:? ?(\d{4}-\d\d-\d\d)", line)
        if label and day:
            found |= {"".join(m): (label[1], day[1]) for m in SNAPSHOT.findall(line)}
    return found


class Evidence:
    def __init__(self, listing: str, folders: list[str]):
        entries = json.loads(Path(listing).read_text(encoding="utf-8"))
        self.entries = [e for e in entries if "text" in e]
        self.cards = [e for e in entries if "text" not in e and "old" not in e]    # 备了料，还没写进正文
        self.folders = [Path(f) for f in folders]
        self.found = 0

    @cache
    def source(self, name: str) -> str:
        for folder in self.folders:
            path = folder / (name if "." in name else name + ".txt")
            if path.exists():
                return path.read_text(encoding="utf-8", errors="replace")
        self.say(name, "依据里写了这份快照，却找不到文本")
        return ""

    @cache
    def heads(self) -> list[tuple[str, str, int]]:
        """各份快照文本的文件名、开头和字数。"""
        files = dict.fromkeys(f for folder in self.folders for f in sorted(folder.rglob("*.txt")) if f.stat().st_size < 3_000_000)
        texts = [(f.stem, f.read_text(encoding="utf-8", errors="replace")) for f in files]
        return [(name, text[:600], len(text)) for name, text in texts]

    def say(self, page: str, message: str, sentence: str = "") -> None:
        self.found += 1
        print(f"✗ {page}｜{message}" + (f"\n    {bare(sentence)[:90]}" if sentence else ""))

    def quoted(self, e: dict, text: str) -> None:
        for name, quote in e.get("ev", []):
            if squeeze(quote) not in squeeze(self.source(name)):
                self.say(e["page"], f"摘句不在快照 {name}：{quote[:40]}", text)

    def sentence(self, e: dict, page: str) -> None:
        text, quotes = bare(e["text"]), [q for _, q in e["ev"]]
        if unquoted(text) not in unquoted(bare(page)):
            self.say(e["page"], "句子已不在条目里（改过就要更新依据）", text)
        self.quoted(e, text)
        known = numbers("\n".join(quotes + [name for name, _ in e["ev"]] + [heading(self.source(name)) for name, _ in e["ev"]]))
        if lost := [n for n in re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)) if (n.lstrip("0") or "0") not in known]:
            self.say(e["page"], f"数字没有依据：{lost}", text)
        for quote in re.findall(r"「([^」]{5,})」", text):
            if unquoted(quote) not in unquoted("".join(quotes)):
                self.say(e["page"], f"引语与原文不同：{quote[:40]}", text)

    def page(self, name: str, now: str, before: str) -> None:
        entries = [e for e in self.entries if e["page"] == name]
        old = letters(before)
        for s, noted in unregistered(now, "\n".join(letters(e["text"]) for e in entries)):
            kept = letters(s) in old
            if noted:
                if not kept:
                    self.say(name, "段落有脚注，这句却没登记依据", s)
                continue
            self.say(name, "没有脚注，也没登记依据" + ("（旧稿原句，找不到来源也保留，在记录里写明）" if kept else ""), s)
        cited, past = {source for e in entries for source, _ in e["ev"]}, dated(before)
        for key, (label, day) in dated(now).items():
            if key not in past or past[key][1] == day:
                continue
            copies = [(stem, size) for stem, head, size in self.heads() if key in stem or key in head]
            if not any(key in c for c in cited) and not cited & {stem for stem, _ in copies}:
                local = "、".join(f"{stem} {size} 字" for stem, size in dict(copies).items()) or "没有"
                self.say(name, f"{label} 参照日期 {past[key][1]} 改成 {day}，依据却没有引用快照 {key}（快照文本目录里：{local}）")


def ask(e: dict) -> str:
    prompt = ("判断【句子】是否完全被【原文摘句】支持。只看有没有编造、夸大、张冠李戴、因果或时间弄错；省略细节、简繁转换、同义改写都算支持。"
              "支持就只答「支持」；否则答「存疑：」加一句理由。\n【句子】" + bare(e["text"]) + "\n【原文摘句】\n" + "\n".join("- " + q for _, q in e["ev"]))
    try:
        return subprocess.run(["qwen4-ask", prompt], capture_output=True, text=True, timeout=50).stdout.strip().replace("\n", " ").replace("*", "")
    except subprocess.TimeoutExpired:
        return "超时，没有判断"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("listing")
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--base", default="")
    ap.add_argument("--qwen", action="store_true")
    a = ap.parse_args()
    checker, config = Evidence(a.listing, a.folders), Path("mkdocs.yml").read_text(encoding="utf-8")
    pages: dict[str, list[str]] = {}    # 现在的页 → 依据里写的页名，并页时有几个
    for name in dict.fromkeys(e["page"] for e in checker.entries):
        path = f"docs/{name}.md"
        path = path if Path(path).exists() else moved(path, config)
        if path:
            pages.setdefault(path[5:-3], []).append(name)
        else:
            checker.say(name, "页面不在了，也没有重定向，没有核对")
    for name, names in pages.items():
        now = Path("docs", name + ".md").read_text(encoding="utf-8")
        for e in checker.entries:
            if e["page"] in names:
                e["page"] = name
                checker.sentence(e, now)
        checker.page(name, now, "\n".join(show(a.base, f"docs/{n}.md") for n in dict.fromkeys([name, *names])) if a.base else "")
    for e in checker.cards:
        checker.quoted(e, "")
    print(f"机器核对：{len(checker.entries)} 句，{sum(len(e['ev']) for e in checker.entries)} 条摘句，{checker.found} 处要看")
    if checker.cards:
        print(f"备料：{len(checker.cards)} 条没写进正文。写了的补上 text，没用的留着")
    if a.qwen and not eco.enabled():
        print(f"Qwen：{eco.OFF}，没有逐句判断，改由子 agent 核对")
    elif a.qwen:
        with ThreadPoolExecutor(2) as pool:
            doubts = [(e, r) for e, r in zip(checker.entries, pool.map(ask, checker.entries)) if not r.startswith("支持")]
        for e, r in doubts:
            print(f"? {e['page']}｜{bare(e['text'])[:70]}\n    {r[:200]}")
        print(f"Qwen：{len(checker.entries)} 句，{len(doubts)} 句存疑")


if __name__ == "__main__":
    main()
