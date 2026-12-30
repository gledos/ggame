"""从本站媒体库下载图片。

画图的脚本一改，分享图的缓存就全部作废，所以下载单独放一个文件，改这里不用重画。
"""
from http.client import HTTPException, HTTPSConnection
import sys
import time
from urllib.parse import quote, unquote, urlsplit

TRIES = 5  # 取图时断线，最多试几次；间隔 2、4、8、16 秒，熬得过约半分钟的断网


def read_bytes(url):
    for tried in range(1, TRIES + 1):
        try:
            return _read_bytes(url)
        except (OSError, HTTPException) as error:  # 断线、超时；图片不存在等 ValueError 不重试
            if tried == TRIES:
                raise
            print(f"取图断线，{2 ** tried} 秒后再试：{url}（{type(error).__name__}）", file=sys.stderr, flush=True)
            time.sleep(2 ** tried)


def _read_bytes(url):
    # 只向本站媒体库请求图片，不跟随重定向。
    path = quote(unquote(urlsplit(url).path), safe="/")
    connection = HTTPSConnection("media.gledos.science", timeout=20)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"媒体库图片 HTTP {response.status}：{url}")
        data = response.read(25 * 1024 * 1024 + 1)
    finally:
        connection.close()
    if len(data) > 25 * 1024 * 1024:
        raise ValueError(f"媒体库图片过大：{url}")
    return data
