"""把 Zotero 条目的标题、日期、网址和文件夹存一份在本机，供 search.py 查，不用每次都问 Zotero。

只存这几项，不存网页和 PDF，约几 MB，在 ~/.local/share/ggame-archive/zotero-items.json，删掉会自动重建。
每次先问 Zotero 全部条目的版本号（约 0.1 秒），只重新取版本变了的；删掉的、移进回收站的一起去掉。
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import zotero_local as zot

FILE = Path.home() / ".local" / "share" / "ggame-archive" / "zotero-items.json"
KEEP = ("parentItem", "title", "date", "url", "collections")


def ask(path: str):
    with zot.OPENER.open(zot.API + path, timeout=30) as response:
        return json.loads(response.read())


def update(library: str, saved: dict) -> bool:
    """更新一个文库，返回有没有变化。"""
    items, changed = saved.setdefault("items", {}), False
    versions = ask(f"{library}/items?format=versions")
    for key in items.keys() - versions.keys():
        del items[key]
        changed = True
    new = [key for key, version in versions.items() if items.get(key, {}).get("version") != version]
    batches = [new[i:i + 50] for i in range(0, len(new), 50)]
    with ThreadPoolExecutor(4) as pool:
        for batch in pool.map(lambda keys: ask(f"{library}/items?limit=100&itemKey={','.join(keys)}"), batches):
            for item in batch:
                items[item["key"]] = {"version": item["version"]} | {name: item["data"][name] for name in KEEP if item["data"].get(name)}
    folders = ask(f"{library}/collections?format=versions")
    if folders != saved.get("folder_versions"):
        every, start = [], 0
        while page := ask(f"{library}/collections?limit=100&start={start}"):
            every += page
            start += 100
        saved["folders"] = {c["key"]: [c["data"]["name"], c["data"].get("parentCollection") or ""] for c in every}
        saved["folder_versions"], changed = folders, True
    return changed or bool(new)


def load() -> tuple[dict[str, dict], dict[str, list[str]]]:
    """（条目 KEY: 各项, 文件夹 KEY: [名称, 上级]），个人文库和群组文库合在一起。Zotero 没开时用上次存下的。"""
    try:
        saved = json.loads(FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    try:
        names = ["/users/0"] + [f"/groups/{group['id']}" for group in ask("/users/0/groups")]
        changed = saved.keys() != set(names)
        saved = {name: saved.get(name, {}) for name in names}
        for name in names:
            changed |= update(name, saved[name])
        if changed:
            FILE.parent.mkdir(parents=True, exist_ok=True)
            part = FILE.with_suffix(f".{os.getpid()}.part")
            part.write_text(json.dumps(saved, ensure_ascii=False), encoding="utf-8")
            part.replace(FILE)
    except OSError as error:
        print(f"连不上 Zotero（{error}），" + ("用上次存下的标题和网址，新存的可能没有。" if saved else "它的结果没有标题和网址。"), file=sys.stderr)
    items = {key: item for library in saved.values() for key, item in library.get("items", {}).items()}
    return items, {key: folder for library in saved.values() for key, folder in library.get("folders", {}).items()}
