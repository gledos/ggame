# /// script
# requires-python = ">=3.12"
# dependencies = ["requests>=2.32", "cryptography>=45", "ruamel.yaml>=0.18", "playwright>=1.55"]
# ///
"""取哔哩哔哩视频的字幕，存成带时间的文本，供写稿时查。只读，不下载视频。

B 站登录后才给字幕，要读 Chrome 里那个网站的登录，所以在终端面板里运行（见 LIA-ARCHIVE-DETAILS「要登录才能看的内容」）：

    uv run scripts/archive/subtitle.py 输出目录 名字=视频网址 [名字=视频网址 …]

存成 名字.txt：开头是 URL、TITLE、AUTHOR、DATE，后面一行一句，前面是分:秒。有几个分 P 的都取。
字幕多半是自动生成的，会听错人名和术语：只当线索，引用前对照原视频。画面上的字不在里面。
退出码 1：有没取到的，原因打印在那一行。
"""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import requests  # noqa: E402
from chrome import ChromeError, cookie_hosts, read_cookies  # noqa: E402
from download import UA  # noqa: E402
from machine_lock import drop_proxies  # noqa: E402

VIDEO = re.compile(r"bilibili\.com/video/(?:(BV[A-Za-z0-9]{10})|av(\d+))")
HOME = "https://www.bilibili.com/"


class Missing(RuntimeError):
    """没取到，写明原因。"""


def ask(path: str, cookies: dict | None = None, **query) -> dict:
    """公开接口不带登录，只有要字幕时才带，而且只发给 B 站。"""
    answer = requests.get(f"https://api.bilibili.com/x/{path}", params=query, cookies=cookies, timeout=20,
                          headers={"User-Agent": UA, "Referer": HOME}).json()
    if answer.get("code"):
        raise Missing(f"B 站返回 {answer['code']}：{answer.get('message')}")
    return answer["data"]


def choose(found: list[dict]) -> dict | None:
    """先要上传者自己做的，再要自动生成的；同类里先要中文。"""
    usable = [one for one in found if one.get("subtitle_url")]
    return min(usable, key=lambda one: (one["lan"].startswith("ai-"), "zh" not in one["lan"]), default=None)


def lines(body: list[dict]) -> str:
    return "\n".join(f"{int(one['from']) // 60}:{int(one['from']) % 60:02} {one['content'].strip()}" for one in body)


def read(url: str, cookies: dict) -> str:
    if not (video := VIDEO.search(url)):
        raise Missing("不是 B 站视频的网址")
    data = ask("web-interface/view", **({"bvid": video[1]} if video[1] else {"aid": video[2]}))
    parts = []
    for page in data["pages"]:
        listed = ask("player/wbi/v2", cookies, aid=data["aid"], cid=page["cid"])
        chosen = choose((listed.get("subtitle") or {}).get("subtitles") or [])
        name = f"P{page['page']} {page['part']}" if len(data["pages"]) > 1 else ""
        if chosen:
            link = chosen["subtitle_url"]
            body = requests.get("https:" + link if link.startswith("//") else link, timeout=20, headers={"User-Agent": UA, "Referer": HOME}).json()["body"]
            made = "自动生成" if chosen["lan"].startswith("ai-") else "上传者提供"
            parts.append(f"{name}〔字幕：{chosen['lan_doc']}，{made}〕\n{lines(body)}".strip())
        elif listed.get("need_login_subtitle"):
            raise Missing("登录没有带上，或者已经过期")
        else:
            parts.append(f"{name}〔没有字幕〕")
    if all(part.endswith("〔没有字幕〕") for part in parts):
        raise Missing("这个视频没有字幕")
    day = time.strftime("%Y-%m-%d", time.gmtime(data["pubdate"] + 8 * 3600))
    return f"URL {HOME}video/{data['bvid']}/\nTITLE {data['title']}\nAUTHOR {data['owner']['name']}\nDATE {day}\n" + "\n\n".join(parts) + "\n"


def main() -> int:
    wanted = [argument.partition("=") for argument in sys.argv[2:]]
    if not wanted or not all(re.fullmatch(r"[\w-]+", name) and url.startswith("http") for name, _, url in wanted):
        sys.exit("用法：subtitle.py 输出目录 名字=视频网址 …")
    drop_proxies()
    try:
        cookies = {one["name"]: one["value"] for one in read_cookies(cookie_hosts(HOME))}
    except ChromeError as error:
        sys.exit(f"subtitle.py: {error}。这个脚本要在终端面板里运行。")
    if "SESSDATA" not in cookies:
        sys.exit("subtitle.py: Chrome 里没有登录 B 站。")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, _, url in wanted:
        try:
            text = read(url, cookies)
        except (Missing, requests.RequestException, ValueError, KeyError) as error:
            failed = 1
            print(f"{name} 没取到：{error if isinstance(error, Missing) else type(error).__name__}", flush=True)
            continue
        (out / f"{name}.txt").write_text(text, encoding="utf-8")
        print(f"{name} 字{len(text)} {out / name}.txt", flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main())
