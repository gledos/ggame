"""超过 50 MB 的文件：Bot API 不收，用同一个机器人经 MTProto（Telethon）发，最大 2000 MB。

需要 my.telegram.org 申请的 api_id 和 api_hash。登录状态只留在内存里，不写文件。
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import mimetypes
import random
import subprocess
import tempfile
import time
from pathlib import Path

LIMIT = 2_000_000_000
CONNECTIONS, WINDOW = 4, 3  # 每条连接同时传几块，不等上一块的确认。比一条一块快近十倍（2027-01-01 经迷雾通测）
PARTS = 4000  # Telegram 最多收这么多块，每块最大 512 KB
STALL = 300  # 这么多秒没有一点进展就放弃。迷雾通慢的时候一块要传一分钟


def details(path: Path, folder: Path) -> tuple[list, Path | None]:
    """文件名，视频另加长宽、时长和封面；Telegram 不会替大文件补上。"""
    from telethon.tl.types import DocumentAttributeFilename, DocumentAttributeVideo

    attributes = [DocumentAttributeFilename(path.name)]
    if path.suffix.lower() not in (".mp4", ".mov"):
        return attributes, None
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                            "-of", "json", str(path)], capture_output=True, text=True, check=True)
    found = json.loads(probe.stdout)
    cover = folder / "cover.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(path), "-frames:v", "1",
                    "-vf", "scale=320:320:force_original_aspect_ratio=decrease", str(cover)], check=False)
    size = found["streams"][0]
    attributes.append(DocumentAttributeVideo(round(float(found["format"]["duration"])), size["width"], size["height"], supports_streaming=True))
    return attributes, cover if cover.exists() else None


async def until_stalled(work, moved: list[float]) -> None:
    """等 work 做完；moved[0] 是最近一次有进展的时间，太久没动就取消。"""
    task = asyncio.ensure_future(work)
    while not (await asyncio.wait({task}, timeout=min(5, STALL)))[0]:
        if time.monotonic() - moved[0] > STALL:
            task.cancel()
            await asyncio.wait({task})
            raise TimeoutError
    task.result()


def part_size(size: int) -> int:
    """能小就小：断线时正在传的几块要重来。"""
    return next(kb * 1024 for kb in (128, 256, 512) if size <= kb * 1024 * PARTS)


async def upload(clients: list, path: Path, progress) -> object:
    """把文件分块，由几条连接同时传。Telegram 按编号拼起来，先后不要紧。"""
    from telethon.tl.functions.upload import SaveBigFilePartRequest
    from telethon.tl.types import InputFileBig

    size, number = path.stat().st_size, random.getrandbits(63)
    step = part_size(size)
    count = -(-size // step)
    left, done = iter(range(count)), 0

    async def worker(client, file) -> None:
        nonlocal done
        for index in left:
            file.seek(index * step)
            part = file.read(step)
            if not await client(SaveBigFilePartRequest(number, index, count, part)):
                raise RuntimeError("有一块没有收下")
            done += len(part)
            progress(done, size)

    with path.open("rb") as file:
        async with asyncio.TaskGroup() as group:
            for client in clients * WINDOW:
                group.create_task(worker(client, file))
    return InputFileBig(number, count, path.name)


@contextlib.asynccontextmanager
async def connections(token: str, api: tuple[int, str], proxy: tuple[str, int]):
    """登录一次，其余连接共用这次登录。换节点、断线时一直重连，接着传；太久没有进展由 until_stalled 放弃。"""
    from telethon import TelegramClient
    from telethon.sessions import MemorySession

    def client(session):
        return TelegramClient(session, *api, proxy=("socks5", *proxy, True), connection_retries=None, retry_delay=3)

    clients = [client(MemorySession())]
    try:
        await clients[0].start(bot_token=token)
        login = clients[0].session
        for _ in range(CONNECTIONS - 1):
            session = MemorySession()
            session.set_dc(login.dc_id, login.server_address, login.port)
            session.auth_key = login.auth_key
            clients.append(client(session))
        await asyncio.gather(*(one.connect() for one in clients[1:]))
        yield clients
    finally:
        for one in clients:
            await one.disconnect()


def send(path: Path, channel: str, reply_to: int, token: str, api: tuple[int, str], proxy: tuple[str, int]) -> None:
    """发到频道，回复在 reply_to 那条后面。"""
    from telethon.tl.types import InputMediaUploadedDocument

    moved, shown = [time.monotonic()], [0]

    def progress(done: int, total: int) -> None:
        moved[0] = time.monotonic()
        if (tenth := done * 10 // total) > shown[0]:
            shown[0] = tenth
            print(f"大文件上传 {tenth * 10}%（{done // 1_000_000}／{total // 1_000_000} MB）")

    async def work() -> None:
        async with connections(token, api, proxy) as clients:
            with tempfile.TemporaryDirectory() as folder:
                attributes, cover = details(path, Path(folder))
                media = InputMediaUploadedDocument(
                    await upload(clients, path, progress), mimetypes.guess_type(path.name)[0] or "application/octet-stream", attributes,
                    thumb=await clients[0].upload_file(str(cover)) if cover else None)
                await clients[0].send_file(channel, media, reply_to=reply_to, silent=True)

    asyncio.run(until_stalled(work(), moved))
