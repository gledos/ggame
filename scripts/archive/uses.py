# /// script
# requires-python = ">=3.12"
# dependencies = ["ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""标明条目参考了来源里的什么，记在 Zotero 的「参考文字」「参考图片」等标签里。archive.py --uses 也用这里的规则。

    uv run scripts/archive/uses.py docs/路径/页面.md                       列出这一页的来源标了什么
    uv run scripts/archive/uses.py docs/路径/页面.md text,image 原网址 …   改标签，换掉以前标的

标明没有参考图片的，如果只是因为网络存档漏了图才列入频道待发清单，会一起移走。
Zotero 文件夹不按页面路径时，加 --zotero-folder（同 archive.py）。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import channel_queue  # noqa: E402
import site_rules  # noqa: E402
import zotero_local as zot  # noqa: E402

TAGS = {"text": "参考文字", "image": "参考图片", "video": "参考视频", "audio": "参考声音"}
HELP = "条目参考了来源里的什么：text 文字、image 图片、video 视频、audio 声音，几种用逗号隔开"


def parse(text: str) -> tuple[str, ...]:
    kinds = text.split(",")
    if not set(kinds) <= TAGS.keys():
        raise argparse.ArgumentTypeError(f"只能写 {'、'.join(TAGS)}，几种用英文逗号隔开")
    return tuple(kind for kind in TAGS if kind in kinds)


def of(item: dict) -> tuple[str, ...]:
    """Zotero 条目标了哪几种；空的表示没有标过。"""
    tags = {tag["tag"] for tag in item.get("tags", [])}
    return tuple(kind for kind, tag in TAGS.items() if tag in tags)


def label(kinds: tuple[str, ...]) -> str:
    return "、".join(TAGS[kind] for kind in kinds) or "没有标"


def mark(key: str, kinds: tuple[str, ...], replace: bool = False) -> tuple[str, ...]:
    """打标签，返回现在标了哪几种。默认只添加，replace=True 时换掉以前标的；别的标签不动。"""
    item = zot.get(f"/items/{key}")["data"]
    had = of(item)
    want = tuple(kind for kind in TAGS if kind in kinds or (not replace and kind in had))
    if want != had:
        zot.set_tags(item, [tag for tag in item.get("tags", []) if tag["tag"] not in TAGS.values()] + [{"tag": TAGS[kind]} for kind in want])
    return want


def needs_images(kinds: tuple[str, ...]) -> bool:
    """网络存档漏了图要不要补。没有标过的不知道用没用到，当作要补。"""
    return not kinds or "image" in kinds


def reminder(kinds: tuple[str, ...]) -> str:
    if not kinds:
        return "没有标明参考了什么，用 uses.py 补上"
    if set(kinds) - {"text"}:
        return f"{label(kinds)}：打开存档，确认用到的图片、视频、声音本身存下来了"
    return ""


def leave_queue(url: str) -> bool:
    """只因为漏了图才待发的，移出清单。两种存档都没存成的照样要发。"""
    item = next((item for item in channel_queue.every() if site_rules.cited_url(item["url"]) == url), None)
    return bool(item and item.get("why") and channel_queue.drop(item["url"]))


def main() -> None:
    parser = argparse.ArgumentParser(description="标明条目参考了来源里的什么。")
    parser.add_argument("page", type=Path, help="docs/路径/页面.md")
    parser.add_argument("uses", nargs="?", type=parse, help=HELP)
    parser.add_argument("urls", nargs="*", help="来源的原网址")
    parser.add_argument("--zotero-folder", help="Zotero 文件夹（ggame_mac 之下），默认按页面路径")
    args = parser.parse_args()
    if args.uses and not args.urls:
        parser.error("要写原网址")
    folder = zot.page_folder(args.page, args.zotero_folder)
    collection = zot.find_collection(folder)
    if not collection:
        sys.exit(f"uses.py: Zotero 里没有 {folder}")
    items = zot.items(collection)
    if not args.uses:
        for item in items:
            print(f"{label(of(item))}\t{item.get('title', '')}\t{item.get('url', '')}")
        return
    found = {item.get("url"): item["key"] for item in items}
    missing = False
    for url in (site_rules.cited_url(site_rules.open_url(url)) for url in args.urls):
        if url not in found:
            print(f"没有找到：{url}")
            missing = True
            continue
        mark(found[url], args.uses, replace=True)
        gone = not needs_images(args.uses) and leave_queue(url)
        print(f"{label(args.uses)}：{url}" + ("（已移出频道待发清单）" if gone else ""))
    if missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
