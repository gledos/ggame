#!/usr/bin/env python3
"""构建后运行：把 GitHub 仓库的参与者写进致谢页的「参与者」一节。

从 GitHub API 取 gledos/ggame 的参与者（不含机器人），头像下载到 site/assets/contributors/，
读者打开页面时不会连接 GitHub。取不到时（离线、超出频率限制）保留页面里原有的
「GitHub 上的参与者」链接卡片，不让构建失败。

设置了 GITHUB_TOKEN 环境变量时带上它，频率限制更宽松（CI 里用 github.token）。
"""
import html
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

REPO = "gledos/ggame"
ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGE = SITE / "mkdocs" / "致谢.html"
AVATARS = SITE / "assets" / "contributors"
UA = "ggame-wiki-build"


def get(url, api=False):
    headers = {"User-Agent": UA}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15) as r:
        return r.read(), r.headers.get_content_type()


def contributors():
    people, page = [], 1
    while True:
        data, _ = get(f"https://api.github.com/repos/{REPO}/contributors?per_page=100&page={page}", api=True)
        batch = json.loads(data)
        people += [c for c in batch if c.get("type") == "User"]
        if len(batch) < 100:
            return people
        page += 1


def card(c):
    login = html.escape(c["login"])
    data, ctype = get(f"https://avatars.githubusercontent.com/u/{c['id']}?s=96&v=4")
    ext = {"image/png": "png", "image/jpeg": "jpg", "image/gif": "gif", "image/webp": "webp"}.get(ctype, "png")
    AVATARS.mkdir(parents=True, exist_ok=True)
    (AVATARS / f"{c['id']}.{ext}").write_bytes(data)
    return (f'<li><a href="https://github.com/{login}">'
            f'<img class="credits-avatar off-glb" src="../assets/contributors/{c["id"]}.{ext}" alt="" width="48" height="48" loading="lazy">'
            f'<strong>{login}</strong>提交 {c["contributions"]} 次</a></li>')


def main():
    text = PAGE.read_text(encoding="utf-8")
    m = re.search(r'(<div class="credits credits-people"[^>]*>\s*)<ul>.*?</ul>', text, re.S)
    if not m:
        sys.exit(f"{PAGE.relative_to(ROOT)} 里没有找到参与者一节（<div class=\"credits credits-people\">）")
    try:
        cards = [card(c) for c in contributors()]
    except Exception as e:  # 网络问题不影响构建
        print(f"contributors：取不到 GitHub 参与者（{e}），保留原有的链接卡片。")
        return
    PAGE.write_text(text[:m.start()] + m.group(1) + "<ul>\n" + "\n".join(cards) + "\n</ul>" + text[m.end():], encoding="utf-8")
    print(f"contributors：写入了 {len(cards)} 位参与者。")


if __name__ == "__main__":
    main()
