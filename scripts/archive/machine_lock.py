"""本机排队锁：让几个会话、几个进程轮流使用只有一份的东西（ggame-archive 浏览器窗口、Zotero）。

锁文件放在用户目录，不在仓库里，所以各个工作树用的是同一把锁。进程退出或被杀掉时系统自动放开，不会留下死锁。

在脚本以外手动用 ggame-archive 窗口时，也要排队：

    python3 scripts/archive/machine_lock.py browser -- 命令 参数…

命令运行期间占着窗口，运行完放开。要连续执行几条 agent-browser 命令时，写进一个脚本再这样运行。
"""

from __future__ import annotations

import contextlib
import fcntl
import os
import subprocess
import sys
import time
from pathlib import Path

LOCK_FOLDER = Path.home() / ".cache" / "ggame-archive"
NAMES = {"qwen": "本机 Qwen ", "browser": "ggame-archive 浏览器窗口", "zotero": "Zotero", "archive-today": "archive.today 的标签页", "box": "archive.today 的虚拟屏幕", "telegram": "Telegram 转存",
         "internet-archive": "Internet Archive ", "ia-save": "Internet Archive 的存档名额", "site-build": "网站构建的名额", "wikimedia": "维基百科", "timemap": "archive.today 的旧快照列表"}
WAIT = 3600  # 最多等多久（秒）：前面的人可能在等人机验证（最长 15 分钟）

# agent-browser 把这些变量当成启动参数；和窗口启动时不同就会重启浏览器，关掉已经打开的网页，只列标签页也会
PROXY_VARIABLES = {"HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "AGENT_BROWSER_PROXY", "AGENT_BROWSER_PROXY_BYPASS"}

_held: dict[str, int] = {}
_told: set[str] = set()  # 已经说过在排队的，每个进程只说一次


def browser_env() -> dict[str, str]:
    """运行 agent-browser 用的环境变量：去掉代理设置，网络照系统的代理走。"""
    return {key: value for key, value in os.environ.items() if key.upper() not in PROXY_VARIABLES}


def drop_proxies() -> None:
    """去掉会话带来的代理变量（7901 是付费节点），由 Clash 按域名分流：国内直连，国外走迷雾通。"""
    for key in [key for key in os.environ if key.upper() in PROXY_VARIABLES]:
        del os.environ[key]


@contextlib.contextmanager
def machine_lock(name: str, wait: float = WAIT, slots: int = 1):
    """占用 name，等不到时抛出 TimeoutError。同一进程里可以嵌套。slots 是最多几个进程同时用。"""
    if _held.get(name):
        _held[name] += 1
        try:
            yield
        finally:
            _held[name] -= 1
        return
    LOCK_FOLDER.mkdir(parents=True, exist_ok=True)
    with contextlib.ExitStack() as files:
        handles = [files.enter_context((LOCK_FOLDER / f"{name}{f'-{slot}' if slot > 1 else ''}.lock").open("a+"))
                   for slot in range(1, slots + 1)]
        deadline, taken = time.monotonic() + wait, None
        while taken is None:
            for handle in handles:
                with contextlib.suppress(BlockingIOError):
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    taken = handle
                    break
            else:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"等了 {wait:.0f} 秒，{NAMES.get(name, name)}还在被别的进程使用")
                if name not in _told and time.monotonic() > deadline - wait + 1:  # 一转眼就轮到的不用说
                    print(f"{NAMES.get(name, name)}正在被别的进程使用，排队等待……", file=sys.stderr, flush=True)
                    _told.add(name)
                time.sleep(0.5)
        _held[name] = 1
        try:
            yield
        finally:
            _held[name] = 0
            fcntl.flock(taken, fcntl.LOCK_UN)


def main() -> None:
    if len(sys.argv) < 4 or sys.argv[1] not in ("browser", "zotero") or sys.argv[2] != "--":
        sys.exit("用法：machine_lock.py browser|zotero -- 命令 参数…")
    with machine_lock(sys.argv[1]):
        code = subprocess.run(sys.argv[3:], env=browser_env() if sys.argv[1] == "browser" else None).returncode
    sys.exit(code)


if __name__ == "__main__":
    main()
