"""记录正文里媒体图片的宽高、是否带透明部分，写进 media/image-sizes.csv，构建时由 scripts/sitebuild/image_attrs.py 补到 <img> 上。

图片补上宽高，浏览器在图片下载完之前就能按比例留出位置，配合延迟加载不会让页面跳动。
只处理放在 media.gledos.science 的图片：从 Lia 本机的媒体工作目录（和仓库同级的 ggame-media/files/）
读原件量尺寸，不联网。上传新图片后运行一次，把 CSV 的改动一起提交：

    uv run scripts/update_image_sizes.py

没有 ggame-media 目录的人不用运行：新图片暂时没有宽高，照样能显示，只是加载时页面会动一下。
alpha 一列：1 有透明部分（标志、图标，不切圆角），0 没有，空着是没查（SVG 不用查，或找不到原件）。
读原件要用 jxlinfo、djxl（JPEG XL）、ImageMagick 的 magick（其它格式）和 ffprobe、ffmpeg（AVIF），macOS 上用 Homebrew 安装。
"""

import csv
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "media" / "image-sizes.csv"
MEDIA = ROOT.parent / "ggame-media" / "files"
URL = re.compile(r"https://media\.gledos\.science/((?:[^\s\"'<>()]|(?<=\w)'(?=\w)|\([^\s\"'<>()]*\))+?\.(?:jxl|webp|avif|png|jpe?g|gif|svg))\b", re.I)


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


def alpha_of(file):
    """缩到 32×32 后有没有不够实的像素。低于 98% 才算：有的截图带透明通道，但只差一点点，看不出来。"""
    suffix = file.suffix.lower()
    if suffix == ".svg":
        return ""
    run = lambda *cmd, data=None: subprocess.run(cmd, input=data, capture_output=True).stdout
    shrink = ("-alpha", "extract", "-scale", "32x32!", "-depth", "8", "gray:-")
    if suffix == ".jxl":
        info = run("jxlinfo", str(file))
        if info and b"lpha" not in info:
            return "0"
        pixels = run("magick", "png:-", *shrink, data=run("djxl", str(file), "-", "--output_format", "png"))
    elif suffix == ".avif":
        # 透明通道是单独的一路灰度画面；没有第二路就是不透明
        streams = run("ffprobe", "-v", "error", "-show_entries", "stream=index", "-of", "csv=p=0", str(file)).split()
        if len(streams) == 1:
            return "0"
        pixels = run("ffmpeg", "-v", "error", "-i", str(file), "-map", "0:v:1", "-frames:v", "1",
                     "-vf", "scale=32:32:flags=area,format=gray", "-f", "rawvideo", "-")
    else:
        pixels = run("magick", f"{file}[0]", *shrink)
    return "" if not pixels else "1" if min(pixels) < 250 else "0"


def main() -> None:
    if not MEDIA.is_dir():
        raise SystemExit(f"找不到媒体工作目录 {MEDIA}：这个脚本只在 Lia 的电脑上运行。")
    known = {}
    if CSV.is_file():
        with CSV.open(encoding="utf-8", newline="") as f:
            known = {row["key"]: (int(row["width"]), int(row["height"]), row.get("alpha") or "") for row in csv.DictReader(f)}

    keys = set()
    for md in (ROOT / "docs").rglob("*.md"):
        keys.update(unquote(m.group(1)) for m in URL.finditer(md.read_text(encoding="utf-8")))

    added, missing = 0, []
    for key in sorted(keys - known.keys()):
        file = MEDIA / key
        size = size_of(file) if file.is_file() else None
        if size and size[0] > 0 and size[1] > 0:
            known[key] = (*size, "")
            added += 1
        else:
            missing.append(key)

    todo = [k for k, v in known.items() if not v[2] and not k.lower().endswith(".svg") and (MEDIA / k).is_file()]
    with ThreadPoolExecutor(4) as pool:
        for key, alpha in zip(todo, pool.map(lambda k: alpha_of(MEDIA / k), todo)):
            known[key] = (*known[key][:2], alpha)

    CSV.parent.mkdir(exist_ok=True)
    with CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["key", "width", "height", "alpha"])
        for key in sorted(known):
            writer.writerow([key, *known[key]])
    print(f"image-sizes：新记录 {added} 张，共 {len(known)} 张")
    if missing:
        print(f"有 {len(missing)} 张在 {MEDIA} 里找不到或读不出尺寸：", *missing[:20], sep="\n  ", file=sys.stderr)


if __name__ == "__main__":
    main()
