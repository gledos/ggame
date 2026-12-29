"""记住哪些网站存不了，几个会话、几个工作树共用，不用等人登记。

archive.py 每存一次就记一笔。同一网站连着两个不同网址存坏（以前存成过的要三个），
就不再往那一边提交；存好一次就重新算，30 天后也会再试。

    python3 scripts/archive/sites.py            列出已经自动停手的网站
    python3 scripts/archive/sites.py --write    把坏满三个网址的写进 archive_unavailable.txt，随下次提交进仓库
"""

from __future__ import annotations

import collections
import datetime as dt
import json
import math
import re
import sys
import time
import urllib.parse
from pathlib import Path

import footnote

RESULTS = Path.home() / ".local/share/ggame-archive/site-results.jsonl"
NAMES = {"ia": "Internet Archive", "at": "Archive Today"}
FAILURES, SURE, RETRY_DAYS = 2, 3, 30
# 这些是临时故障，不能说明网站存不了
BUSY = re.compile(r"job failed|try again|limit|too many|overload|respond in time|timed? ?out", re.I)


class SiteRefused(RuntimeError):
    """网站不让存档服务抓，或者抓到的就是 403 之类的出错页，再试也一样。"""


def site_of(url: str) -> str:
    return (urllib.parse.urlsplit(url).hostname or "").removeprefix("www.")


def remember(service: str, url: str, saved: bool, reason: str = "") -> None:
    """只记能说明网站情况的结果；断网、超时、对方太忙不要记。"""
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    row = {"service": service, "site": site_of(url), "url": url, "saved": saved, "reason": reason[:120], "time": int(time.time())}
    with RESULTS.open("a", encoding="utf-8") as out:  # 每次只追加一行，几个会话同时存也不会互相覆盖
        out.write(json.dumps(row, ensure_ascii=False) + "\n")


def failing() -> dict[tuple[str, str], dict[str, str]]:
    """(存档服务, 网站) → {存坏的网址: 原因}，只列连着存坏够多次的。"""
    failed: dict[tuple[str, str], dict[str, str]] = collections.defaultdict(dict)
    worked = set()
    lines = RESULTS.read_text(encoding="utf-8").split("\n") if RESULTS.exists() else []
    for line in lines:
        if not line.strip():
            continue
        row = json.loads(line)
        key = row["service"], row["site"]
        if row["saved"]:
            failed.pop(key, None)
            worked.add(key)
        elif time.time() - row["time"] < RETRY_DAYS * 86400 and not BUSY.search(row["reason"]):
            failed[key][row["url"]] = row["reason"]
    return {key: urls for key, urls in failed.items() if len(urls) >= (SURE if key in worked else FAILURES)}


def stopped(service: str, url: str) -> str:
    """这个网站已经自动停手时返回说明，否则返回空字符串。"""
    if service == "ia" and footnote.policy_entry(url)[2]:  # 名单里写明能存的，不自动推翻
        return ""
    urls = failing().get((service, site_of(url)))
    return f"{site_of(url)} 最近连着 {len(urls)} 个网址在 {NAMES[service]} 存坏（{list(urls.values())[-1]}），不再提交；要强制重存加 --fresh" if urls else ""


# ---------------------------------------------------------------- archive.today 的方案

SURVEY_DAYS, SURVEY_MIN = 7, 4


def surveys() -> Path:
    return RESULTS.with_name("at-surveys.jsonl")


def remember_survey(url: str, count: dict[str, int]) -> None:
    surveys().parent.mkdir(parents=True, exist_ok=True)
    with surveys().open("a", encoding="utf-8") as out:
        out.write(json.dumps({"site": site_of(url), **count, "time": int(time.time())}, ensure_ascii=False) + "\n")


def at_plan(url: str) -> tuple[int, str] | None:
    """(最多存几次, 不存的原因)。本地没有近期记录时返回 None，要先去看同域名的快照。"""
    if why := stopped("at", url):
        return 0, why
    rows = [json.loads(line) for line in surveys().read_text(encoding="utf-8").splitlines()] if surveys().exists() else []
    rows = [row for row in rows if row["site"] == site_of(url) and time.time() - row["time"] < SURVEY_DAYS * 86400]
    if not rows:
        return None
    good, bad, unsure = (rows[-1][name] for name in ("good", "bad", "unsure"))
    total = good + bad + unsure
    if total >= SURVEY_MIN and bad / total >= 0.9:
        return 0, f"archive.today 上 {site_of(url)} 近期的 {total} 份快照有 {bad} 份是验证页，不再提交；要强制存加 --fresh"
    if not bad + unsure:
        return 1, ""
    share = min((bad + unsure) / total, 0.8)
    return min(4, max(2, math.ceil(math.log(0.1) / math.log(share)))), ""  # 存到大约九成把握


def write() -> list[str]:
    """写进名单。按出问题的主机名写：www.gov.cn 存不了，不能连带其它政府网站的子域名。"""
    listed, added = footnote.UNAVAILABLE, []
    for (service, _), urls in sorted(failing().items(), key=lambda item: item[0][1]):
        column, url = 1 if service == "ia" else 2, list(urls)[-1]
        policy = footnote.policy_entry(url)
        if len(urls) < SURE or policy[column - 1] != "可" or (service == "ia" and policy[2]):
            continue
        host = urllib.parse.urlsplit(url).hostname
        why = f"自动登记：{NAMES[service]} 连着 {len(urls)} 个网址存坏，{urls[url]}（{dt.date.today()}）"
        lines = listed.read_text(encoding="utf-8").rstrip("\n").split("\n")
        at = next((i for i, line in enumerate(lines) if line.split("\t")[0] == host), None)
        if at is None:
            cells = [host, *policy[:2], f"{policy[2]}；{why}".lstrip("；")]
            lines.append("")
            at = len(lines) - 1
        else:
            cells = lines[at].split("\t")
            cells[3] = f"{cells[3]}；{why}"
        cells[column] = "否"
        lines[at] = "\t".join(cells)
        listed.write_text("\n".join(lines) + "\n", encoding="utf-8")
        added.append(f"{host}（{NAMES[service]}）")
    return added


def main() -> None:
    if sys.argv[1:] == ["--write"]:
        added = write()
        print("已登记：" + "、".join(added) if added else "没有要新登记的网站")
    elif sys.argv[1:]:
        sys.exit(__doc__)
    else:
        for (service, site), urls in sorted(failing().items()):
            print(f"{NAMES[service]}\t{site}\t{len(urls)} 个\t{list(urls.values())[-1]}")


if __name__ == "__main__":
    main()
