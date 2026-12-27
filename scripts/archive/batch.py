"""几个来源一起在后台存档，不挡住写稿。

用法：python3 scripts/archive/batch.py docs/路径/页面.md 结果文件夹 键=网址 '键=网址 --date 2026-12-27' …

同时处理三个来源，每个的输出写进 结果文件夹/键.log。已经有脚注的键跳过，失败的可以原样重跑。
"""
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("archive.py")
FOOTNOTE = re.compile(r"^\[\^[^\]]+\]: .*$", re.M)
JOBS = 3


def archive(page: str, folder: Path, key: str, rest: str) -> str:
    log = folder / f"{key}.log"
    if log.exists() and FOOTNOTE.search(log.read_text(encoding="utf-8")):
        return f"{key} 已有脚注，跳过"
    with log.open("w", encoding="utf-8") as out:
        code = subprocess.run(["uv", "run", "-q", str(SCRIPT), *shlex.split(rest), "--page", page],
                              stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT).returncode
    footnote = FOOTNOTE.search(log.read_text(encoding="utf-8"))
    return f"{key} {footnote[0]}" if footnote and code == 0 else f"{key} 需要看日志（退出 {code}）：{log}"


def parse(items: list[str]) -> list[tuple[str, str]]:
    jobs = [tuple(item.split("=", 1)) for item in items]
    for job in jobs:
        if len(job) != 2 or not re.fullmatch(r"[\w-]+", job[0]) or not job[1].startswith("http"):
            sys.exit(f"batch.py: 写成 键=网址：{'='.join(job)}")
    if len({key for key, _ in jobs}) != len(jobs):
        sys.exit("batch.py: 有重复的键")
    return jobs


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    page, folder, jobs = sys.argv[1], Path(sys.argv[2]), parse(sys.argv[3:])
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(JOBS) as pool:
        for done in as_completed([pool.submit(archive, page, folder, *job) for job in jobs]):
            print(done.result(), flush=True)


if __name__ == "__main__":
    main()
