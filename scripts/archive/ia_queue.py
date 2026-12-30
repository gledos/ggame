"""Internet Archive 的队列：本机所有会话合起来最多两路，按间隔发请求，收到 429 就一起停。

2026 年查旧快照的接口限每分钟约 24 次，打开快照宽松得多。收到 429 还接着请求，会被封一小时以上，再犯加倍
（https://github.com/edgi-govdata-archiving/wayback/issues/137 和它的更新记录）。所以停够时间再试，也不改走代理。

提交新快照单独排。2023 年每个账号每分钟限 6 次（https://github.com/palewire/savepagenow/pull/45），现在多少没有公开；
2026-12-29 每分钟提交三次左右就收到两次 429，所以隔得更久。提交被拒时，别的请求只停一分钟，提交按次数越停越久。

锁和时间记在 machine_lock.LOCK_FOLDER，各个工作树共用。占着「internet-archive」锁的进程里可以嵌套。
"""

from __future__ import annotations

import contextlib
import gzip
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse

import machine_lock

NAME, SLOTS, WAIT = "internet-archive", 2, 4 * 3600
SAVE, SEARCH, OTHER = 20.0, 3.0, 1.0  # 两次请求至少隔几秒：提交新快照、查旧快照、其它
PAUSES = (60, 300, 1800, 3600)  # 一小时内第几次 429，停多少秒
HOUR = 3600

_thread = threading.RLock()  # machine_lock 只管进程之间
_waited = 0.0


def is_ia(url: str) -> bool:
    return urllib.parse.urlsplit(url).hostname == "web.archive.org"


def clock() -> float:
    """不算排队和暂停的时钟，用来定「最多等多久」。"""
    return time.monotonic() - _waited


@contextlib.contextmanager
def _state():
    """读出共用的记录，改完写回。"""
    with machine_lock.machine_lock(f"{NAME}-state"):
        path = machine_lock.LOCK_FOLDER / f"{NAME}.json"
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            state = {}
        yield state
        path.write_text(json.dumps(state), encoding="utf-8")


def _kind(url: str) -> tuple[str, str, float]:
    """（名称，记录里的键，至少隔几秒）。"""
    path = urllib.parse.urlsplit(url).path
    if path == "/save":
        return "提交新快照", "save", SAVE
    if path.startswith("/save/"):
        return "查提交结果", "other", OTHER
    return ("查旧快照", "search", SEARCH) if path.startswith("/cdx/") else ("读快照", "other", OTHER)


def _track(url: str) -> str:
    """提交和查提交结果的 429 另记一份，免得读快照也跟着停很久。"""
    return "save_" if urllib.parse.urlsplit(url).path.startswith("/save") else ""


def limited() -> bool:
    """一小时内收到过 429。"""
    with _thread, _state() as state:
        return time.time() - max(state.get("last_429", 0), state.get("save_last_429", 0)) < HOUR


def pause(url: str, retry_after: str | None = None, blocked: bool = False, said: str = "") -> None:
    """收到 429（blocked：已经连不上了）时调用，所有会话一起停。"""
    track = "" if blocked else _track(url)
    with _thread, _state() as state:
        now = time.time()
        if now < state.get(f"{track}until", 0) and not blocked:
            return  # 另一路刚报过，是同一次
        strikes = state.get(f"{track}strikes", 0) + 1 if now - state.get(f"{track}last_429", 0) < HOUR else 1
        seconds = HOUR if blocked else PAUSES[min(strikes, len(PAUSES)) - 1]
        if retry_after and retry_after.isdigit():
            seconds = max(seconds, min(int(retry_after), HOUR))
        state.update({f"{track}strikes": strikes, f"{track}last_429": now, f"{track}until": now + seconds})
        if track:
            state["until"] = max(state.get("until", 0), now + PAUSES[0])
    until = time.strftime("%H:%M:%S", time.localtime(now + seconds))
    if blocked:
        text = f"Internet Archive 连不上了，可能被封，所有会话停到 {until}"
    else:
        text = f"Internet Archive 返回 429（{_kind(url)[0]}），所有会话" + (f"停止提交到 {until}，别的请求停一分钟" if track else f"停到 {until}")
    print(text + (f"。Retry-After：{retry_after}" if retry_after else "") + (f"。它说：{said}" if said else ""), file=sys.stderr, flush=True)


def _claim(url: str) -> float:
    """轮到了就记下这次的时间，返回 0；没轮到返回还要等几秒。"""
    _, key, gap = _kind(url)
    with _state() as state:
        now = time.time()
        ready = max(state.get("until", 0), state.get(f"{_track(url)}until", 0), state.get(key, 0) + gap)
        if ready <= now or ready > now + 2 * HOUR:  # 后者是电脑的时间改过
            state[key] = now
            return 0
    return ready - now


@contextlib.contextmanager
def turn(url: str):
    """排到了才进来，整个请求（包括读完内容）都在里面做。别的网站不用排。"""
    global _waited
    if not is_ia(url):
        yield
        return
    started = time.monotonic()
    with _thread:
        while True:
            with machine_lock.machine_lock(NAME, wait=WAIT, slots=SLOTS):
                if not (wait := _claim(url)):
                    _waited += time.monotonic() - started
                    yield
                    return
            time.sleep(min(wait, 30))  # 放开名额再等：提交停着的时候，别的会话还能读快照


def _said(error: urllib.error.HTTPError) -> str:
    """429 网页上的说明，留在日志里，以后好判断限的是什么。"""
    try:
        body = error.read()
        body = gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body
    except Exception:  # noqa: BLE001 —— 只是多记一句，读不到就算了
        return ""
    text = re.sub(r"(?s)<(script|style|head)\b.*?</\1>|<[^>]+>", " ", body.decode("utf-8", "replace"))
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b|\b(?:[0-9a-f]{1,4}:){3,}[0-9a-f:]+\b", "（IP）", text)
    return re.sub(r"\s+", " ", text).strip()[:300]


def run(url: str, action):
    """排队执行 action()。收到 429 时停够时间再试，连着四次才放弃。不是 Internet Archive 的直接执行。"""
    if not is_ia(url):
        return action()
    for last in (False,) * (len(PAUSES) - 1) + (True,):
        with turn(url):
            try:
                return action()
            except urllib.error.HTTPError as error:
                if error.code != 429:
                    raise
                pause(url, error.headers.get("Retry-After") if error.headers else None, said=_said(error))
                if last:
                    raise
            except OSError as error:
                if isinstance(getattr(error, "reason", error), ConnectionRefusedError) and limited():
                    pause(url, blocked=True)
                raise
