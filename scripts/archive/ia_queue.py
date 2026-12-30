"""Internet Archive 的队列：本机所有会话合起来最多两路，按间隔发请求，收到 429 就一起停。

2026 年查旧快照的接口限每分钟约 24 次，打开快照宽松得多。收到 429 还接着请求，会被封一小时以上，再犯加倍
（https://github.com/edgi-govdata-archiving/wayback/issues/137 和它的更新记录）。所以停够时间再试，也不改走代理。

锁和时间记在 machine_lock.LOCK_FOLDER，各个工作树共用。占着「internet-archive」锁的进程里可以嵌套。
"""

from __future__ import annotations

import contextlib
import json
import sys
import threading
import time
import urllib.error
import urllib.parse

import machine_lock

NAME, SLOTS, WAIT = "internet-archive", 2, 4 * 3600
SEARCH, OTHER = 3.0, 1.0  # 两次请求至少隔几秒：查旧快照、其它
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


def limited() -> bool:
    """一小时内收到过 429。"""
    with _thread, _state() as state:
        return time.time() - state.get("last_429", 0) < HOUR


def pause(retry_after: str | None = None, blocked: bool = False) -> None:
    """收到 429（blocked：已经连不上了）时调用，所有会话一起停。"""
    with _thread, _state() as state:
        now = time.time()
        if now < state.get("until", 0) and not blocked:
            return  # 另一路刚报过，是同一次
        strikes = state.get("strikes", 0) + 1 if now - state.get("last_429", 0) < HOUR else 1
        seconds = HOUR if blocked else PAUSES[min(strikes, len(PAUSES)) - 1]
        if retry_after and retry_after.isdigit():
            seconds = max(seconds, min(int(retry_after), HOUR))
        state.update(strikes=strikes, last_429=now, until=now + seconds)
    print(f"Internet Archive {'连不上了，可能被封' if blocked else '返回 429'}，所有会话停到 {time.strftime('%H:%M:%S', time.localtime(now + seconds))}",
          file=sys.stderr, flush=True)


def _wait_for_turn(url: str) -> None:
    kind, gap = ("search", SEARCH) if "/cdx/" in url else ("other", OTHER)
    while True:
        with _state() as state:
            now = time.time()
            ready = max(state.get("until", 0), state.get(kind, 0) + gap)
            if ready <= now or ready > now + 2 * HOUR:  # 后者是电脑的时间改过
                state[kind] = now
                return
        time.sleep(min(ready - now, 30))


@contextlib.contextmanager
def turn(url: str):
    """排到了才进来，整个请求（包括读完内容）都在里面做。别的网站不用排。"""
    global _waited
    if not is_ia(url):
        yield
        return
    started = time.monotonic()
    with _thread, machine_lock.machine_lock(NAME, wait=WAIT, slots=SLOTS):
        _wait_for_turn(url)
        _waited += time.monotonic() - started
        yield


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
                pause(error.headers.get("Retry-After") if error.headers else None)
                if last:
                    raise
            except OSError as error:
                if isinstance(getattr(error, "reason", error), ConnectionRefusedError) and limited():
                    pause(blocked=True)
                raise
