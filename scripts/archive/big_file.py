"""超过 50 MB 的文件：Bot API 不收，用同一个机器人经 MTProto（Telethon）发，最大 2000 MB。

需要 my.telegram.org 申请的 api_id 和 api_hash。登录状态只留在内存里，不写文件。
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
import time
from pathlib import Path

LIMIT = 2_000_000_000
STALL = 300  # 这么多秒没有一点进展就放弃。迷雾通慢的时候一块要传一分钟


def video_details(path: Path, folder: Path) -> dict:
    """视频的长宽、时长和封面；Telegram 不会替大文件补上。不是视频就返回空。"""
    if path.suffix.lower() not in (".mp4", ".mov"):
        return {}
    from telethon.tl.types import DocumentAttributeVideo

    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                            "-of", "json", str(path)], capture_output=True, text=True, check=True)
    found = json.loads(probe.stdout)
    cover = folder / "cover.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(path), "-frames:v", "1",
                    "-vf", "scale=320:320:force_original_aspect_ratio=decrease", str(cover)], check=False)
    size = found["streams"][0]
    return {"attributes": [DocumentAttributeVideo(round(float(found["format"]["duration"])), size["width"], size["height"], supports_streaming=True)],
            "thumb": str(cover) if cover.exists() else None}


async def until_stalled(work, moved: list[float]) -> None:
    """等 work 做完；moved[0] 是最近一次有进展的时间，太久没动就取消。"""
    task = asyncio.ensure_future(work)
    while not (await asyncio.wait({task}, timeout=min(5, STALL)))[0]:
        if time.monotonic() - moved[0] > STALL:
            task.cancel()
            await asyncio.wait({task})
            raise TimeoutError
    task.result()


def send(path: Path, channel: str, reply_to: int, token: str, api: tuple[int, str], proxy: tuple[str, int]) -> None:
    """发到频道，回复在 reply_to 那条后面。"""
    from telethon import TelegramClient
    from telethon.sessions import MemorySession

    moved, shown = [time.monotonic()], [0]

    def progress(done: int, total: int) -> None:
        moved[0] = time.monotonic()
        if (tenth := done * 10 // total) > shown[0]:
            shown[0] = tenth
            print(f"大文件上传 {tenth * 10}%（{done // 1_000_000}／{total // 1_000_000} MB）")

    async def run() -> None:
        # 换节点、断线时一直重连，接着传；太久没有进展由 until_stalled 放弃
        client = TelegramClient(MemorySession(), *api, proxy=("socks5", *proxy, True), connection_retries=None, retry_delay=3)

        async def work() -> None:
            await client.start(bot_token=token)
            with tempfile.TemporaryDirectory() as folder:
                await client.send_file(channel, str(path), reply_to=reply_to, silent=True, supports_streaming=True,
                                       progress_callback=progress, **video_details(path, Path(folder)))

        try:
            await until_stalled(work(), moved)
        finally:
            await client.disconnect()

    asyncio.run(run())
