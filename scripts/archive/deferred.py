"""读「待存档.md」，并把存好的链接补进页面里已有的脚注。由 batch.py --list 调用。

清单一页一节，标题写「板块／页面」或 docs/ 下的路径，一条一行，脚注标签在前、原网址在后：

    ## 软件／友加
    +   [^23943] https://www.cac.gov.cn/2014-10/29/c_1113023943.htm — 新来源
    +   [^app] **优先** https://apps.apple.com/cn/app/id1354304906 — 上架状态会变 `--fresh`
    +   相关链接 https://cn.technode.com/post/2014-10-29/from-qvod-to-youjia/ — 新来源

没有要存的写「无」。反引号里以 -- 开头的，是另外交给 archive.py 的选项。
"""

from __future__ import annotations

import hashlib
import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path

RELATED = "相关链接"
FILLED, ALREADY = "已补上存档链接", "页面里已有存档链接"
DONE = (FILLED, ALREADY)

HEADING = re.compile(r"#{2,}\s+(.+)")
ITEM = re.compile(r"\s*[-+*]\s+(.*)")
URL = re.compile(r"https?://[^\s<>`「」《》，。；、]+")
LABEL = re.compile(r"\[\^([^\]]+)\]")
OPTIONS = re.compile(r"`(--[^`]+)`")
TARGET = r"\(((?:[^()\s]|\([^()\s]*\))+)(?: \"[^\"]+\")?\)"  # 网址里可以有成对的括号
FIRST_LINK = re.compile(rf"\]{TARGET}")
SNAPSHOTS = re.compile(rf"\[(?:Internet Archive|Archive Today)\]{TARGET}")
ACCESSED = re.compile(rf"（参照 [\d-]*((?:, \[[^\]]+\]{TARGET})*)）")
SAVED = re.compile(r"^  这次存下：(.*)$", re.M)  # archive.py 打印的，第一行是来源本身，后面的是附件
DATED = r"^{}:.*?, (\d{{4}}(?:-\d\d){{0,2}})(?: \d\d:\d\d)?\.（参照"  # 脚注里来源自己的日期


@dataclass
class Job:
    page: str
    url: str
    folder: Path
    urgent: bool = False
    options: str = ""
    labels: list[str] = field(default_factory=list)
    dates: dict[str, str] = field(default_factory=dict)  # 脚注标签 → 它引的内容的日期

    @property
    def key(self) -> str:
        """日志的文件名。清单改了顺序、标签也不变，重跑时才认得出已经存过。"""
        page = re.sub(r"[^\w-]", "_", self.page.removeprefix("docs/").removesuffix(".md"))
        return f"{page}-{hashlib.sha1(self.url.encode()).hexdigest()[:8]}"

    @property
    def since(self) -> str:
        """旧快照不能早于这一天。"""
        return max(self.dates.values(), default="")

    @property
    def rest(self) -> str:
        related = " --related" if self.labels == [RELATED] else ""
        since = f" --since {self.since}" if self.since else ""
        return shlex.quote(self.url) + related + since + (f" {self.options}" if self.options else "")


def title(page: Path) -> str:
    found = re.search(r"^title:\s*(.+?)\s*$", page.read_text(encoding="utf-8"), re.M)
    return found[1].strip("\"'") if found else ""


def find_page(heading: str) -> str:
    """「软件／友加」「software/友加」「docs/software/友加.md」→ docs/software/友加.md；找不到时返回空。"""
    name = heading.strip().strip("`").removeprefix("docs/").removesuffix(".md")
    if (page := Path("docs") / f"{name}.md").is_file():
        return page.as_posix()
    board, _, name = (part.strip() for part in name.replace("／", "/").partition("/"))
    for index in sorted(Path("docs").glob("*/index.md")):
        if board not in (index.parent.name, title(index)):
            continue
        if name in ("", "首页"):
            return index.as_posix()
        if (page := index.parent / f"{name}.md").is_file():
            return page.as_posix()
        same = [page for page in sorted(index.parent.rglob("*.md")) if title(page) == name]
        if len(same) == 1:
            return same[0].as_posix()
    return ""


def read(lists: list[Path]) -> tuple[list[Job], list[str]]:
    """返回要存的（优先的在前）和读不懂的行。同一页的同一网址只存一次。"""
    jobs: dict[tuple[str, str], Job] = {}
    problems = []
    for source in lists:
        if not source.is_file():
            problems.append(f"没有这个清单：{source}")
            continue
        heading = page = ""
        for number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
            if found := HEADING.match(line):
                heading, page = found[1], find_page(found[1])
                continue
            item = ITEM.match(line)
            if not item or item[1].strip(" 。") == "无":
                continue
            text, url = item[1], URL.search(item[1])
            before = text[:url.start()] if url else text
            label = LABEL.search(before)
            name = f"[^{label[1]}]" if label else RELATED if RELATED in before else ""
            where = f"{source}:{number}"
            if not url or not name:
                problems.append(f"{where} 要写成「[^标签] 网址」或「{RELATED} 网址」：{text}")
            elif not page:
                problems.append(f"{where} 当前工作树里找不到「{heading or '（没有写页面）'}」这一页")
            elif label and f"\n{name}:" not in Path(page).read_text(encoding="utf-8"):
                problems.append(f"{where} {page} 里没有脚注 {name}，看看是不是在写了这一页的工作树里")
            else:
                address = url[0].rstrip(")") if url[0].count(")") > url[0].count("(") else url[0]
                job = jobs.setdefault((page, address), Job(page, address, source.parent / f"{source.stem}-结果"))
                job.urgent |= bool(re.search("优先(?!级)", text.replace(url[0], "")))
                job.options = job.options or " ".join(OPTIONS.findall(text))
                if name not in job.labels:
                    job.labels.append(name)
                if label and (dated := re.search(DATED.format(re.escape(name)), Path(page).read_text(encoding="utf-8"), re.M)):
                    job.dates[name] = dated[1]
    return sorted(jobs.values(), key=lambda job: not job.urgent), problems


def saved(log: str, footnote: str, label: str) -> list[str]:
    """这次真正存下的存档链接。

    不能直接抄打印的脚注：同一页有两条脚注用同一个网址时，打印的是前一条，带的是它那一版的旧链接。"""
    made = SAVED.search(log)
    if not made and (label == RELATED or footnote.startswith(f"{label}:")):  # 以前的日志没有「这次存下」
        made = ACCESSED.search(footnote)
    return [found[0] for found in SNAPSHOTS.finditer(made[1])] if made else []


def fill(page: Path, label: str, footnote: str, links: list[str]) -> str:
    """把存档链接补进页面里同一标签、同一网址的那行，网址看 archive.py 打印的脚注。

    只加链接，作者、标题、附言等人改过的地方不动。频道转存的链接留在最后。"""
    if not links:
        return "这次没有存下能用的，没有补，看日志"
    url = FIRST_LINK.search(footnote)[1]
    prefix = r"\s*>\s*[-+*]\s+" if label == RELATED else re.escape(label) + ":"
    lines = page.read_text(encoding="utf-8").split("\n")
    for number, line in enumerate(lines):
        first = FIRST_LINK.search(line)
        if not re.match(prefix, line) or not first or first[1] != url:
            continue
        accessed = ACCESSED.search(line)
        if not accessed:
            return "没有「（参照 日期）」，请手工补"
        if SNAPSHOTS.search(accessed[1]):
            return ALREADY
        at = accessed.start(1)
        line = line[:at] + "".join(f", {link}" for link in links) + line[at:]
        line = line.replace("附言：无法保存到 Internet Archive 或 Archive Today。", "")
        if any(link.startswith("[Internet Archive]") for link in links):
            line = line.replace("附言：无法保存到 Internet Archive。", "")
        lines[number] = line
        page.write_text("\n".join(lines), encoding="utf-8")
        return FILLED
    return "页面里找不到这个标签和网址的脚注，请手工补"
