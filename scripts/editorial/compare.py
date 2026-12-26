"""对照两个提交里的条目，找出改写时丢掉或改淡的内容。结果是线索，要逐条看。

用法：python3 scripts/editorial/compare.py 旧提交 [新提交] [--only 来源|引文|注释|限定词] [--page 路径关键词]

来源    旧页有、新站点任何页面都没有的网址和存档快照
引文    旧页提示框里的原文，新文档里找不到
注释    旧页 HTML 注释里的内容，新页里找不到（写成正文的、技术注释会误报）
限定词  改动较大的页里新增的「据说」「可能」等句子；加 --page 时小改动的页也列出

新提交默认是 HEAD。平时用 check.py，它会把没提交的改动也算进去。
"""

from __future__ import annotations

import argparse
import re
import subprocess
import urllib.parse as U


def git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace", check=True).stdout


def show(commit: str, path: str) -> str:
    """这个提交里的文件，没有时返回空字符串。"""
    return subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, text=True, errors="replace").stdout


def changed(old: str, new: str, kinds: str, key: str = "") -> list[str]:
    names = git("diff", "--no-renames", "--name-only", f"--diff-filter={kinds}", old, new, "--", "docs").splitlines()
    return [p for p in names if p.endswith(".md") and key in p]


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


CHECKS = {"来源": sources, "引文": quotes, "注释": comments, "限定词": hedges}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new", nargs="?", default="HEAD")
    ap.add_argument("--only", choices=CHECKS)
    ap.add_argument("--page", default="")
    a = ap.parse_args()
    for name, check in CHECKS.items():
        if a.only in (None, name):
            print(f"{name}：{check(a.old, a.new, a.page)} 处要看")


if __name__ == "__main__":
    main()
