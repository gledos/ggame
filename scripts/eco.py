"""eco 开关：开着时用本机 Qwen 省额度，关着时不用它，改开子 agent。没设过时是关。

    python3 scripts/eco.py                     现在是开是关
    python3 scripts/eco.py on|off              切换，一直有效到下次改
    python3 scripts/eco.py ask 参数…           问本机 Qwen，参数和 qwen4-ask 相同；关着时不问，退出码 3
    python3 scripts/eco.py ask --private 参数…  带私人手机号、证件号、住址的材料，关着也只能用本机 Qwen

设置放在用户目录，各个工作树共用。脚本每次要用 Qwen 时现查，切换后不用通知正在工作的会话。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

STATE = Path.home() / ".local/share/ggame-archive/eco"
OFF = "eco 关着，不用本机 Qwen"


def enabled() -> bool:
    try:
        return STATE.read_text(encoding="utf-8").strip() == "on"
    except FileNotFoundError:
        return False


def ask(args: list[str]) -> None:
    private = args[:1] == ["--private"]
    if not private and not enabled():
        print(f"eco.py: {OFF}。请开只读子 agent 看；带私人手机号、证件号、住址的材料才加 --private。", file=sys.stderr)
        sys.exit(3)
    try:
        os.execvp("qwen4-ask", ["qwen4-ask", *args[private:]])
    except FileNotFoundError:
        sys.exit("eco.py: 找不到 qwen4-ask")


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["ask"] and len(args) > 1:
        ask(args[1:])
    if args in (["on"], ["off"]):
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(args[0] + "\n", encoding="utf-8")
    elif args:
        sys.exit(__doc__)
    print("eco 开着：先用本机 Qwen" if enabled() else f"{OFF}，改开子 agent")


if __name__ == "__main__":
    main()
