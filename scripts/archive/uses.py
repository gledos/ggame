"""给已经在 Zotero 里的来源标明，条目参考了它的文字、图片、视频还是声音。

    python3 scripts/archive/uses.py docs/路径/页面.md                      列出这一页的来源标了什么
    python3 scripts/archive/uses.py docs/路径/页面.md 文字,图片 原网址 …   改标签，换掉以前标的

标明没有参考图片的，如果只是因为网络存档漏了图才列入频道待发清单，会一起移走。
Zotero 文件夹不按页面路径时，加 --zotero-folder（同 archive.py）。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import channel_queue
import zotero_local as zot


def folder_of(page: Path, override: str | None) -> str:
    if override:
        return f"ggame_mac/{override.strip('/')}"
    parts = page.with_suffix("").parts
    if "docs" not in parts:
        sys.exit("uses.py: 页面写成 docs/路径/页面.md")
    return "/".join(["ggame_mac", *parts[parts.index("docs") + 1:]])


def leave_queue(url: str) -> bool:
    """只因为漏了图才待发的，移出清单。两种存档都没存成的照样要发。"""
    item = next((item for item in channel_queue.every() if item["url"] == url), None)
    return bool(item and item.get("why") and channel_queue.drop(url))


def main() -> None:
    parser = argparse.ArgumentParser(description="标明条目参考了来源里的什么。")
    parser.add_argument("page", type=Path, help="docs/路径/页面.md")
    parser.add_argument("uses", nargs="?", help="文字、图片、视频、声音，几种用逗号隔开")
    parser.add_argument("urls", nargs="*", help="来源的原网址")
    parser.add_argument("--zotero-folder", help="Zotero 文件夹（ggame_mac 之下），默认按页面路径")
    args = parser.parse_args()
    folder = folder_of(args.page, args.zotero_folder)
    collection = zot.find_collection(folder)
    if not collection:
        sys.exit(f"uses.py: Zotero 里没有 {folder}")
    if not args.uses:
        for item in zot.items(collection):
            print(f"{'、'.join(zot.uses(item)) or '没有标'}\t{item.get('title', '')}\t{item.get('url', '')}")
        return
    try:
        kinds = zot.parse_uses(args.uses)
    except ValueError as error:
        sys.exit(f"uses.py: {error}")
    if not args.urls:
        parser.error("要写原网址")
    missing = False
    for url in args.urls:
        item = zot.find_item(collection, url)
        if not item:
            print(f"没有找到：{url}")
            missing = True
            continue
        zot.set_uses(item["key"], kinds, replace=True)
        gone = "图片" not in kinds and leave_queue(url)
        print(f"参考{'、'.join(kinds)}：{url}" + ("（已移出频道待发清单）" if gone else ""))
    if missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
