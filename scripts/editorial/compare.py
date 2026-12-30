"""对照两个提交里的条目，找出改写时丢掉或改淡的内容。结果是线索，要逐条看。

用法：python3 scripts/editorial/compare.py 旧提交 [新提交] [--only 来源|引文|注释|限定词|旧说法] [--page 路径关键词]

来源    旧页有、新站点任何页面都没有的网址和存档快照
引文    旧页提示框里的原文，新文档里找不到
注释    旧页 HTML 注释里的内容，新页里找不到（写成正文的、技术注释会误报）
限定词  改动较大的页里新增的「据说」「可能」等句子；加 --page 时小改动的页也列出
旧说法  旧句里的说法、「封锁」一类的词、引语、小数，新页里找不到。
        在依据 JSON 里登记 {"page": "板块/页面", "old": "旧句开头或其中一段", "why": "去向"}，
        再用 --evidence 指明这份 JSON，写过去向的就不再列出。old 至少写 6 个字

新提交默认是 HEAD。平时用 check.py，它会把没提交的改动也算进去。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import urllib.parse as U
from pathlib import Path


def git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace", check=True).stdout


def show(commit: str, path: str) -> str:
    """这个提交里的文件，没有时返回空字符串。"""
    return subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, text=True, errors="replace").stdout if path else ""


def changed(old: str, new: str, kinds: str, key: str = "") -> list[str]:
    names = git("diff", "--no-renames", "--name-only", f"--diff-filter={kinds}", old, new, "--", "docs").splitlines()
    return [p for p in names if p.endswith(".md") and key in p]


def moved(path: str, config: str) -> str:
    """并走或改名的页，按 mkdocs.yml 的重定向找现在的位置。没有重定向时返回空字符串。"""
    seen = set()
    while (rule := re.search(rf'^\s*"?{re.escape(path[5:])}"?: *"?([^"#\n]+\.md)', config, re.M)) and path not in seen:
        seen.add(path)
        path = "docs/" + rule[1]
    return path if seen else ""


def everything(commit: str) -> str:
    return git("grep", "-h", "", commit, "--", "docs/*.md")


def missing(needle: str, *haystacks: str, size: int, step: int) -> bool:
    """按短片段比对：一半以上的片段都找不到，才算丢了。"""
    grams = [needle[i:i + size] for i in range(0, len(needle) - size + 1, step)]
    return sum(all(g not in h for h in haystacks) for g in grams) / len(grams) > .5


# ---------- 来源 ----------

def norm_url(u: str) -> str:
    u = re.sub(r"^https?://web\.archive\.org/(?:web/|save/)?\d*(?:id_|if_)?/?", "", u)
    u = re.sub(r"^https?://archive\.(?:today|ph|is|md|li|vn|fo)/[\d.\-]+/", "", u)
    u = re.sub(r"^https?://", "", U.unquote(u)).rstrip("/")
    u = u.replace("old.reddit", "reddit").replace("mobile.twitter", "twitter")
    return re.sub(r"#.*|\?(?:utm|s=|t=).*", "", u).lower()


def urls(text: str) -> list[str]:
    return re.findall(r'https?://[^\s"<>\]]+?(?=\)[\s,，。.）\]》」*]|\)$|"|\s|$|>|\]\()', text, re.M)


def sources(old: str, new: str, key: str = "") -> int:
    text = everything(new)
    have, blob, found = {norm_url(u) for u in urls(text)}, U.unquote(text).lower(), 0
    for path in changed(old, new, "MD", key):
        lines = show(old, path).split("\n")
        for line in dict.fromkeys(lines):
            all_urls = [u for u in urls(line) if "media.gledos" not in u]
            lost = [u for u in all_urls if norm_url(u) not in have and norm_url(u) not in blob]
            # 同一行还留着原网址，只少了存档网址时，由下面按快照编号查
            if lost and (len(lost) == len(all_urls) or any("archive" not in u for u in lost)):
                found += 1
                print(f"[{path[5:]}]", line.strip()[:420])
        for line in lines:
            for m in re.finditer(r"archive\.(?:today|ph|is|md|li|vn|fo)/([0-9A-Za-z]{5})\b(?![\d.])|web\.archive\.org/web/(\d{14})", line):
                if (m[1] or m[2]) not in text:
                    found += 1
                    print(f"[{path[5:]}] 缺存档 {m[1] or m[2]}", line.strip()[:300])
    return found


# ---------- 引文 ----------

def norm_quote(s: str) -> str:
    s = re.sub(r"\[\^[^\]]+\]|\]\([^)]*\)|<[^>]+>|https?://\S+|\{[^}]*\}", "", s)
    return re.sub(r"[\W_]+", "", s).lower()


def quotes(old: str, new: str, key: str = "") -> int:
    site, found = norm_quote(everything(new)), 0
    for path in changed(old, new, "MD", key):
        here, lost = norm_quote(show(new, path)), []
        for line in re.sub(r"<!--.*?-->", "", show(old, path), flags=re.S).splitlines():
            if not line.startswith(">") or re.match(r">\s*\[!|>\s*\|", line) or "![" in line:
                continue
            if re.match(r">\s*([+*-]\s+)?.{0,40}\[.*\]\(http", line):    # 相关链接，由「来源」查
                continue
            k = norm_quote(line[1:])
            if len(k) >= 14 and missing(k, here, site, size=10, step=5):
                lost.append(line)
        if lost:
            found += len(lost)
            print(f"== {path[5:-3]}　{len(lost)} 行")
            for line in lost:
                print("  ", line[:160])
    return found


# ---------- 注释 ----------

def comments(old: str, new: str, key: str = "") -> int:
    norm, found = (lambda s: re.sub(r"[\W_]+", "", re.sub(r"https?://\S+", "", s)).lower()), 0
    for path in changed(old, new, "M", key):
        if path.startswith("docs/mkdocs"):
            continue
        here = norm(show(new, path))
        for c in re.findall(r"<!--(.*?)-->", show(old, path), re.S):
            k = norm(c)
            if len(k) >= 12 and missing(k, here, size=8, step=4):
                found += 1
                print(f"[{path[5:-3]}] {len(k)} 字", re.sub(r"\s+", " ", c)[:260])
    return found


# ---------- 限定词 ----------

HEDGE = re.compile(r"据说|据称|可能|疑似|似乎|有网友|有用户|有人说|有玩家|网友说|编者记录|编者当时|编者观察|没有找到|未能找到|没有查到|无法确认|无法证实|真实性")


def hedges(old: str, new: str, key: str = "") -> int:
    body = lambda t: re.sub(r"^\[\^.*$", "", re.sub(r"<!--.*?-->", "", t, flags=re.S), flags=re.M)
    found = 0
    for path in changed(old, new, "M", key):
        added, removed, _ = git("diff", "--no-renames", "--numstat", old, new, "--", path).split("\t")
        if path.startswith("docs/mkdocs") or (int(added) + int(removed) < 40 and not key):
            continue
        before, after = body(show(old, path)), body(show(new, path))
        fresh = [s.strip() for s in re.split(r"(?<=[。！？])|\n", after) if HEDGE.search(s) and s.strip() not in before]
        if fresh:
            found += len(fresh)
            print(f"== {path[5:-3]}")
            for s in fresh:
                print("  ", s[:300])
    return found


# ---------- 旧说法 ----------

# 旧句有、新页没有这些词时，多半是把肯定的说法改淡了
STRONG = ("GFW", "封锁", "劫持", "攻击", "限制", "删除", "审查", "一直", "依然", "仍然", "官方", "大陆")


def prose(text: str) -> tuple[str, list[str], list[str]]:
    """摘要，正文和小标题的各行，脚注各行。去掉注释、信息框、提示框、代码和相关链接。"""
    text = re.sub(r"<!--.*?-->|^```.*?^```", "", text, flags=re.S | re.M)
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    summary = re.search(r'^description:\s*"?(.*?)"?$', front[1], re.M) if front else None
    lines = text[front.end():].splitlines() if front else text.splitlines()
    body = []
    for line in lines:
        # 「> 」由「引文」查，只有链接的列表项由「来源」查
        if not re.match(r"\s*(?:>|\||\[[^\]]+\]:|[+*-]\s+(?:!?\[[^\]]*\]\([^)]*\)\S{0,8}|相关链接)$|!\[)", line):
            body.append(line)
    return summary[1] if summary else "", body, [line.strip() for line in lines if re.match(r"\s*\[\^[^\]]+\]:", line)]


def plain(text: str) -> str:
    """去掉脚注标签、网址和属性，留下读者看见的字。"""
    text = re.sub(r"\[\^[^\]]+\]|\]\([^)]*\)|\]\[[^\]]*\]|<[^>]+>|https?://\S+|\{[^}]*\}", "", text)
    return re.sub(r"!?\[", "", text).strip()


def squash(text: str) -> str:
    return re.sub(r"[\W_]+", "", text).lower().replace("帐", "账")


def lost_claims(before: str, after: str) -> list[tuple[str, str]]:
    """旧句，以及它的哪一部分在新页里找不到。"""
    summary, body, notes = prose(before)
    new_summary, new_body, _ = prose(after)
    page, whole = squash(plain("\n".join(new_body))), squash(plain(after))
    out = []
    for line in [summary, *body]:
        heading = line.startswith("#")
        # 正文里的说法只剩摘要里有，也算丢了
        kept = page + squash(new_summary) if line is summary else page
        for sentence in re.split(r"(?<=[。！？])", plain(line.lstrip("#"))):
            if len(squash(sentence)) < 4:
                continue
            gone = []
            for clause in [] if heading else re.split(r"[，、；。：:！？|「」（）()]", sentence):
                k = squash(clause)
                if len(k) < 3 or re.fullmatch(r"[\d年月日]+", k):
                    continue
                pairs = [k[i:i + 2] for i in range(len(k) - 1)]
                if sum(x not in whole for x in pairs) >= len(pairs) / 2:
                    gone.append(clause.strip())
            gone += [w for w in STRONG if w in sentence and squash(w) not in kept and not any(w in g for g in gone)]
            gone += [q for q in re.findall(r"「([^」]{5,})」", sentence) if squash(q) not in whole and not any(q in g or g in q for g in gone)]
            gone += [n for n in re.findall(r"(?<![\d.])\d+\.\d+(?![\d.])", sentence) if n not in after]
            if gone:
                out.append((sentence.strip(), "、".join(gone)))
    for line in notes:      # 脚注里写在来源前面的说明和附言。作者用半角逗号隔开，说明用全角
        lead = re.sub(r"[^，]*,\s*$", "", re.match(r"\[\^[^\]]+\]:\s*([^\[《<]*)", line)[1])
        for remark in [lead] + re.findall(r"附言：([^（(]+)", line):
            k = squash(plain(remark))
            if len(k) >= 6 and missing(k, whole, size=min(6, len(k)), step=3):
                out.append((plain(line.split(":", 1)[1]) or line, "脚注里的说明：" + plain(remark)))
    return out


def settled(evidence: str) -> dict[str, list[str]]:
    """依据 JSON 里写过去向的旧句，按页分。不到 6 个字的不算，免得一条盖掉好几句。"""
    told: dict[str, list[str]] = {}
    for e in json.loads(Path(evidence).read_text(encoding="utf-8")) if evidence else []:
        part = squash(plain(e.get("old", "")))
        if e.get("why") and len(part) >= 6:
            told.setdefault(e["page"], []).append(part)
    return told


def claims(old: str, new: str, key: str = "", evidence: str = "") -> int:
    told, config, found = settled(evidence), show(new, "mkdocs.yml"), 0
    for path in changed(old, new, "MD", key):
        if path.startswith("docs/mkdocs"):
            continue
        rows = lost_claims(show(old, path), show(new, path) or show(new, moved(path, config)))
        left = [r for r in rows if not any(t in squash(r[0]) for t in told.get(path[5:-3], []))]
        if rows:
            found += len(left)
            print(f"== {path[5:-3]}" + (f"　另有 {len(rows) - len(left)} 句写过去向" if len(left) < len(rows) else ""))
            for sentence, gone in left:
                print(f"   {sentence[:160]}\n      找不到：{gone[:120]}")
    return found


CHECKS = {"来源": sources, "引文": quotes, "注释": comments, "限定词": hedges, "旧说法": claims}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new", nargs="?", default="HEAD")
    ap.add_argument("--only", choices=CHECKS)
    ap.add_argument("--page", default="")
    ap.add_argument("--evidence", default="", help="依据 JSON，「旧说法」跳过里面写过去向的旧句")
    a = ap.parse_args()
    for name, check in CHECKS.items():
        if a.only in (None, name):
            extra = [a.evidence] if check is claims else []
            print(f"{name}：{check(a.old, a.new, a.page, *extra)} 处要看")


if __name__ == "__main__":
    main()
