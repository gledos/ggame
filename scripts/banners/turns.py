"""几个会话同时制图、找图时排队。锁在系统临时目录，进程退出后自动释放。"""
from contextlib import contextmanager
import fcntl
from pathlib import Path
import tempfile
import time


@contextmanager
def turn(name, slots, gap=0):
    """全机同时最多 slots 个进程用 name；用完再占 gap 秒，拉开两次请求的间隔。"""
    files = [open(Path(tempfile.gettempdir()) / f"ggame-banner-{name}-{n}.lock", "w") for n in range(slots)]
    try:
        while True:
            for file in files:
                try:
                    fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                yield
                time.sleep(gap)
                return
            time.sleep(.3)
    finally:
        for file in files:
            file.close()
