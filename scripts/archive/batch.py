"""几个来源一起在后台存档，不挡住写稿。

用法：python3 scripts/archive/batch.py docs/路径/页面.md 结果文件夹 键=网址 '键=网址 --date 2026-12-27' …

同时处理三个来源，每个的输出写进 结果文件夹/键.log。已经存好的键跳过，没存成的可以原样重跑。

有来源要 archive.today 的人机验证时，其它的照常存完，最后以退出码 3 结束。这时在对话里把网址告诉 Lia，同时在后台
把同一条命令加上 --wait 重跑（放在最前面）：Lia 一通过就自动接着存，不用再说一声。
"""
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import box
import channel_queue

SCRIPT = Path(__file__).resolve().with_name("archive.py")
MISSING = re.compile(r"^没有存成：.*$", re.M)
FOOTNOTE = re.compile(r"^\[\^[^\]]+\]: .*$", re.M)
JOBS = 3
CAPTCHA = "等人机验证，还没有存"


def split(rest: str) -> list[str]:
    """拆开「网址 --选项 值」。文件夹名里的单个撇号（Oyama's）不是引号，按原样留着。"""
    try:
        return shlex.split(rest)
    except ValueError:
        parts = shlex.shlex(rest, posix=True)
        parts.whitespace_split, parts.quotes, parts.escape, parts.commenters = True, '"', "", ""
        return list(parts)


def archive(page: str, folder: Path, key: str, rest: str) -> str:
    log = folder / f"{key}.log"
    if log.exists() and FOOTNOTE.search(old := log.read_text(encoding="utf-8")) and not MISSING.search(old):
        return f"{key} 已有脚注，跳过"
    with log.open("w", encoding="utf-8") as out:
        code = subprocess.run(["uv", "run", "-q", str(SCRIPT), *split(rest), "--page", page],
                              stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT).returncode
    if code == 3:
        return f"{key} {CAPTCHA}"
    text = log.read_text(encoding="utf-8")
    footnote, missing = FOOTNOTE.search(text), MISSING.search(text)
    if not footnote or code:
        return f"{key} 需要看日志（退出 {code}）：{log}"
    return f"{key} {footnote[0]}" + (f"\n  ⚠️ {key} {missing[0]}　日志：{log}" if missing else "")


def parse(items: list[str]) -> list[tuple[str, str]]:
    jobs = [tuple(item.split("=", 1)) for item in items]
    for job in jobs:
        if len(job) != 2 or not re.fullmatch(r"[\w-]+", job[0]) or not job[1].startswith("http"):
            sys.exit(f"batch.py: 写成 键=网址：{'='.join(job)}")
        try:
            split(job[1])
        except ValueError as error:
            sys.exit(f"batch.py: 引号没有成对，读不懂（{error}）：{'='.join(job)}")
    if len({key for key, _ in jobs}) != len(jobs):
        sys.exit("batch.py: 有重复的键")
    return jobs


def main() -> None:
    args = sys.argv[1:]
    if wait := args[:1] == ["--wait"]:
        args = args[1:]
    if len(args) < 3:
        sys.exit(__doc__)
    page, folder, jobs, blocked = args[0], Path(args[1]), parse(args[2:]), False
    if wait:
        box.wait()
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(JOBS) as pool:
        for done in as_completed([pool.submit(archive, page, folder, *job) for job in jobs]):
            print(done.result(), flush=True)
            blocked = blocked or done.result().endswith(CAPTCHA)
    if waiting := channel_queue.every():
        print(f"频道待发清单里有 {len(waiting)} 条：uv run scripts/archive/telegram.py --queue")
    if blocked:
        print(f"请在对话里告诉 Lia 打开 {box.SCREEN} 点一次验证，同时在后台加 --wait 重跑这条命令")
        sys.exit(3)


if __name__ == "__main__":
    main()
