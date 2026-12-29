"""archive.today 用的虚拟屏幕。

archive.today 不认无窗口的浏览器，用 Lia 平时的 Chrome 又会反复跳到最前面、打断打字（2026-12-29）。
所以在 OrbStack 里开一个普通的有窗口 Chromium，画在虚拟屏幕上，Mac 上没有它的窗口。浏览器特征不作任何伪装，
人机验证由 Lia 打开 SCREEN 亲手完成，记录留在 ggame-atbox 数据卷里，重启后还在。里面没有任何账号。

    python3 scripts/archive/box.py build   安装或更新（约 1.2 GB，从 Debian 官方源下载）
    python3 scripts/archive/box.py start   启动，好让 Lia 打开虚拟屏幕
    python3 scripts/archive/box.py stop    马上关掉（没人用满 10 分钟会自己关）
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from machine_lock import machine_lock

NAME = "ggame-atbox"
SCREEN = "http://127.0.0.1:6080/vnc_lite.html"
FILES = Path(__file__).resolve().parent / "box"
TABS = 3  # 最多同时存几条，再多容易被 archive.today 限制


class BoxError(RuntimeError):
    """虚拟屏幕用不了。"""


def docker(*args: str, timeout: float = 60) -> str:
    try:
        result = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise BoxError(f"OrbStack 没有响应，archive.today 先不存：{error}") from error
    if result.returncode:
        raise BoxError(f"虚拟屏幕出错：{result.stderr.strip()[-200:]}")
    return result.stdout.strip()


def image() -> str:
    """镜像名带文件内容的校验值，改了 box/ 里的文件就要重新 build。"""
    content = b"".join(path.read_bytes() for path in sorted(FILES.iterdir()) if path.is_file())
    return f"{NAME}:{hashlib.sha256(content).hexdigest()[:12]}"


def start() -> None:
    with machine_lock("box"):
        name = image()
        if not docker("images", "-q", name):
            raise BoxError("虚拟屏幕没有安装或要更新，先运行 python3 scripts/archive/box.py build")
        state = docker("ps", "-a", "--filter", f"name=^{NAME}$", "--format", "{{.State}} {{.Image}}")
        if state == f"running {name}":
            return
        if state.startswith("running"):  # 别的工作树的版本正在用，照样能用，不打断它
            return
        if state:
            docker("rm", NAME)
        docker("run", "-d", "--init", "--name", NAME, "--memory", "3g", "--cpus", "3", "--shm-size", "512m",
               "--security-opt", "seccomp=unconfined",  # Chromium 自己的沙盒要用
               "-p", "127.0.0.1:6080:6080", "-v", f"{NAME}:/data", name)


class BoxTab:
    """虚拟屏幕里的一个标签页，用完关掉。"""

    def __enter__(self) -> BoxTab:
        self._lock = machine_lock("archive-today", slots=TABS)
        self._lock.__enter__()
        try:
            start()
            self._process = subprocess.Popen(["docker", "exec", "-i", NAME, "/usr/bin/python3", "-u", "/tab.py"], text=True,
                                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except BaseException:
            self._lock.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *_exc) -> None:
        try:
            self._process.communicate(timeout=20)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            self._process.kill()
        finally:
            self._lock.__exit__(None, None, None)

    def _ask(self, act: str, target: str = ""):
        try:
            self._process.stdin.write(json.dumps([act, target]) + "\n")
            self._process.stdin.flush()
            line = self._process.stdout.readline()
        except OSError:
            line = ""
        if not line:
            raise BoxError("虚拟屏幕里的标签页断开了")
        return json.loads(line)

    def open(self, url: str) -> None:
        self._ask("open", url)

    def state(self) -> tuple[bool, str, str]:
        """是否还在加载，现在的网址和标题。"""
        return tuple(self._ask("state"))

    def html(self) -> str:
        return self._ask("html")

    def keep(self) -> None:
        """停在验证页，留着等 Lia。"""
        self._ask("keep")


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        subprocess.run(["docker", "build", "-t", image(), str(FILES)], check=True)
    elif sys.argv[1:] == ["start"]:
        start()
        print(SCREEN)
    elif sys.argv[1:] == ["stop"]:
        docker("stop", "-t", "15", NAME)
    else:
        sys.exit(__doc__)
