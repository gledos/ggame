"""在虚拟屏幕里管一个标签页：从标准输入一行读一条命令，一行答一条结果。`tab.py waiting` 看有没有停在验证页的标签页。"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request

from websocket import create_connection

HOME = "http://127.0.0.1:9222"
STATE = "[document.readyState !== 'complete', location.href, document.title]"


def ask(path, method="GET"):
    with urllib.request.urlopen(urllib.request.Request(HOME + path, method=method), timeout=10) as answer:
        return answer.read()


def waiting():
    """停在人机验证页的标签页，标题只有域名。"""
    return [t["id"] for t in json.loads(ask("/json/list")) if t["type"] == "page"
            and re.match(r"archive\.[a-z]+$", urllib.parse.urlsplit(t["url"]).hostname or "")
            and (t["title"] == urllib.parse.urlsplit(t["url"]).hostname or re.match("Just a moment|请稍候", t["title"]))]


def main():
    for _ in range(40):  # 刚启动时等浏览器就绪
        try:
            page = json.loads(ask("/json/new?about:blank", "PUT"))
            break
        except OSError:
            time.sleep(0.5)
    else:
        sys.exit("虚拟屏幕里的浏览器没有启动")
    socket, count, keep = create_connection(page["webSocketDebuggerUrl"], timeout=60, origin=HOME), 0, False

    def call(method, **params):
        nonlocal count
        count += 1
        socket.send(json.dumps({"id": count, "method": method, "params": params}))
        while (answer := json.loads(socket.recv())).get("id") != count:
            pass
        return answer.get("result", {})

    def value(expression):
        return call("Runtime.evaluate", expression=expression, returnByValue=True).get("result", {}).get("value")

    try:
        for line in sys.stdin:
            act, target = json.loads(line)
            if act == "open":
                call("Page.navigate", url=target)
                result = "ok"
            elif act == "state":  # 正在跳转时取不到值，当成还在加载
                result = value(STATE) or [True, "about:blank", ""]
            elif act == "html":
                result = value("document.documentElement.outerHTML") or ""
            elif act == "keep":  # 停在验证页：留一个标签页给 Lia，多的关掉
                keep = page["id"] in waiting() and len(waiting()) == 1
                result = "ok"
            elif act == "alone":  # 关掉别的停在验证页的标签页，Lia 只要看这一个
                for other in waiting():
                    if other != page["id"]:
                        ask(f"/json/close/{other}")
                call("Page.bringToFront")  # 只是虚拟屏幕里的前后，和 Mac 无关
                result = "ok"
            print(json.dumps(result), flush=True)
    finally:
        if not keep:
            ask(f"/json/close/{page['id']}")


if __name__ == "__main__":
    if sys.argv[1:] == ["waiting"]:
        sys.exit(0 if waiting() else 1)
    main()
