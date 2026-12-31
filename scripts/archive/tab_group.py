"""取出 Lia 在 Chrome 里收集的资料：名字以 ggame_ 开头的标签页群组，打印每个标签页的标题和网址。

    python3 scripts/archive/tab_group.py                 列出有哪些群组
    python3 scripts/archive/tab_group.py ggame_iMessage   打印「网址<Tab>标题」，按标签页的顺序

只读 Chrome 自己存在本机的会话文件，不控制浏览器，也不会让窗口跳到前面。别的群组和标签页不输出。
Chrome 每隔几秒才写一次文件，刚加进去的标签页要稍等再读。
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

CHROME = Path.home() / "Library/Application Support/Google/Chrome"
PREFIX = "ggame_"
# Chromium 的 components/sessions/core/session_service_commands.cc
SET_TAB_WINDOW, SET_TAB_INDEX, NAVIGATION, SELECTED, TAB_CLOSED, WINDOW_CLOSED, SET_GROUP, GROUP_NAME = 0, 2, 6, 7, 16, 17, 25, 27


class Pickle:
    """Chromium 的 base::Pickle：开头四字节是长度，每个值按四字节对齐。"""

    def __init__(self, data: bytes):
        self.data, self.at = data, 4

    def take(self, size: int) -> bytes:
        part = self.data[self.at:self.at + size]
        if len(part) < size:
            raise ValueError("记录不完整")
        self.at += size + -size % 4
        return part

    def number(self) -> int:
        return struct.unpack("<i", self.take(4))[0]

    def text(self) -> str:
        return self.take(self.number()).decode("utf-8", "replace")

    def text16(self) -> str:
        return self.take(self.number() * 2).decode("utf-16-le", "replace")


def records(data: bytes):
    """逐条给出 (命令编号, 内容)。Chrome 正在写时，最后一条可能不完整，读到那里为止。"""
    if data[:4] != b"SNSS":
        raise ValueError("不是 Chrome 的会话文件")
    at = 8
    while at + 3 <= len(data):
        size = struct.unpack_from("<H", data, at)[0]
        if not size or at + 2 + size > len(data):
            return
        yield data[at + 2], data[at + 3:at + 2 + size]
        at += 2 + size


def groups(data: bytes) -> dict[str, list[tuple[str, str]]]:
    """群组名 → [(网址, 标题)]，只含还开着的标签页。"""
    window, index, pages, selected, member, names, closed = {}, {}, {}, {}, {}, {}, set()
    for command, body in records(data):
        try:
            if command == SET_TAB_WINDOW:
                window_id, tab = struct.unpack_from("<ii", body)
                window[tab] = window_id
            elif command == SET_TAB_INDEX:
                tab, index[tab] = struct.unpack_from("<ii", body)[0], struct.unpack_from("<ii", body)[1]
            elif command == SELECTED:
                tab, place = struct.unpack_from("<ii", body)
                selected[tab] = place
            elif command == NAVIGATION:
                pickle = Pickle(body)
                tab, place = pickle.number(), pickle.number()
                pages.setdefault(tab, {})[place] = (pickle.text(), pickle.text16())
            elif command == SET_GROUP:
                tab, high, low, has = struct.unpack_from("<i4xQQ?", body)
                member[tab] = (high, low) if has else None
            elif command == GROUP_NAME:
                pickle = Pickle(body)
                key = struct.unpack("<QQ", pickle.take(16))
                names[key] = pickle.text16()
            elif command == TAB_CLOSED:
                closed.add(("tab", struct.unpack_from("<i", body)[0]))
            elif command == WINDOW_CLOSED:
                closed.add(("window", struct.unpack_from("<i", body)[0]))
        except (struct.error, ValueError):
            continue  # 版本不同、读不懂的那一条跳过
    found: dict[str, list[tuple[str, str]]] = {}
    for tab in sorted(member, key=lambda tab: (window.get(tab, 0), index.get(tab, 0))):
        name = names.get(member[tab], "")
        if not name.startswith(PREFIX) or ("tab", tab) in closed or ("window", window.get(tab)) in closed or tab not in pages:
            continue
        history = pages[tab]
        url, title = history.get(selected.get(tab, max(history)), history[max(history)])
        if url.startswith(("http://", "https://")) and url not in [old for old, _ in found.setdefault(name, [])]:
            found[name].append((url, title))
    return found


def read() -> dict[str, list[tuple[str, str]]]:
    """每个用户资料夹只看最新的会话文件，同名群组合在一起。"""
    found: dict[str, list[tuple[str, str]]] = {}
    # 不用 glob：没有权限时它不报错，只当作没有文件
    for folder in (profile / "Sessions" for profile in sorted(CHROME.iterdir())):
        try:
            files = sorted((path for path in folder.iterdir() if path.name.startswith("Session_")), key=lambda path: path.stat().st_mtime)
        except (FileNotFoundError, NotADirectoryError):
            continue
        if files:
            for name, tabs in groups(files[-1].read_bytes()).items():
                found.setdefault(name, []).extend(tab for tab in tabs if tab not in found[name])
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description="取出 Chrome 里 ggame_ 开头的标签页群组")
    parser.add_argument("name", nargs="?", help="群组名，不写就列出全部")
    args = parser.parse_args()
    try:
        found = read()
    except PermissionError:
        sys.exit("没有权限读取 Chrome 资料夹，被 macOS 的隐私设置拦住了。换到 Claude 的终端面板里运行同一条命令。")
    except FileNotFoundError:
        sys.exit(f"没有找到 Chrome 资料夹：{CHROME}")
    if not args.name:
        for name, tabs in found.items():
            print(f"{name}\t{len(tabs)} 个标签页")
        return
    if args.name not in found:
        sys.exit(f"没有找到开着的群组 {args.name}。Chrome 里折叠着没关系，已经关掉或只存在书签栏的要先打开。")
    for url, title in found[args.name]:
        print(f"{url}\t{title}")


if __name__ == "__main__":
    main()
