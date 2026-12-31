"""archive.today 用的虚拟屏幕。

archive.today 不认无窗口的浏览器，用 Lia 平时的 Chrome 又会反复跳到最前面、打断打字（2026-12-29）。
所以在 OrbStack 里开一个普通的有窗口 Chromium，画在虚拟屏幕上，Mac 上没有它的窗口。浏览器特征不作任何伪装，
人机验证由 Lia 打开 SCREEN 亲手完成，记录留在 ggame-atbox 数据卷里，重启后还在。里面没有任何账号。

    python3 scripts/archive/box.py build   安装或更新（约 1.2 GB，从 Debian 官方源下载）
    python3 scripts/archive/box.py start   启动，好让 Lia 打开虚拟屏幕
    python3 scripts/archive/box.py wait    有停着的验证页时，等 Lia 点完（最多 12 小时），不弹窗口
    python3 scripts/archive/box.py stop    马上关掉（没人用满 10 分钟会自己关）
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

from machine_lock import machine_lock

NAME = "ggame-atbox"
SCREEN = "http://127.0.0.1:6080/vnc_lite.html"
FILES = Path(__file__).resolve().parent / "box"
TABS = 3  # 最多同时存几条，再多容易被 archive.today 限制

HOME = "https://archive.ph/"  # 验证记录按域名保存，不要换
TARGETS = """import json, urllib.request
from websocket import create_connection
home = "http://127.0.0.1:9222"
version = json.load(urllib.request.urlopen(home + "/json/version", timeout=10))
socket = create_connection(version["webSocketDebuggerUrl"], timeout=10, origin=home)
socket.send('{"id": 1, "method": "Target.getTargets"}')
while (answer := json.loads(socket.recv())).get("id") != 1:
    pass
print(json.dumps(answer["result"]["targetInfos"]))"""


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

    def __init__(self, queue: bool = True) -> None:
        self._lock = machine_lock("archive-today", slots=TABS) if queue else contextlib.nullcontext()

    def __enter__(self) -> BoxTab:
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
        with contextlib.suppress(BoxError, ValueError, KeyError):  # 没关成的下次再关
            sweep()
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


def is_captcha(url: str, title: str) -> bool:
    """人机验证页的标题只有域名。正在存的页面（/wip/）标题也是空的或网址，不算。"""
    return "/wip/" not in url and (title == urllib.parse.urlsplit(url).hostname or bool(re.match("Just a moment|请稍候", title)))


def browser(path: str) -> str:
    return docker("exec", NAME, "curl", "-sf", "-m", "10", f"http://127.0.0.1:9222/json/{path}")


def show_captcha() -> bool:
    """有没有停在验证页的标签页。有就翻到最前面，Lia 一打开虚拟屏幕就看得到。"""
    stuck = [page["id"] for page in json.loads(browser("list")) if page["type"] == "page" and is_captcha(page["url"], page["title"])]
    if stuck:
        browser(f"activate/{stuck[0]}")
    return bool(stuck)


def sweep() -> None:
    """关掉点过验证以后剩下的标签页：停在验证页时留给 Lia 的那一页，通过后会跳到网页，已经没有脚本管它。

    有脚本在用的（attached）、还停在验证页的、正在存的都不动。
    """
    for page in json.loads(docker("exec", NAME, "/usr/bin/python3", "-c", TARGETS)):
        url, title = page["url"], page["title"]
        ours = re.fullmatch(r"archive\.[a-z]+", urllib.parse.urlsplit(url).hostname or "")
        if page["type"] == "page" and not page["attached"] and ours and "/wip/" not in url and not is_captcha(url, title):
            with contextlib.suppress(BoxError):  # 别的脚本刚好先关掉了
                browser(f"close/{page['targetId']}")


def wait(hours: float = 12) -> None:
    """有标签页停在人机验证时，等 Lia 点完。没有就返回：要不要验证，提交具体网址时才知道，另开一页试不出来。"""
    with BoxTab(queue=False) as tab:  # 开着一页，等的时候虚拟屏幕才不会自己关掉
        tab.state()  # 刚启动时等浏览器就绪
        deadline, told, clear = time.time() + hours * 3600, False, 0
        while time.time() < deadline:
            if show_captcha():
                clear = 0
                if not told:
                    print(f"等 Lia 在 {SCREEN} 里通过人机验证……", file=sys.stderr, flush=True)
                    told = True
            elif (clear := clear + 1) == 3:  # 点完会跳转，连着三次都没有才算通过
                return
            time.sleep(2 if clear else 10)
    raise BoxError(f"等了 {hours:.0f} 小时还没有通过人机验证")


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        subprocess.run(["docker", "build", "-t", image(), str(FILES)], check=True)
    elif sys.argv[1:] == ["start"]:
        start()
        print(SCREEN)
    elif sys.argv[1:] == ["wait"]:
        wait()
    elif sys.argv[1:] == ["stop"]:
        docker("stop", "-t", "15", NAME)
    else:
        sys.exit(__doc__)
