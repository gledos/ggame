# /// script
# requires-python = ">=3.12"
# dependencies = ["ruamel.yaml>=0.18"]
# ///
"""记住哪些网站存不了，几个会话、几个工作树共用，不用等人登记。

archive.py 每存一次就记一笔。同一网站连着两个不同网址存坏（以前存成过的要三个），
就不再往那一边提交；存好一次就重新算，30 天后也会再试。

    uv run scripts/archive/sites.py            列出已经自动停手的网站
    uv run scripts/archive/sites.py --write    把坏满三个网址的写进 archive_unavailable.yml，随下次提交进仓库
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

from ruamel.yaml import YAML

import footnote

RESULTS = Path.home() / ".local/share/ggame-archive/site-results.jsonl"
NAMES = {"ia": "Internet Archive", "at": "Archive Today"}
FAILURES, SURE, RETRY_DAYS = 2, 3, 30
STALL = RESULTS.with_name("at-stalled.json")
STALLS = (1, 4, 24)  # archive.today 连着第几次不收新的，停几小时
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


def remember_stall() -> str:
    """archive.today 收下提交，却一直停在「Loading」、什么也没存（2026-12-29）。这时点人机验证也没用，所有会话先不提交。"""
    if not (told := stalled()):  # 几个标签页同时遇到的算一次
        try:
            count = json.loads(STALL.read_text(encoding="utf-8"))["count"] + 1
        except (OSError, ValueError, KeyError):
            count = 1
        STALL.parent.mkdir(parents=True, exist_ok=True)
        until = time.time() + STALLS[min(count, len(STALLS)) - 1] * 3600
        STALL.write_text(json.dumps({"count": count, "until": until}), encoding="utf-8")
        told = stalled()
    return told


def stalled() -> str:
    """archive.today 现在不收新的时返回说明，否则返回空字符串。"""
    try:
        until = json.loads(STALL.read_text(encoding="utf-8"))["until"]
    except (OSError, ValueError, KeyError):
        return ""
    return f"archive.today 现在不收新的（提交后一直停在 Loading），{time.strftime('%m-%d %H:%M', time.localtime(until))} 前只找旧快照" if time.time() < until else ""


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
    """写进名单，保留注释和格式。按出问题的主机名写：www.gov.cn 存不了，不能连带其它政府网站的子域名。"""
    yaml, added = YAML(), []  # 默认就是缩进两个空格、列表的 - 和键对齐
    yaml.width = 10 ** 6  # 长说明不折行
    listed = yaml.load(footnote.UNAVAILABLE.read_text(encoding="utf-8"))
    for (service, _), urls in sorted(failing().items(), key=lambda item: item[0][1]):
        name, url = NAMES[service], list(urls)[-1]
        ia, at, note = footnote.policy_entry(url)
        if len(urls) < SURE or (ia if service == "ia" else at) != "可" or (service == "ia" and note):
            continue
        host = urllib.parse.urlsplit(url).hostname
        entry = listed.setdefault(host, {"Internet Archive": ia, "Archive Today": at, "说明": note.split("；") if note else []})
        entry[name] = "否"
        entry["说明"].append(f"自动登记：{name} 连着 {len(urls)} 个网址存坏，{urls[url]}（{dt.date.today()}）")
        with footnote.UNAVAILABLE.open("w", encoding="utf-8") as out:
            yaml.dump(listed, out)
        added.append(f"{host}（{name}）")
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
