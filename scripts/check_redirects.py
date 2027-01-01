"""向本机 Wrangler 逐条发送 GET，检查第一跳，不访问跳转目标。"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from urllib.parse import urljoin, urlsplit

RULES = Path(__file__).resolve().parents[1] / "site/_redirects"


def check(rule, port):
    source, target, status = rule
    origin = f"http://127.0.0.1:{port}"
    conn = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request("GET", source)
        response = conn.getresponse()
        location = response.getheader("Location")
        if response.status != int(status):
            return f"{source} 期待 {status}，收到 {response.status}"
        if status == "301":
            expected = urlsplit(urljoin(origin, target))
            if not location or urlsplit(urljoin(origin + source, location)) != expected:
                return f"{source} 期待 {target}，收到 {location}"
        elif location:
            return f"{source} 意外返回 Location"
    except (OSError, HTTPException) as error:
        return f"{source} 请求失败，{error}"
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    rules = [line.split() for line in RULES.read_text(encoding="utf-8").splitlines() if line.startswith("/")]
    if not any(status == "301" for _, _, status in rules):
        raise SystemExit("没有找到 301 规则，请先构建网站")
    rules.append(("/src/__missing_redirect_check__.png", "", "404"))
    with ThreadPoolExecutor(max_workers=5) as pool:
        errors = [message for message in pool.map(lambda rule: check(rule, args.port), rules) if message]
    if errors:
        raise SystemExit("\n".join(errors[:10] + [f"共 {len(errors)} 项不符"]))
    print(f"已验证 {len(rules) - 2} 条 301、首页和未知媒体地址")


if __name__ == "__main__":
    main()
