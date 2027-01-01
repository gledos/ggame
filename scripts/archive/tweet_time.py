#!/usr/bin/env python3
"""从 X（Twitter）链接里的编号算出发布时间，不用联网。

用法：
    python3 scripts/archive/tweet_time.py 推文网址或编号 …

编号（Snowflake）的高位就是发布时间，精确到毫秒。转发有自己的编号，要用转发者名下的链接；
只有原帖链接时，算出来的是原帖时间，只能说明转发不早于它。2010年11月4日 以前的编号不含时间。
"""

from __future__ import annotations

import datetime as dt
import re
import sys

EPOCH_MS = 1288834974657
FIRST_SNOWFLAKE = 29700859247  # 2010年11月4日 起改用 Snowflake，更早的编号是顺序编的
BEIJING = dt.timezone(dt.timedelta(hours=8))


def tweet_time(tweet_id: int) -> int:
    """推文 ID（Snowflake）里的发布时间，Unix 秒。"""
    return ((tweet_id >> 22) + EPOCH_MS) // 1000


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    failed = False
    for arg in sys.argv[1:]:
        match = re.search(r"/status(?:es)?/(\d+)", arg) or re.fullmatch(r"(\d+)", arg)
        if not match or int(match[1]) < FIRST_SNOWFLAKE:
            print(f"{arg}\n  {'编号太早，不含时间' if match else '没有找到推文编号'}")
            failed = True
            continue
        sent = dt.datetime.fromtimestamp(tweet_time(int(match[1])), dt.timezone.utc)
        print(f"{arg}\n  北京时间 {sent.astimezone(BEIJING):%Y-%m-%d %H:%M:%S}\n  UTC      {sent:%Y-%m-%d %H:%M:%S}")
    sys.exit(failed)


if __name__ == "__main__":
    main()
