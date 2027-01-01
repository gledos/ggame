"""几个来源一起在后台存档，不挡住写稿。

用法：python3 scripts/archive/batch.py docs/路径/页面.md 结果文件夹 键=网址 '键=网址 --date 2026-12-27' …

同时处理三个来源，每个的输出写进 结果文件夹/键.log。已经存好的键跳过，没存成的可以原样重跑。
来源属于几个页面时，在后面再写一个 docs/….md，它后面的就归那一页。最前面加 --zotero-only 时，全部只存 Zotero，不碰网络存档。
暂时不引用的写成 '键=网址 --spare'，存进 Zotero 的「备用」。

有来源要 archive.today 的人机验证时，其它的照常存完，最后以退出码 3 结束。这时在对话里把网址告诉 Lia，同时在后台
把同一条命令加上 --wait 重跑（放在最前面）：Lia 一通过就自动接着存，不用再说一声。中途又要验证时接着等，只重跑停下的。

写稿时延后的存档记在「待存档.md」里，以后在有这些页面的工作树里一起补（格式见 deferred.py）：

    python3 scripts/archive/batch.py --list 待存档.md [更多清单…] [--dry-run]

先存标了「优先」的，存好一条就把存档链接补进页面里的脚注。日志在清单旁边的「待存档-结果」文件夹。--dry-run 只列出读到了什么。
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import box
import channel_queue
import deferred

SCRIPT = Path(__file__).resolve().with_name("archive.py")
MISSING = re.compile(r"^没有存成：.*$", re.M)
FOOTNOTE = re.compile(r"^(?:\[\^[^\]]+\]: |> \+   ).*$", re.M)  # 后一种是「相关链接」里的一行
SPARE = re.compile(r"^备用：.*$", re.M)  # archive.py --spare 存好了，没有脚注
UNSURE = re.compile(r"^.*(?:需要人工看一下|没有核对正文).*$", re.M)
PART = re.compile(r"'[^']*'|\"[^\"]*\"")
QUOTED = re.compile(rf"(?:{PART.pattern})+")
OPTION = re.compile(r"(--[\w-]+=)?(.*)", re.S)
WORD = re.compile(rf"(?:--[\w-]+=)?(?:{PART.pattern})+(?!\S)|\S+")
JOBS = 3
ROUNDS = 5  # --wait 最多等几次验证
CAPTCHA = "等人机验证，还没有存"


def split(rest: str) -> list[str]:
    """拆开「网址 --选项 值」。只有整个值用引号包住时才算引号，文件夹名里的撇号（Oyama's）和反斜杠、$ 等都按原样留着。"""
    words = []
    for word in WORD.findall(rest):
        option, value = OPTION.fullmatch(word).groups()
        if value[:1] in ("'", '"'):
            if not QUOTED.fullmatch(value):
                raise ValueError(value)
            value = "".join(part[1:-1] for part in PART.findall(value))
        words.append((option or "") + value)
    return words


def archive(page: str, folder: Path, key: str, rest: str) -> str:
    log = folder / f"{key}.log"
    if log.exists() and (FOOTNOTE.search(old := log.read_text(encoding="utf-8")) or SPARE.search(old)) and not MISSING.search(old):
        return f"{key} {'已有脚注' if FOOTNOTE.search(old) else '已存进备用'}，跳过"
    with log.open("w", encoding="utf-8") as out:
        code = subprocess.run(["uv", "run", "-q", str(SCRIPT), *split(rest), "--page", page],
                              stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT).returncode
    if code == 3:
        return f"{key} {CAPTCHA}"
    text = log.read_text(encoding="utf-8")
    footnote, missing = FOOTNOTE.search(text) or SPARE.search(text), MISSING.search(text)
    if not footnote or code:
        return f"{key} 需要看日志（退出 {code}）：{log}"
    unsure = UNSURE.search(text)
    return f"{key} {footnote[0]}" + "".join(f"\n  ⚠️ {key} {found[0].strip()}　日志：{log}" for found in (missing, unsure) if found)


def parse(page: str, items: list[str], extra: str = "") -> list[tuple[str, str, str]]:
    """每个来源的（页面，键，网址和选项）。"""
    jobs = []
    for item in items:
        if re.fullmatch(r"docs/.+\.md", item):
            page = item
            continue
        key, _, rest = item.partition("=")
        if not re.fullmatch(r"[\w-]+", key) or not rest.startswith("http"):
            sys.exit(f"batch.py: 写成 键=网址：{item}")
        try:
            split(rest)
        except ValueError as error:
            sys.exit(f"batch.py: 引号没有成对，读不懂（{error}）：{item}")
        jobs.append((page, key, rest + extra))
    if len({key for _, key, _ in jobs}) != len(jobs):
        sys.exit("batch.py: 有重复的键")
    return jobs


def rounds(jobs: list, save, wait: bool) -> bool:
    """save(jobs) 存一批，返回停在人机验证的。--wait 时等 Lia 点完，只重跑那些。最后返回还有没有停着的。"""
    for _ in range(ROUNDS if wait else 1):
        if wait:
            box.wait()
        if not (jobs := save(jobs)):
            return False
    return True


def run_lists(args: list[str], wait: bool) -> bool:
    """按待存档清单存，并把存档链接补进页面。返回有没有停在人机验证的。"""
    lists = [Path(arg) for arg in args if arg != "--dry-run"]
    jobs, problems = deferred.read(lists)
    if problems:
        sys.exit("batch.py: 清单里有读不懂的，一条都没有存：\n" + "\n".join(problems))
    print(f"共 {len(jobs)} 个网址，其中优先 {sum(job.urgent for job in jobs)} 个")
    if "--dry-run" in args:
        print("\n".join(f"{'优先 ' if job.urgent else ''}{job.page} {'、'.join(job.labels)} {job.rest}" for job in jobs))
        return False
    for job in jobs:
        job.folder.mkdir(parents=True, exist_ok=True)
    todo = []

    def save(jobs: list) -> list:
        blocked = []
        with ThreadPoolExecutor(JOBS) as pool:
            running = {pool.submit(archive, job.page, job.folder, job.key, job.rest): job for job in jobs}
            for done in as_completed(running):
                job, result = running[done], done.result()
                print(result, flush=True)
                if result.endswith(CAPTCHA):
                    blocked.append(job)
                    continue
                log = (job.folder / f"{job.key}.log").read_text(encoding="utf-8")
                footnote = FOOTNOTE.search(log)
                for label in job.labels:  # 都在主线程里改页面，不会互相盖掉
                    if job.dates.get(label, job.since) != job.since:
                        state = f"这条引的是 {job.dates[label]} 的内容，这次存的是 {job.since} 的，没有补，请手工挑快照"
                    else:
                        state = (deferred.fill(Path(job.page), label, footnote[0], deferred.saved(log, footnote[0], label))
                                 if footnote else "没有存成，看日志")
                    print(f"  {job.page} {label}：{state}", flush=True)
                    if state not in deferred.DONE:
                        todo.append(f"{job.page} {label}：{state}　{job.url}")
        return blocked

    blocked = rounds(jobs, save, wait)
    print(f"\n页面里还没有补上的 {len(todo)} 条" + "".join(f"\n{line}" for line in todo) if todo else "\n存好的都已补进页面")
    return blocked


def main() -> None:
    args = sys.argv[1:]
    wait = zotero = False
    while args[:1] in (["--wait"], ["--zotero-only"]):
        wait, zotero, args = wait or args[0] == "--wait", zotero or args[0] == "--zotero-only", args[1:]
    listed = args[:1] == ["--list"]
    if listed and zotero:
        sys.exit("batch.py: 待存档清单是用来补网络存档的，不能加 --zotero-only")
    if len(args) < (2 if listed else 3):
        sys.exit(__doc__)
    if listed:
        blocked = run_lists(args[1:], wait)
    else:
        folder, jobs = Path(args[1]), parse(args[0], args[2:], " --zotero-only" if zotero else "")
        folder.mkdir(parents=True, exist_ok=True)

        def save(jobs: list) -> list:
            stopped = []
            with ThreadPoolExecutor(JOBS) as pool:
                running = {pool.submit(archive, page, folder, key, rest): (page, key, rest) for page, key, rest in jobs}
                for done in as_completed(running):
                    print(done.result(), flush=True)
                    if done.result().endswith(CAPTCHA):
                        stopped.append(running[done])
            return stopped

        blocked = rounds(jobs, save, wait)
    if waiting := channel_queue.every():
        print(f"频道待发清单里有 {len(waiting)} 条：uv run scripts/archive/telegram.py --queue")
    if blocked:
        print(f"请在对话里告诉 Lia 打开 {box.SCREEN} 点一次验证，同时在后台加 --wait 重跑这条命令")
        sys.exit(3)


if __name__ == "__main__":
    main()
