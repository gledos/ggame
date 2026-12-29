"""读 Lia 平时的 Chrome 里已经打开的标签页，存成单个 HTML 文件。给锁推等要登录才能看的网页用。

平时由 archive.py --open-tab 调用，结果只存进本机的 Zotero。只读：不新开、不刷新、不滚动、不切换标签页，也不让窗口跳到前面。
Chrome 要开着「檢視 → 開發人員 → 允許 Apple 事件的 JavaScript」（Lia 已经常开）。小红书不能用，见 .github/LIA-ARCHIVE.md。
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
import urllib.parse
from pathlib import Path

from capture import AB_EXTENSIONS, SINGLEFILE_OPTIONS
from chrome import NO_COOKIES
from judge import looks_blocked, normalize, page_text

LIST = """tell application id "com.google.Chrome"
  set out to ""
  set sep to character id 9 -- 在 Chrome 里 tab 指标签页，不是制表符
  repeat with w in windows
    repeat with t in tabs of w
      set out to out & (id of w) & sep & (id of t) & sep & (URL of t) & linefeed
    end repeat
  end repeat
  return out
end tell"""
RUN = """on run argv
  set js to read (POSIX file (item 3 of argv)) as «class utf8»
  tell application id "com.google.Chrome"
    repeat with w in windows
      if ((id of w) as text) is (item 1 of argv) then
        repeat with t in tabs of w
          if ((id of t) as text) is (item 2 of argv) then return execute t javascript js
        end repeat
      end if
    end repeat
  end tell
  error "标签页已经关掉"
end run"""


class TabError(RuntimeError):
    """标签页没有打开，或者读不到。"""


def osascript(script: str, *args: str) -> str:
    try:
        done = subprocess.run(["osascript", "-e", script, *args], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired as error:
        raise TabError("Chrome 没有回应") from error
    if done.returncode:
        raise TabError(f"读不到 Chrome 的标签页：{done.stderr.strip()[:200]}")
    return done.stdout.rstrip("\n")


def same_page(one: str, other: str) -> bool:
    """网址是不是同一页：不看 # 后面和末尾的斜杠。主页和它下面的帖子不算同一页。"""
    return urllib.parse.urldefrag(one)[0].rstrip("/") == urllib.parse.urldefrag(other)[0].rstrip("/")


def find(url: str) -> tuple[str, str]:
    if subprocess.run(["pgrep", "-xq", "Google Chrome"]).returncode:  # 没开时 AppleScript 会把它打开
        raise TabError("Chrome 没有开着")
    for line in osascript(LIST).splitlines():
        window, tab, address = line.split("\t", 2)
        if same_page(address, url):
            return window, tab
    raise TabError(f"Chrome 里没有打开这一页，请 Lia 先打开：{url}")


def read(url: str, wait: int = 60) -> bytes:
    host = urllib.parse.urlsplit(url).hostname or ""
    if f".{host}".endswith(tuple("." + site for site in NO_COOKIES)):
        raise TabError("小红书不能用脚本读 Lia 登录着的网页")
    library = AB_EXTENSIONS[1] / "lib" / "single-file.js"
    if not library.exists():
        raise TabError(f"没有 SingleFile：{library}")
    place = find(url)
    options = json.dumps(SINGLEFILE_OPTIONS | {"loadDeferredImages": False})  # 加载延迟的图片要滚动网页
    with tempfile.TemporaryDirectory() as folder:
        def run(js: str) -> str:
            path = Path(folder) / "run.js"
            path.write_text(js, encoding="utf-8")
            return osascript(RUN, *place, str(path))

        start = (library.read_text(encoding="utf-8") + "\n;window.__ggame='';(async()=>{try{window.__ggame=(await singlefile.getPageData("
            + options + ")).content}catch(e){window.__ggame='错误：'+e}})();''")
        try:
            run(start)
        except TabError:  # 标签页的编号可能刚好变了，重新找一次
            place = find(url)
            run(start)
        deadline = time.monotonic() + wait
        while run("String((window.__ggame||'').length)") in ("", "0"):
            if time.monotonic() > deadline:
                raise TabError("标签页没有在一分钟内存好")
            time.sleep(1)
        body = run("(()=>{const r=window.__ggame;delete window.__ggame;return r})()").encode()
    if not body.startswith(b"<!DOCTYPE"):
        raise TabError(f"标签页没有存成：{body[:200].decode(errors='replace')}")
    if looks_blocked(body) or len(normalize(page_text(body))) < 10:
        raise TabError("标签页里没有正文，可能还没加载完，或者停在登录页")
    return body
