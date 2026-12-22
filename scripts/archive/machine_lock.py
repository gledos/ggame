"""本机排队锁：让几个会话、几个进程轮流使用只有一份的东西（ggame-archive 浏览器窗口、Zotero）。

锁文件放在用户目录，不在仓库里，所以各个工作树用的是同一把锁。进程退出或被杀掉时系统自动放开，不会留下死锁。

在脚本以外手动用 ggame-archive 窗口时，也要排队：

    python3 scripts/archive/machine_lock.py browser -- 命令 参数…

命令运行期间占着窗口，运行完放开。要连续执行几条 agent-browser 命令时，写进一个脚本再这样运行。
"""

from __future__ import annotations

import contextlib
import fcntl
import subprocess
import sys
import time
from pathlib import Path

LOCK_FOLDER = Path.home() / ".cache" / "ggame-archive"
NAMES = {"browser": "ggame-archive 浏览器窗口", "zotero": "Zotero"}
WAIT = 3600  # 最多等多久（秒）：前面的人可能在等人机验证（最长 15 分钟）

_held: dict[str, int] = {}


@contextlib.contextmanager
def machine_lock(name: str, wait: float = WAIT):
    """占用 name，等不到时抛出 TimeoutError。同一进程里可以嵌套。"""
    if _held.get(name):
        _held[name] += 1
        try:
            yield
        finally:
            _held[name] -= 1
        return
    LOCK_FOLDER.mkdir(parents=True, exist_ok=True)
    with (LOCK_FOLDER / f"{name}.lock").open("a+") as handle:
        deadline, told = time.monotonic() + wait, False
        while True:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"等了 {wait:.0f} 秒，{NAMES.get(name, name)}还在被别的进程使用") from None
                if not told:
                    print(f"{NAMES.get(name, name)}正在被别的进程使用，排队等待……", file=sys.stderr, flush=True)
                    told = True
                time.sleep(0.5)
        _held[name] = 1
        try:
            yield
        finally:
            _held[name] = 0
            fcntl.flock(handle, fcntl.LOCK_UN)


def main() -> None:
    if len(sys.argv) < 4 or sys.argv[1] not in NAMES or sys.argv[2] != "--":
        sys.exit("用法：machine_lock.py browser|zotero -- 命令 参数…")
    with machine_lock(sys.argv[1]):
        code = subprocess.run(sys.argv[3:]).returncode
    sys.exit(code)


if __name__ == "__main__":
    main()
