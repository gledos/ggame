"""交稿检查：一次跑完写法、来源、引文、注释、限定词、旧说法，给了依据就再核对依据。在工作树根目录运行。

用法：
    python3 scripts/editorial/check.py 起点提交
    python3 scripts/editorial/check.py 起点提交 --evidence 依据.json 快照文本目录… [--qwen]
    python3 scripts/editorial/check.py 起点提交 --evidence 依据.json 快照文本目录… --brief [页名…]
    python3 scripts/editorial/check.py 起点提交 --old 页名…

起点是动笔前的提交，必须写明，免得把别的批次算进来。没提交的改动也会检查；
全新的页面要先 git add，才会参加来源和引文的比对。

「错」要改完（退出码 1）。「要看」的逐条判断，不算没通过。
--brief 不检查，只打印给核对子 agent 的任务书，一次写一两页。不写页名就是这批的全部页。
--old 也不检查，动笔前用：把旧稿逐句列出来，要改、要移的先写好去向，写完照着核对。
主签出的 .secrets/ 里有本机附加检查时一起运行，没有就跳过。
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
import brief  # noqa: E402
import eco  # noqa: E402


def git(*args: str, env: dict | None = None) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace", check=True, env=env).stdout.strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base")
    ap.add_argument("--evidence", nargs="+", metavar="路径", help="依据 JSON，后面接一个或几个快照文本目录")
    ap.add_argument("--brief", nargs="*", metavar="页名")
    ap.add_argument("--old", nargs="+", metavar="页名")
    ap.add_argument("--qwen", action="store_true", help="依据再让本机 Qwen 逐句判断；eco 关着时跳过")
    a = ap.parse_args()
    if a.evidence is None and a.brief is not None or a.evidence and len(a.evidence) < 2:
        ap.error("--evidence 要写依据 JSON 和快照文本目录")
    if lost := [p for i, p in enumerate(a.evidence or []) if not (Path(p).is_dir() if i else Path(p).is_file())]:
        ap.error("没有这个文件或目录：" + "、".join(lost))
    try:
        base = git("rev-parse", "--verify", "-q", a.base + "^{commit}")
    except subprocess.CalledProcessError:
        raise SystemExit(f"找不到起点提交 {a.base}")
    if a.old:
        print(brief.old_list(base, a.old))
        return

    # stash create 只生成一个临时提交，不动工作区，也不进 stash 列表
    # 用索引的副本，免得同时跑两个检查时抢索引锁
    with tempfile.TemporaryDirectory() as folder:
        index = shutil.copy(git("rev-parse", "--path-format=absolute", "--git-path", "index"), folder)
        env = {**os.environ, "GIT_INDEX_FILE": index}
        git("update-index", "-q", "--refresh", env=env)  # 只有修改时间变了时，不先刷新，stash create 会报错
        new = git("stash", "create", env=env) or git("rev-parse", "HEAD")
    if a.brief is not None:
        print(brief.text(base, new, a.evidence[0], a.evidence[1:], a.brief))
        return
    print(f"起点 {git('log', '-1', '--format=%h %s', base)}")
    print(git("diff", "--stat=160", base, "--", "docs") or "docs/ 没有改动")
    if fresh := git("ls-files", "-o", "--exclude-standard", "--", "docs"):
        print("还没有 git add，下面的比对不包括：\n" + fresh)

    jobs = [("空白", ["git", "diff", "--check", base, "--", "docs"]),
            ("写法", [sys.executable, HERE / "style.py", base]),
            *((n, [sys.executable, HERE / "compare.py", base, new, "--only", n]) for n in ("来源", "引文", "注释", "限定词")),
            ("旧说法", [sys.executable, HERE / "compare.py", base, new, "--only", "旧说法", *(["--evidence", a.evidence[0]] if a.evidence else [])])]
    if a.evidence:
        jobs.append(("依据", [sys.executable, HERE / "evidence.py", *a.evidence, "--base", base, *(["--qwen"] if a.qwen else [])]))
    main_tree = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")).parent
    local = main_tree / ".secrets/本机检查.py"
    if local.exists():
        jobs.append(("本机附加检查", [sys.executable, local, base]))

    failed = []
    run = lambda command: subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    with ThreadPoolExecutor(4) as pool:
        for (name, _), done in zip(jobs, pool.map(run, [command for _, command in jobs])):
            print(f"\n######## {name}\n{done.stdout.strip() or '没有问题'}", flush=True)
            if done.returncode:
                failed.append(name)
    skipped = [n for n, ran in (("依据", a.evidence), ("Qwen 逐句判断（eco 关着，改由子 agent 核对）", not a.qwen or eco.enabled()), ("本机附加检查", local.exists())) if not ran]
    print("\n没有跑：" + "、".join(skipped) if skipped else "\n全部项目都跑了。")
    if a.evidence and not eco.enabled():
        print("逐句核对交给子 agent：同一条命令加 --brief 页名，打印任务书。")
    print("要改：" + "、".join(failed) if failed else "没有「错」。「要看」的还需逐条判断。")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
