"""备用资料：和审查有关、暂时没写进脚注的来源，存在 Zotero 的 ggame_mac/备用/<页面路径>，不知道归哪一页的放 备用/未归类。

archive.py --spare 存，只存本地快照，不提交网络存档。以后正式引用时照常运行 archive.py，它会把条目从备用移到页面文件夹，不另建一条。
"""

from __future__ import annotations

from pathlib import Path

import zotero_cache
import zotero_local as zot
from library import citations, page_names, pages, same

NAME = "备用"


def folder(page: Path | None, override: str | None = None) -> str:
    inside = zot.page_folder(page, override).removeprefix("ggame_mac/") if page or override else "未归类"
    return f"ggame_mac/{NAME}/{inside}"


def found(url: str) -> list[tuple[str, dict, list[str]]]:
    """Zotero 里网址相同的条目：（KEY, 各项, 所在的页面文件夹）。回收站里的不算。"""
    items, folders = zotero_cache.load()
    names, wanted = page_names(folders), same(url)
    return [(key, item, [names[c] for c in item.get("collections", []) if c in names])
            for key, item in items.items() if "parentItem" not in item and item.get("url") and same(item["url"]) == wanted]


def known(url: str) -> str:
    """已经有这个来源时，说明在哪里；没有时返回空。"""
    where = [f"Zotero {key}（{'、'.join(names) or '不在页面文件夹里'}）" for key, _, names in found(url)]
    return "；".join(where + [f"docs/{page}.md" for page in sorted(citations(pages()).get(same(url), ()))])


def promote(url: str, collection: str) -> str:
    """要正式引用的来源在备用里时，移到页面文件夹，返回它的 KEY。条目、本地快照都不变。"""
    for key, old, names in found(url):
        if old["url"] != url or not any(name.startswith(NAME + "/") for name in names):  # 网址写法不同的（http、www），save_to_zotero 认不出来
            continue
        item, names = zot.get(f"/items/{key}")["data"], page_names(zotero_cache.load()[1])
        kept = [c for c in item["collections"] if c != collection and not names.get(c, "").startswith(NAME + "/")]
        zot.set_collections(item, [*kept, collection])
        return key
    return ""
