"""读写本机 Zotero（Zotero 10 的本地 API）。

读取不需要授权；写入需要 zotero-mcp 授权后保存在 ~/.config/zotero-mcp/config.json 的本地 API 密钥
（运行一次 `zotero-mcp authorize-local` 并选「总是允许」）。上传文件附件交给 zotero-cli。
"""

from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from machine_lock import machine_lock

API = "http://127.0.0.1:23119/api"
USER = API + "/users/0"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
CONFIG = Path.home() / ".config" / "zotero-mcp" / "config.json"

USES = ("文字", "图片", "视频", "声音")  # 条目参考了来源里的什么，标签写作「参考文字」等
IA, AT, AT_SHORT = "Internet Archive", "Archive Today", "Archive Today（短链）"


class ZoteroError(RuntimeError):
    pass


def _find_key(data) -> str | None:
    if isinstance(data, dict):
        for name, value in data.items():
            if isinstance(value, str) and "key" in name.lower() and len(value) > 10:
                return value
            found = _find_key(value)
            if found:
                return found
    return None


def _write_headers() -> dict:
    try:
        key = _find_key(json.loads(CONFIG.read_text(encoding="utf-8")))
    except OSError as error:
        raise ZoteroError(f"读不到 {CONFIG}：请先运行 `zotero-mcp authorize-local` 并选「总是允许」。") from error
    if not key:
        raise ZoteroError(f"{CONFIG} 里没有本地 API 密钥。")
    with OPENER.open(API + "/", timeout=10) as response:
        server_id = response.headers.get("Zotero-Server-ID")
    if not server_id:
        raise ZoteroError("这个 Zotero 版本不支持本地写入（需要 Zotero 10 以上）。")
    return {"Zotero-API-Key": key, "Zotero-Server-ID": server_id, "Content-Type": "application/json"}


_HEADERS: dict | None = None


def _request(method: str, path: str, body=None, extra: dict | None = None):
    global _HEADERS
    headers = {}
    if method != "GET":
        _HEADERS = _HEADERS or _write_headers()
        headers = {**_HEADERS, **(extra or {})}
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(USER + path, data=data, method=method, headers=headers)
    try:
        with OPENER.open(request, timeout=30) as response:
            text = response.read().decode()
    except urllib.error.HTTPError as error:
        raise ZoteroError(f"{method} {path} 失败：HTTP {error.code} {error.read().decode()[:300]}") from error
    except OSError as error:
        raise ZoteroError(
            f"连不上 Zotero（{error}）。请确认 Zotero 正在运行，并已开启「允许此计算机上的其他应用程序与 Zotero 通信」。"
        ) from error
    return json.loads(text) if text.strip() else None


def get(path: str):
    return _request("GET", path)


def _created_key(result: dict) -> str:
    successful = result.get("successful") or result.get("success") or {}
    if not successful:
        raise ZoteroError(f"Zotero 没有建立对象：{json.dumps(result, ensure_ascii=False)[:300]}")
    first = next(iter(successful.values()))
    return first["key"] if isinstance(first, dict) else first


def collections() -> list[dict]:
    out, start = [], 0
    while True:
        page = get(f"/collections?limit=100&start={start}")
        out += [c["data"] for c in page]
        if len(page) < 100:
            return out
        start += 100


def ensure_collection(path: str) -> str:
    """按「ggame_mac/game/Steam」这样的路径找文件夹，缺的逐级建立，返回最后一级的 KEY。

    查找和建立之间占着锁，免得两个进程同时建出两个同名文件夹。"""
    with machine_lock("zotero"):
        return _ensure_collection(path)


def find_collection(path: str) -> str:
    """已有文件夹的 KEY；没有时返回空，不新建。"""
    existing, parent = collections(), False
    for name in [part for part in path.split("/") if part]:
        match = next((c for c in existing if c["name"] == name and (c.get("parentCollection") or False) == parent), None)
        if not match:
            return ""
        parent = match["key"]
    return parent or ""


def _ensure_collection(path: str) -> str:
    existing = collections()
    parent: str | bool = False
    for name in [part for part in path.split("/") if part]:
        match = next((c for c in existing if c["name"] == name and (c.get("parentCollection") or False) == parent), None)
        if match:
            parent = match["key"]
            continue
        key = _created_key(_request("POST", "/collections", [{"name": name, "parentCollection": parent}]))
        existing.append({"key": key, "name": name, "parentCollection": parent})
        parent = key
    return parent  # type: ignore[return-value]


def items(collection: str) -> list[dict]:
    out, start = [], 0
    while True:
        page = get(f"/collections/{collection}/items/top?limit=100&start={start}")
        out += [item["data"] for item in page]
        if len(page) < 100:
            return out
        start += 100


def find_item(collection: str, url: str) -> dict | None:
    return next((item for item in items(collection) if item.get("url") == url), None)


def create_item(fields: dict) -> str:
    return _created_key(_request("POST", "/items", [fields]))


def children(key: str) -> list[dict]:
    return [child["data"] for child in get(f"/items/{key}/children")]


def add_link(parent: str, title: str, url: str) -> None:
    """加一个链接附件；同名同址的已经存在时跳过。"""
    for child in children(parent):
        if child.get("linkMode") == "linked_url" and child.get("title") == title and child.get("url") == url:
            return
    _request(
        "POST",
        "/items",
        [{"itemType": "attachment", "parentItem": parent, "linkMode": "linked_url", "title": title,
          "url": url, "contentType": "text/html", "tags": [], "relations": {}}],
    )


def has_file(parent: str) -> bool:
    return any(c.get("linkMode") in ("imported_file", "imported_url") for c in children(parent))


def attach_file(parent: str, path: Path) -> None:
    result = subprocess.run(["zotero-cli", "--json", "attach", parent, "--file", str(path)], capture_output=True, text=True)
    try:
        ok = json.loads(result.stdout).get("ok")
    except ValueError:
        ok = False
    if not ok:
        raise ZoteroError(f"上传附件失败：{(result.stdout or result.stderr)[-300:]}")


def parse_uses(text: str) -> tuple[str, ...]:
    """「文字,图片」拆成标准顺序的几种；写错了抛出 ValueError。"""
    kinds = {part.strip() for part in text.replace("，", ",").replace("、", ",").split(",") if part.strip()}
    if not kinds or not kinds <= set(USES):
        raise ValueError(f"只能写{'、'.join(USES)}，几种用逗号隔开")
    return tuple(kind for kind in USES if kind in kinds)


def uses(item: dict) -> tuple[str, ...]:
    """这个条目标了参考哪几种；空的表示没有标过。"""
    tags = {tag["tag"] for tag in item.get("tags", [])}
    return tuple(kind for kind in USES if f"参考{kind}" in tags)


def set_uses(key: str, kinds: tuple[str, ...], replace: bool = False) -> tuple[str, ...]:
    """打上「参考……」标签，别的标签不动。默认只添加，replace=True 时换掉原来标的那几种。"""
    item = get(f"/items/{key}")["data"]
    had = uses(item)
    want = tuple(kind for kind in USES if kind in kinds or (not replace and kind in had))
    if want != had:
        ours = {f"参考{kind}" for kind in USES}
        tags = [tag for tag in item.get("tags", []) if tag["tag"] not in ours] + [{"tag": f"参考{kind}"} for kind in want]
        _request("PATCH", f"/items/{key}", {"version": item["version"], "tags": tags})
        if uses(get(f"/items/{key}")["data"]) != want:
            raise ZoteroError(f"{key} 的标签没有写成")
    return want


def update_metadata(item: dict, changes: dict) -> dict:
    """只写指定字段，用读取时的版本防止覆盖编辑中的条目。"""
    if not changes or not changes.keys() <= {"creators", "date", "title", "websiteTitle", "publisher"}:
        raise ValueError("更新字段必须是非空的书目信息")
    path = "/items/" + item["key"]
    _request("PATCH", path, {"version": item["version"], **changes})
    saved = get(path)["data"]
    if any(saved.get(k) != v for k, v in changes.items()):
        raise ZoteroError(f"{item['key']} 的写入结果与预期不同")
    return saved
