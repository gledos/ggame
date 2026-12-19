"""记录正文里媒体图片的宽高，写进 media/image-sizes.csv，构建时由 scripts/image_attrs.py 补到 <img> 上。

图片补上宽高，浏览器在图片下载完之前就能按比例留出位置，配合延迟加载不会让页面跳动。
只处理放在 media.gledos.science 的图片：从 Lia 本机的媒体工作目录（和仓库同级的 ggame-media/files/）
读原件量尺寸，不联网。上传新图片后运行一次，把 CSV 的改动一起提交：

    uv run scripts/update_image_sizes.py

没有 ggame-media 目录的人不用运行：新图片暂时没有宽高，照样能显示，只是加载时页面会动一下。
读尺寸要用 jxlinfo（JPEG XL）、ImageMagick 的 magick（其它格式）和 ffprobe（AVIF），macOS 上用 Homebrew 安装。
"""

import csv
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "media" / "image-sizes.csv"
MEDIA = ROOT.parent / "ggame-media" / "files"
URL = re.compile(r"https://media\.gledos\.science/([^\s\"'<>()]+?\.(?:jxl|webp|avif|png|jpe?g|gif|svg))\b", re.I)


def svg_size(text):
    head = re.search(r"<svg\b[^>]*>", text, re.S)
    if not head:
        return None
    tag = head.group(0)
    w = re.search(r'\bwidth="([\d.]+(?:e[+-]?\d+)?)(?:px)?"', tag, re.I)  # 也有写成 1e3 的
    h = re.search(r'\bheight="([\d.]+(?:e[+-]?\d+)?)(?:px)?"', tag, re.I)
    if w and h:
        return round(float(w.group(1))), round(float(h.group(1)))
    box = re.search(r'\bviewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', tag)
    if box:
        return round(float(box.group(1))), round(float(box.group(2)))
    return None


def size_of(file):
    suffix = file.suffix.lower()
    if suffix == ".svg":
        return svg_size(file.read_text(encoding="utf-8", errors="replace"))
    if suffix == ".jxl":
        out = subprocess.run(["jxlinfo", str(file)], capture_output=True, text=True).stdout
        m = re.search(r"(\d+)x(\d+)", out)
        return (int(m.group(1)), int(m.group(2))) if m else None
    out = subprocess.run(["magick", "identify", "-format", "%w %h\n", f"{file}[0]"], capture_output=True, text=True).stdout
    m = re.match(r"(\d+) (\d+)", out)
    if m:
        return int(m.group(1)), int(m.group(2))
    # Homebrew 的 ImageMagick 常常没装 AVIF 解码模块，改用 ffprobe
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(file)], capture_output=True, text=True).stdout
    m = re.match(r"(\d+),(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else None


def main() -> None:
    if not MEDIA.is_dir():
        raise SystemExit(f"找不到媒体工作目录 {MEDIA}：这个脚本只在 Lia 的电脑上运行。")
    known = {}
    if CSV.is_file():
        with CSV.open(encoding="utf-8", newline="") as f:
            known = {row["key"]: (int(row["width"]), int(row["height"])) for row in csv.DictReader(f)}

    keys = set()
    for md in (ROOT / "docs").rglob("*.md"):
        keys.update(unquote(m.group(1)) for m in URL.finditer(md.read_text(encoding="utf-8")))

    added, missing = 0, []
    for key in sorted(keys - known.keys()):
        file = MEDIA / key
        size = size_of(file) if file.is_file() else None
        if size and size[0] > 0 and size[1] > 0:
            known[key] = size
            added += 1
        else:
            missing.append(key)

    CSV.parent.mkdir(exist_ok=True)
    with CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["key", "width", "height"])
        for key in sorted(known):
            writer.writerow([key, *known[key]])
    print(f"image-sizes：新记录 {added} 张，共 {len(known)} 张")
    if missing:
        print(f"有 {len(missing)} 张在 {MEDIA} 里找不到或读不出尺寸：", *missing[:20], sep="\n  ", file=sys.stderr)


if __name__ == "__main__":
    main()
