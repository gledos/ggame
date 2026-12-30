"""核对快照和原文是否一致，拿不准时问本机的 Qwen。"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from download import log
from machine_lock import machine_lock
from judge import BLOCK_MARKERS, bilibili_video, coverage, is_pdf, looks_gone, normalize, page_text, youtube_video
from metadata import decode_html

sys.path.append(str(Path(__file__).resolve().parents[1]))
import eco  # noqa: E402

LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))


@dataclass
class Verdict:
    status: str  # ok / incomplete / uncertain / unchecked（存上了，暂时打不开）
    reason: str


class Qwen:
    """本机常驻的 Qwen 4 服务（OpenAI 兼容接口），只用来判断存档是否完整、补元数据。

    服务由维护者另外运行，这里绝不自己加载模型：再加载一份会挤爆内存。
    eco 关着时不用（见 scripts/eco.py）。设置见 .secrets/archive.env：QWEN_BASE、QWEN_MODEL、QWEN_KEY_FILE（密钥文件路径，运行时读取，不打印）。
    """

    def __init__(self, settings: dict):
        self.base = settings.get("QWEN_BASE", "").rstrip("/")
        self.model = settings.get("QWEN_MODEL", "")
        self.key_file = Path(os.path.expanduser(settings.get("QWEN_KEY_FILE", ""))) if settings.get("QWEN_KEY_FILE") else None
        self._ready: bool | None = None

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.key_file and self.key_file.exists():
            headers["Authorization"] = "Bearer " + self.key_file.read_text(encoding="utf-8").strip()
        return headers

    def available(self) -> bool:
        if self._ready is None:
            self._ready = False
            if self.base and self.model and not eco.enabled():
                log(f"{eco.OFF}，拿不准的留给人看。")
            elif self.base and self.model:
                try:
                    request = urllib.request.Request(self.base + "/models", headers=self._headers())
                    with LOCAL.open(request, timeout=10) as response:
                        self._ready = response.status == 200
                except OSError as error:
                    log(f"本地 Qwen 服务没有响应（{error}），这次不用 Qwen。")
        return self._ready

    def ask(self, system: str, user: str) -> dict:
        # system 固定放最前面、每次不变，让服务复用前缀缓存。
        # 服务一次只处理一条，几个来源一起问时后面的会等到超时，所以在这边排队。
        # 单独问最慢约 8 秒（正文 1.2 万字，2026-12-29 实测），15 秒没有回答就是卡住了，再问一次。
        body = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
            "reasoning_effort": "none",
            "max_tokens": 500,  # 只要一句话；不限的话偶尔会输出个没完
        }
        # 普通模式在标题里有引号时会写坏 JSON，偶尔也会空着，第二次换成 JSON 模式
        with machine_lock("qwen", wait=120):
            for extra, seconds in (({}, 15), ({"response_format": {"type": "json_object"}}, 30)):
                request = urllib.request.Request(self.base + "/chat/completions", data=json.dumps(body | extra).encode(), headers=self._headers())
                try:
                    with LOCAL.open(request, timeout=seconds) as response:
                        content = json.load(response)["choices"][0]["message"]["content"] or ""
                    content = re.sub(r"<think>.*?</think>", "", content, flags=re.S).strip()
                    return json.loads(content[content.find("{"): content.rfind("}") + 1])
                except (TimeoutError, ValueError) as error:
                    failed = error
                    log(f"  Qwen {'没有回答' if isinstance(error, TimeoutError) else '的回答读不懂'}{'' if extra else '，再问一次'}")
            raise failed

    def close(self) -> None:
        """服务常驻，不需要关闭。"""


def verify(original: bytes | None, snapshot: bytes, content_type: str, qwen: Qwen) -> Verdict:
    if is_pdf(snapshot, content_type) or (original and is_pdf(original, "")):
        if original is None:
            return Verdict("ok" if snapshot[:5] == b"%PDF-" else "incomplete", "PDF（原文件下载失败，只检查了存档是 PDF）")
        same = hashlib.sha256(original).digest() == hashlib.sha256(snapshot).digest()
        return Verdict("ok" if same else "incomplete", "PDF 与原文件" + ("完全一致" if same else "不一致"))

    video = bilibili_video(decode_html(original)) if original else {}
    if video and (saved := bilibili_video(decode_html(snapshot))):
        same = all(normalize(video[key]) == normalize(saved[key]) for key in ("title", "author"))
        return Verdict("ok" if same else "incomplete",
                       "视频页的标题和作者" + ("一致，简介也在；视频本身存不到" if same else "与现在的不一致"))

    if content_type.startswith(("image/", "video/", "audio/")):
        return Verdict("ok", "图片或影音文件，没有正文可以核对")
    if saved := youtube_video(decode_html(snapshot)):  # 页面文字很少，视频文件由 Internet Archive 在后台慢慢存
        now = youtube_video(decode_html(original)) if original else {}
        same = not now or now["id"] == saved["id"]
        return Verdict("ok" if same else "incomplete", f"YouTube 视频页，标题「{saved['title']}」、频道「{saved['author']}」都在；视频可能过几周才存好，"
                       f"查看：https://web.archive.org/web/2oe_/http://wayback-fakeurl.archive.org/yt/{saved['id']}" if same else "存成了别的 YouTube 视频")

    if looks_gone(snapshot) and not looks_gone(original):
        return Verdict("incomplete", "存档是「页面不存在」之类的提示页")
    snap_text = page_text(snapshot)
    orig_text = page_text(original) if original else ""
    lowered_snap, lowered_orig = snap_text.lower(), orig_text.lower()
    hits = [m for m in BLOCK_MARKERS if m in lowered_snap and m not in lowered_orig]
    if hits and len(normalize(snap_text)) < 2000:
        return Verdict("incomplete", f"存档像是验证页或错误页（出现「{hits[0]}」）")
    if len(normalize(snap_text)) < 50:
        return Verdict("incomplete", "存档几乎没有正文")
    if len(normalize(orig_text)) >= 50:  # 现在的网页只剩空壳时没法对照，不能拿它否定旧快照
        ratio = coverage(orig_text, snap_text)
        if ratio >= 0.85 and len(normalize(snap_text)) >= 150:  # 很短又一样的，可能两边都是验证页，交给 Qwen 看
            return Verdict("ok", f"正文覆盖 {ratio:.0%}")
        # 快照里的话原文都有、只是短一截的，常是少了每次都不同的推荐内容（TapTap），交给 Qwen 看正文在不在
        part = len(normalize(snap_text)) >= 150 and coverage(snap_text, orig_text) >= 0.9
        if ratio < 0.4 and len(normalize(orig_text)) >= 200 and not part:
            return Verdict("incomplete", f"正文覆盖只有 {ratio:.0%}")
        # 只读到一两行的，常是没认出正文、读成了导航和推荐，不能单凭它否定快照
        reason = f"正文覆盖 {ratio:.0%}" + ("" if ratio >= 0.4 else "，缺的可能是推荐内容" if part else "，但现在的网页只读到很少的文字")
    else:
        reason = "现在的网页读不到正文，无法对照"

    if qwen.available():
        try:
            answer = qwen.ask(
                "你负责检查网页存档是否完整。只回答 JSON：{\"complete\": true 或 false, \"reason\": \"一句中文理由\"}。"
                "存档是验证页、登录页、错误页，或缺少正文主体时，complete 为 false。导航、广告、评论，以及网页下方推荐的其它帖子或文章缺失，都不算不完整。",
                f"【原网页正文】\n{orig_text[:6000] or '（下载失败）'}\n\n【存档正文】\n{snap_text[:6000]}",
            )
            return Verdict("ok" if answer.get("complete") else "incomplete", f"{reason}；Qwen：{answer.get('reason', '')}")
        except (OSError, ValueError, KeyError) as error:
            reason += f"；Qwen 判断失败（{error}）"
    return Verdict("uncertain", reason + "，需要人工看一下")
