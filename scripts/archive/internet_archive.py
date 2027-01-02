"""Internet Archive：查旧快照，提交新的，取回快照原文。"""

from __future__ import annotations

import concurrent.futures
import datetime as dt
import gzip
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import ia_queue
import images
import sites
from download import ARCHIVE_UA, ascii_url, fetch, log, open_direct_first
from footnote import TWEET_URL, tweet_time
from machine_lock import machine_lock
from sites import SiteRefused

# 2027-01-02 抽查：Internet Archive 不收推文，但别人存的快照一直在增加。2024年6月 到 2026年8月 存的多半只有脚本，
# 之前和 2026年9月 以后存的有正文。看的是哪天存的，不是推文哪天发的：老推文也可能最近才被人存下。
TWEET_SHELLS = ("202406", "202609")
TWITTER_COM_ENDED = 1735689600  # 2025-01-01 00:00 UTC，此后发的推文没有 twitter.com 网址的快照


class ExcludedFromWayback(RuntimeError):
    """网站要求 Wayback Machine 排除它：旧快照看不到，存了新的也打不开。"""

    def __init__(self) -> None:
        super().__init__("这个网站已被 Wayback Machine 排除，旧的看不到，新的也打不开")


class SnapshotUnreachable(RuntimeError):
    """快照存上了，只是现在打不开。"""


SAVING = 2  # 本机同时有几个网址在存；多久提交一个见 ia_queue.SAVE


UNFINISHED = Path.home() / ".local/share/ggame-archive/unfinished"  # 停在 archive.today 的人机验证时，已经存好的快照
FULL = re.compile(r"captured \d+ times today|too-many-daily-captures")


def _unfinished(url: str) -> Path:
    return UNFINISHED / f"{hashlib.sha256(url.encode()).hexdigest()[:16]}.json"


def keep_unfinished(url: str, link: str, submitted: float) -> None:
    """留给重跑时接着用，不然每停一次就多存一份，同一网址一天只能存五次。"""
    UNFINISHED.mkdir(parents=True, exist_ok=True)
    _unfinished(url).write_text(json.dumps({"url": url, "link": link, "submitted": submitted}, ensure_ascii=False), encoding="utf-8")


def unfinished(url: str) -> tuple[str, float]:
    """上次停下前存好的快照和提交时间，只认一天以内的；没有就返回空。"""
    try:
        kept = json.loads(_unfinished(url).read_text(encoding="utf-8"))
        return (kept["link"], kept["submitted"]) if time.time() - kept["submitted"] < 86400 else ("", 0.0)
    except (OSError, ValueError, KeyError):
        return "", 0.0


def drop_unfinished(url: str) -> None:
    _unfinished(url).unlink(missing_ok=True)


def ia_save(url: str, keys: dict, fresh: bool = False) -> str:
    with machine_lock("ia-save", wait=ia_queue.WAIT, slots=SAVING):
        return _ia_save(url, keys, fresh)


def _ia_save(url: str, keys: dict, fresh: bool) -> str:
    """用 SPN2 API 存档，返回存档地址。同一网址不久前存过时，它可能直接给出那一份，见 minutes_old()。
    fresh=True 时要求新存，它不一定照办。"""
    auth = {"Authorization": f"LOW {keys['IA_ACCESS_KEY']}:{keys['IA_SECRET_KEY']}", "Accept": "application/json"}
    options = {"url": url, "capture_all": "1", "skip_first_archive": "1"} | ({"if_not_archived_within": "60"} if fresh else {})
    data = urllib.parse.urlencode(options).encode()
    for attempt in range(3):
        try:
            request = urllib.request.Request("https://web.archive.org/save", data=data, headers=auth, method="POST")

            def submit() -> dict:
                with open_direct_first(request, 60, retry=False) as response:
                    return json.load(response)

            job = ia_queue.run(request.full_url, submit)
            break
        except OSError as error:
            if attempt == 2 or getattr(error, "code", 0) == 429:
                raise RuntimeError(f"提交到 Internet Archive 失败：{error}") from error
            time.sleep(10)
    if FULL.search(str(job)) and (link := latest_today(url)):
        return link
    if not job.get("job_id"):
        raise RuntimeError(f"Internet Archive 拒绝了提交：{job.get('message') or job}")
    deadline = ia_queue.clock() + 300  # 正常一两分钟；再等多半也存不成
    while ia_queue.clock() < deadline:
        time.sleep(10)
        try:
            body, _ = fetch(f"https://web.archive.org/save/status/{job['job_id']}", auth, tries=2)
        except OSError:
            continue
        status = json.loads(body)
        if status.get("status") == "success":
            return f"https://web.archive.org/web/{status['timestamp']}/{ascii_url(status.get('original_url') or url)}"
        if status.get("status") == "error":
            reason = str(status.get("message") or status.get("status_ext"))
            if FULL.search(str(status)) and (link := latest_today(url)):
                return link
            busy = sites.BUSY.search(reason)
            raise (RuntimeError if busy else SiteRefused)(f"Internet Archive 存档出错：{reason}")
    raise RuntimeError("Internet Archive 存档超时（5 分钟）。")


def minutes_old(archive_url: str, submitted: float) -> int:
    """快照比提交的时间早了几分钟；是这次新存的就返回 0。"""
    stamp = re.search(r"/web/(\d{14})", archive_url)
    taken = dt.datetime.strptime(stamp[1], "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp() if stamp else submitted
    return round((submitted - taken) / 60) if taken < submitted - 120 else 0


def first_capture(url: str, archive_url: str, submitted: float, waits: tuple[int, ...] = (0, 10, 20)) -> str:
    """同一次存档里最早的那份快照；就是 archive_url 本身，或者找不到时返回空。

    存一次会对同一网址抓好几份，状态接口给的是后来那份：可能是网页滚动时加载的片段（壹苹新闻网），
    或换了语言的界面（哔哩哔哩）。最早那份才是网页本身。请求提交时刻的快照，Wayback 会转到离它最近的一份。"""
    for wait in waits:
        time.sleep(wait)
        stamp, link = nearest(url, submitted)
        if stamp >= utc(submitted):  # 比提交还早的是以前的快照，新的还没就绪
            return "" if f"/web/{stamp}/" in archive_url else link
    return ""


def utc(moment: float) -> str:
    return dt.datetime.fromtimestamp(moment, dt.timezone.utc).strftime("%Y%m%d%H%M%S")


def nearest(url: str, moment: float) -> tuple[str, str]:
    """离这个时刻最近的快照：（时间戳，网址），打不开时都是空的。"""
    request = urllib.request.Request(f"https://web.archive.org/web/{utc(moment)}id_/{ascii_url(url)}", headers={"User-Agent": ARCHIVE_UA})

    def landed() -> str:
        with open_direct_first(request, 30) as response:
            return response.geturl()

    try:
        found = re.match(r"https?://web\.archive\.org/web/(\d{14})id_/(.+)", ia_queue.run(request.full_url, landed))
    except OSError:
        found = None
    return (found[1], f"https://web.archive.org/web/{found[1]}/{found[2]}") if found else ("", "")


def latest_today(url: str) -> str:
    """Internet Archive 说今天已经存满时，一天以内最近的那份快照；没有就返回空。"""
    stamp, link = nearest(url, time.time())
    if stamp < utc(time.time() - 86400):
        return ""
    log(f"  Internet Archive 说这个网址今天存满了，改用今天最近的一份：{link}")
    return link


def ia_existing(url: str, prefix: bool = False, failed: list[str] | None = None) -> list[str]:
    """Internet Archive 里已有的快照，从旧到新。查询失败时返回空的，网址记进 failed。prefix：网址后面还有别的也算，和 网址* 一样。"""
    query = urllib.parse.urlencode({"url": url, "output": "json", "filter": "statuscode:200",
                                    "fl": "timestamp,original", "collapse": "digest"} | ({"matchType": "prefix"} if prefix else {}))
    try:
        body, _ = fetch(f"https://web.archive.org/cdx/search/cdx?{query}", tries=2, timeout=30)
        rows = json.loads(body or b"[]")[1:]
    except (OSError, ValueError) as error:
        if isinstance(error, urllib.error.HTTPError) and error.code == 403:  # 查询接口只给 403，原因写在快照页上
            try:
                fetch(f"https://web.archive.org/web/2/{url}", tries=1, timeout=30)
            except OSError as reason:
                if excluded(reason):
                    raise ExcludedFromWayback() from reason
        log(f"  旧快照没查成，当作没有：{error}")
        if failed is not None:
            failed.append(url)
        return []
    return [f"https://web.archive.org/web/{t}/{ascii_url(o)}" for t, o in rows]


def tweet_snapshots(url: str, failed: list[str] | None = None) -> list[str]:
    """推文已有的快照，最多五份，从旧到新。twitter.com、x.com 和后面带 ?s=20 之类的都找，多半有正文的先挑。
    账号改过名时，旧用户名下的快照找不到，需要手动查。"""
    match = TWEET_URL.match(url)
    if not match:
        return []
    user, tweet = match.group(1, 2)
    hosts = ("twitter.com", "mobile.twitter.com", "x.com") if tweet_time(int(tweet)) < TWITTER_COM_ENDED else ("x.com",)
    found = {s: re.search(r"/web/(\d+)/", s)[1] for host in hosts for s in ia_existing(f"https://{host}/{user}/status/{tweet}", True, failed)
             if re.search(rf"/{tweet}/?(?:\?.*)?$", s)}  # 不要 /likes 这些；/photo/1 抽到的都没有正文
    best = sorted(found, key=lambda s: (TWEET_SHELLS[0] <= found[s] < TWEET_SHELLS[1], found[s]))
    return sorted(best[:5], key=found.get)


def excluded(error: OSError) -> bool:
    if not isinstance(error, urllib.error.HTTPError) or error.code != 403:
        return False
    body = error.read()
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return b"excluded from the Wayback Machine" in body


def fetch_new_snapshot(archive_url: str, waits: tuple[int, ...] = (5, 10, 20, 30, 30)) -> tuple[bytes, str]:
    """刚存好的快照常常要过一会儿才能取到；在那之前 Wayback 返回它自己的提示页，不要拿去核对。"""
    for wait in (*waits, 0):
        try:
            snapshot, snap_type = fetch(ia_raw(archive_url), tries=1)
            if b"<title>Wayback Machine</title>" not in snapshot[:3000]:
                return snapshot, snap_type
        except OSError as error:  # 忙的时候常返回 503，不等于没存上
            if excluded(error):
                raise ExcludedFromWayback() from error
            # 404 可能只是还没就绪；403、412 等是网站当时给 Internet Archive 的回答，已经存成这样了
            if isinstance(error, urllib.error.HTTPError) and 400 <= error.code < 500 and error.code not in (404, 408, 429):
                raise SiteRefused(f"存下的是出错页（HTTP {error.code}）") from error
            log(f"  {error}")
        if wait:
            log(f"  快照还没就绪，{wait} 秒后重取")
            time.sleep(wait)
    raise SnapshotUnreachable("已经存好，但暂时取不到，没有核对正文")


def lost_images(archive_url: str, body: bytes, new: bool = False, every: bool = False) -> tuple[int, int]:
    """抽查正文里的三张图，every=True 时全查（最多 40 张），返回 (缺了几张, 查了几张)。只有明确的 404 才算缺，忙的时候取不到的不算。"""
    _, _, _, _, stamp, page = archive_url.split("/", 5)
    links = images.in_article(body, page)
    links = links[:40] if every or len(links) <= 3 else [links[0], links[len(links) // 2], links[-1]]

    def lost(link: str) -> bool | None:
        for wait in (10, 0) if new else (0,):  # 刚存的图可能还没就绪，隔一会儿再查一次
            try:
                fetch(f"https://web.archive.org/web/{stamp}im_/{ascii_url(link)}", tries=1, timeout=8)
                return False
            except urllib.error.HTTPError as error:
                if error.code != 404:
                    return None
            except OSError:
                return None
            time.sleep(wait)
        return True

    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        answers = [answer for answer in pool.map(lost, links) if answer is not None]
    return sum(answers), len(answers)


def ia_raw(archive_url: str) -> str:
    return re.sub(r"(/web/\d+)/", r"\1id_/", archive_url, count=1)
