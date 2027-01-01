# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers>=5", "torch>=2.6", "numpy", "trafilatura>=2.0", "pypdfium2>=4.30", "opencc>=1.1", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""按意思找来源：search.py --similar 用的索引。平时不用直接运行，第一次建索引、一次存了很多新资料时才用：

    uv run scripts/archive/similar.py --update      补上没进索引的，可以随时中断，重跑接着做，放到后台
    uv run scripts/archive/similar.py --status      还差多少

模型是 Harrier-OSS-v1-0.6B，放在 ~/AI/Models/harrier-oss-v1-0.6b，在本机显卡上算，不联网。没有时从魔搭下载 microsoft/harrier-oss-v1-0.6b。
索引是 ~/.local/share/ggame-archive/similar.sqlite，删掉会重建。同样的文字只算一次。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import library  # noqa: E402
from machine_lock import machine_lock  # noqa: E402

MODEL = Path.home() / "AI" / "Models" / "harrier-oss-v1-0.6b"
INDEX = Path.home() / ".local" / "share" / "ggame-archive" / "similar.sqlite"
SIZE, STEP, LONGEST = 800, 750, 20000  # 每段字数、每隔多少字取一段、一份最多取多少字
SOON = 40  # 搜索时顺手补进索引的份数，再多就要先运行 --update


def passages(text: str) -> list[str]:
    """切成有重叠的段，去掉样式表和脚本。"""
    text = " ".join(library.HEAD.sub("", text).split())[:LONGEST]
    parts = [text[start:start + SIZE] for start in range(0, max(1, len(text) - (SIZE - STEP)), STEP)]
    return [part for part in parts if len(part) > 20 and len(re.findall(r"[{};=<>\\]", part)) <= len(part) * 0.04]


def open_index() -> sqlite3.Connection:
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    index = sqlite3.connect(INDEX, timeout=60)
    index.execute("CREATE TABLE IF NOT EXISTS passages (doc TEXT, part INTEGER, text TEXT, vector BLOB, PRIMARY KEY (doc, part)) WITHOUT ROWID")
    index.execute("CREATE TABLE IF NOT EXISTS docs (doc TEXT PRIMARY KEY)")
    return index


def documents() -> dict[str, tuple[library.Hit, list[str]]]:
    """文字的哈希: (在哪个文件, 各段)。"""
    found = {}
    for hit in library.readable():
        if parts := passages(hit.text):
            found.setdefault(hashlib.sha256("\n".join(parts).encode()).hexdigest()[:32], (hit, parts))
    return found


def missing_from(index: sqlite3.Connection, docs: dict) -> dict:
    have = {doc for doc, in index.execute("SELECT doc FROM docs")}
    return {doc: value for doc, value in docs.items() if doc not in have}


def load_model():
    if not MODEL.exists():
        sys.exit(f"没有模型：从魔搭下载 microsoft/harrier-oss-v1-0.6b，放到 {MODEL}")
    import torch
    from sentence_transformers import SentenceTransformer

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = SentenceTransformer(str(MODEL), device=device, local_files_only=True, model_kwargs={"dtype": torch.float16 if device == "mps" else torch.float32})
    model.max_seq_length = 1024
    return model


def add(index: sqlite3.Connection, model, new: dict[str, tuple[library.Hit, list[str]]], tell: bool) -> None:
    import numpy as np

    left, total, began = list(new.items())[::-1], sum(len(parts) for _, parts in new.values()), time.monotonic()
    done = 0
    while left:
        batch = []
        while left and sum(len(parts) for _, (_, parts) in batch) < 200:
            batch.append(left.pop())
        texts = [f"{hit.title[:60]}\n{part}" for _, (hit, parts) in batch for part in parts]
        vectors = iter(model.encode(texts, batch_size=2, normalize_embeddings=True, show_progress_bar=False).astype(np.float16))
        with index:  # 一份的各段一起写进去，中断了不会留下半份
            for doc, (_, parts) in batch:
                index.executemany("INSERT OR REPLACE INTO passages VALUES (?, ?, ?, ?)", [(doc, n, part, next(vectors).tobytes()) for n, part in enumerate(parts)])
                index.execute("INSERT OR IGNORE INTO docs VALUES (?)", (doc,))
        done += len(texts)
        if tell:
            pace = done / (time.monotonic() - began)
            print(f"{done}／{total} 段，每秒 {pace:.1f} 段，还要约 {(total - done) / pace / 60:.0f} 分钟", flush=True)


def ask(question: str, limit: int) -> list[dict]:
    import numpy as np

    docs, index = documents(), open_index()
    missing = missing_from(index, docs)
    model = load_model()
    if missing and len(missing) <= SOON:
        with machine_lock("similar"):
            add(index, model, missing, False)
    elif missing:
        print(f"有 {len(missing)} 份资料还没进索引，这次搜不到。在后台运行 uv run scripts/archive/similar.py --update", file=sys.stderr)
    rows = [row for row in index.execute("SELECT doc, text, vector FROM passages") if row[0] in docs]
    if not rows:
        return []
    vectors = np.frombuffer(b"".join(row[2] for row in rows), dtype=np.float16).reshape(len(rows), -1).astype(np.float32)
    scores = vectors @ model.encode([question], prompt_name="web_search_query", normalize_embeddings=True)[0].astype(np.float32)
    best: dict[str, dict] = {}
    for n in np.argsort(-scores):
        doc, text, _ = rows[n]
        hit = docs[doc][0]
        best.setdefault(doc, {"path": str(hit.path), "where": hit.where, "key": hit.key, "url": hit.url, "title": hit.title, "date": hit.date,
                              "text": text, "score": round(float(scores[n]), 3)})
        if len(best) >= limit:
            break
    return list(best.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--ask", help="search.py 用：打印 JSON")
    parser.add_argument("--limit", type=int, default=40)
    args = parser.parse_args()
    if args.ask:
        print(json.dumps(ask(args.ask, args.limit), ensure_ascii=False))
        return 0
    if not args.update and not args.status:
        parser.error("写上 --update 或 --status")
    docs, index = documents(), open_index()
    missing = missing_from(index, docs)
    print(f"共 {len(docs)} 份、{sum(len(parts) for _, parts in docs.values())} 段，还没进索引的 {len(missing)} 份、{sum(len(parts) for _, parts in missing.values())} 段", flush=True)
    if args.update:
        with machine_lock("similar"):
            if missing := missing_from(index, docs):  # 重新查一遍，排队时别的会话可能已经补了
                add(index, load_model(), missing, True)
            if (gone := {doc for doc, in index.execute("SELECT doc FROM docs")} - docs.keys()) and len(gone) < len(docs) / 2:  # 资料删了、提取办法改了；一下少了大半多半是没读到，不清
                with index:
                    for table in ("docs", "passages"):
                        index.executemany(f"DELETE FROM {table} WHERE doc = ?", [(doc,) for doc in gone])
    return 0


if __name__ == "__main__":
    sys.exit(main())
