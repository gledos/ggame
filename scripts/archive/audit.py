# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "requests>=2.32", "ruamel.yaml>=0.18", "brotli>=1.1"]
# ///
"""排查站内的 Internet Archive 链接：打不开、空白、存成验证页或错误页的列出来。只读，不提交、不改条目。

    uv run scripts/archive/audit.py run [--domains] [--limit 条数]   慢慢查，随时可以中断，再运行就接着查
    uv run scripts/archive/audit.py report                          按网站汇总已经查到的结果

--domains 每个域名只查最近的一份；这一份较旧时，再看同一网址近来的快照，判断网站现在还能不能存。
结果在 ~/.local/share/ggame-archive/audit.jsonl。
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import html
import json
import re
import threading
import time
import urllib.parse
from pathlib import Path

import requests

import archive
import ia_queue

RESULTS = Path.home() / ".local/share/ggame-archive/audit.jsonl"
DOCS = Path(__file__).resolve().parents[2] / "docs"
_START = r"https?://web\.archive\.org/web/(\d{4,14})(?:[a-z]{2}_)?/"
LINK = re.compile("|".join((
    rf"<{_START}([^<>]+)>",  # 尖括号里可以有空格
    rf"\]\({_START}((?:[^()\"]|\([^()]*\))+?)(?=\s*(?:\"[^\"]*\")?\))",  # 链接目标：网址里可能有空格和方括号
    rf"{_START}((?:https?:)?[^\s()<>\"\]]+(?:\([^\s()<>]*\)[^\s()<>\"\]]*)*)",
)))
RECENT = "20250701"  # 比这更早的快照说明不了网站现在的情况
LARGEST, SECONDS = 3_000_000, 60  # 每份最多读多少字节、多少秒
WORKERS = 2  # 实际快慢由 ia_queue 的队列决定，和别的会话合起来最多两路
BAD = ("打不开", "验证页或错误页", "空白")
_pause = threading.Event()
_write = threading.Lock()


def links(docs: Path = DOCS) -> dict[tuple[str, str], list[str]]:
    """(时间, 原网址) → 出现的位置。"""
    found = collections.defaultdict(list)
    for page in sorted(docs.rglob("*.md")):
        for number, line in enumerate(page.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for groups in LINK.findall(line):
                stamp, url = [part for part in groups if part]
                place = f"{page.relative_to(docs)}:{number}"
                if place not in found[stamp, url]:
                    found[stamp, url].append(place)
    return found


def host_of(url: str) -> str:
    return (urllib.parse.urlsplit(url if "//" in url else f"//{url}").hostname or "").removeprefix("www.")


def judge(status: int, kind: str, body: bytes) -> tuple[str, str, str]:
    """返回 (结论, 标题, 正文开头)。"""
    if status >= 400:
        return "打不开", "", ""
    if archive.is_pdf(body, kind) or "officedocument" in kind or not re.search("html|text|xml|json", kind or "html"):
        return "文件", "", ""
    if body.strip() and re.match("text/plain|application/json", kind):
        return "有正文", "", re.sub(r"\s+", " ", archive.decode_html(body)[:2000]).strip()[:400]
    page = archive.decode_html(body)
    title = re.search(r"<title[^>]*>([^<]*)", page, re.I)
    text = re.sub(r"\s+", " ", archive.page_text(body) or "").strip()
    if len(archive.normalize(text)) < 500 and archive.looks_blocked(body):  # 正文长的只是提到了「登录」「验证」
        verdict = "验证页或错误页"
    else:
        verdict = "空白" if len(archive.normalize(text)) < 50 else "有正文"
    return verdict, html.unescape(title[1]).strip()[:80] if title else "", text[:400]


def get(session: requests.Session, url: str, params: dict | None = None) -> requests.Response:
    """直连；忙或断线时等一等再试，两个线程一起停。"""
    problem = ""
    for wait in (5, 20, 60, 120):
        while _pause.is_set():
            time.sleep(1)
        try:
            with ia_queue.turn(url):
                reply = session.get(url, params=params, timeout=40, stream=True)
                # 只读开头：视频、安装包不必整个下载，一直断续传来数据的连接也不能占住线程
                body, deadline = b"", time.monotonic() + SECONDS
                for part in reply.iter_content(65536):
                    body += part
                    if len(body) >= LARGEST or time.monotonic() > deadline:
                        break
                reply._content = body
                reply.close()
                if reply.status_code == 429:
                    ia_queue.pause(url, reply.headers.get("Retry-After"))
            if reply.status_code not in (429, 502, 503, 504):
                return reply
            problem = str(reply.status_code)
        except requests.RequestException as error:
            problem = type(error).__name__
        if not _pause.is_set():
            _pause.set()
            time.sleep(wait)
            _pause.clear()
        else:
            time.sleep(1)
    raise RuntimeError(problem)


def check(session: requests.Session, stamp: str, url: str, recent: bool) -> dict:
    row = {"stamp": stamp, "url": url, "host": host_of(url)}
    try:
        reply = get(session, f"https://web.archive.org/web/{stamp}id_/{url}")
        row["status"], row["final"] = reply.status_code, reply.url
        row["verdict"], row["title"], row["text"] = judge(reply.status_code, reply.headers.get("Content-Type", ""), reply.content)
        row["size"] = len(reply.content)
        if row["status"] == 404:  # 索引里有却打不开，可能是 Internet Archive 暂时取不出来，要过几天再查
            time.sleep(1)
            index = get(session, "https://web.archive.org/cdx/search/cdx",
                        {"url": url, "from": stamp, "to": stamp, "limit": "1", "fl": "timestamp,statuscode"})
            row["indexed"] = bool(index.ok and index.text.strip())
        if recent and stamp < RECENT:
            time.sleep(1)
            index = get(session, "https://web.archive.org/cdx/search/cdx",
                        {"url": url, "from": RECENT, "limit": "-3", "fl": "timestamp,original,statuscode"})
            rows = [line.split() for line in index.text.splitlines() if len(line.split()) == 3] if index.ok else []
            row["recent"] = [[r[0], r[2]] for r in rows]
            if rows and rows[-1][2] == "200":
                time.sleep(1)
                again = get(session, f"https://web.archive.org/web/{rows[-1][0]}id_/{rows[-1][1]}")
                row["recent_verdict"], _, row["recent_text"] = judge(again.status_code, again.headers.get("Content-Type", ""), again.content)
    except Exception as error:  # noqa: BLE001 —— 一条出错不影响其余几千条，以后可以重查
        row["error"] = str(error)[:100] or type(error).__name__
    time.sleep(1)
    return row


def done() -> dict[tuple[str, str], dict]:
    if not RESULTS.exists():
        return {}
    rows = [json.loads(line) for line in RESULTS.read_text(encoding="utf-8").split("\n") if line.strip()]  # 标题里可能有 U+2028，不能用 splitlines
    return {(row["stamp"], row["url"]): row for row in rows}


def run(domains: bool, limit: int | None) -> None:
    known = {key for key, row in done().items() if "error" not in row}
    todo = sorted(links(), reverse=True)
    if domains:
        newest: dict[str, tuple[str, str]] = {}
        for key in todo:
            newest.setdefault(host_of(key[1]), key)
        todo = list(newest.values())
    todo = [key for key in todo if key not in known]
    # 同一网站的网址错开查
    turn: collections.Counter = collections.Counter()
    order = []
    for key in todo:
        turn[host_of(key[1])] += 1
        order.append((turn[host_of(key[1])], key))
    todo = [key for _, key in sorted(order, key=lambda item: item[0])][:limit]
    print(f"要查 {len(todo)} 条", flush=True)
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    local = threading.local()
    started = time.time()

    def one(key):
        if not hasattr(local, "session"):
            local.session = requests.Session()
            local.session.trust_env = False
        row = check(local.session, *key, recent=domains)
        with _write, RESULTS.open("a", encoding="utf-8") as out:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")

    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for number, _ in enumerate(pool.map(one, todo), 1):
            if number % 100 == 0:
                print(f"{number}/{len(todo)}，已用 {(time.time() - started) / 60:.0f} 分钟", flush=True)
    print("查完了", flush=True)


def report() -> None:
    places, rows = links(), done()
    print(f"站内 {len(places)} 条，已查 {sum('error' not in r for r in rows.values())} 条，暂时查不了 {sum('error' in r for r in rows.values())} 条")
    print(dict(collections.Counter(r.get("verdict", "查不了") for r in rows.values())))
    hosts = collections.defaultdict(list)
    for key, row in rows.items():
        if row.get("verdict") in BAD or row.get("recent_verdict") in BAD or any(code[1][0] in "45" for code in row.get("recent", [])):
            hosts[row["host"]].append((key, row))
    for host, found in sorted(hosts.items(), key=lambda item: -len(item[1])):
        print(f"\n## {host}（{len(found)}）")
        for key, row in found[:5]:
            print(f"  {key[0][:8]} {row.get('verdict')} {row.get('status')}{'（索引里有）' if row.get('indexed') else ''} 近来 {row.get('recent')} {row.get('recent_verdict', '')} {key[1][:80]} "
                  f"| {row.get('title', '')[:30]} ¦ {row.get('text', '')[:60]} | {places.get(key, ['?'])[0]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="排查站内的 Internet Archive 链接。")
    parser.add_argument("action", choices=("run", "report"))
    parser.add_argument("--domains", action="store_true", help="每个域名只查最近的一份，并看网站现在还能不能存")
    parser.add_argument("--limit", type=int, help="最多查几条")
    options = parser.parse_args()
    if options.action == "run":
        run(options.domains, options.limit)
    else:
        report()


if __name__ == "__main__":
    main()
