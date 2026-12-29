"""为有横幅的条目生成静态分享图，更新 HTML 里的图片地址。"""
from functools import lru_cache
import hashlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from tempfile import NamedTemporaryFile

import yaml
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from uniseg.graphemecluster import grapheme_clusters
from uniseg.linebreak import line_break_units

from banner_assets import banner_assets, resolve_banner
import infobox_banner

SITE = Path(__file__).resolve().parents[1] / "site"
SOURCE = SITE.parent / "docs"
CACHE = SITE.parent / ".social-cache"
CONFIG = re.compile(r'<script type="application/json" id="gg-social-card">(.*?)</script>', re.S)
INK = "#102948"
TITLE_WIDTH = 1092


@lru_cache
def title_face():
    # Noto Sans CJK Bold 的简中字体在集合中排第三。
    noto = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
    if noto.exists():
        return noto, 2
    for path in Path("/System/Library/AssetsV2").glob("com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc"):
        for index in range(32):
            try:
                if ImageFont.truetype(path, 16, index).getname() == ("PingFang SC", "Semibold"):
                    return path, index
            except OSError:
                break
    for name, index in [("/System/Library/Fonts/STHeiti Medium.ttc", 1), ("C:/Windows/Fonts/msyhbd.ttc", 0)]:
        if Path(name).exists():
            return Path(name), index
    raise RuntimeError("分享图需要中文字体，Ubuntu 请安装 fonts-noto-cjk")


@lru_cache(maxsize=16)
def font(size):
    path, index = title_face()
    return ImageFont.truetype(path, size, index)


@lru_cache
def domain_font():
    # 各平台 FreeType 对 WOFF2 的支持不同，先在内存里解压。
    from fontTools.ttLib.woff2 import decompress
    buf = BytesIO()
    decompress(SOURCE / "fonts/kosugi-maru-latin-400-normal.woff2", buf)
    buf.seek(0)
    return ImageFont.truetype(buf, 36)


def fit_title(title):
    """按实际宽度优先排成一行。两行优先在标点、单词允许的位置平衡断行。"""
    title = " ".join(title.split())
    for size in range(77, 55, -1):
        if font(size).getlength(title) <= TITLE_WIDTH:
            return font(size), [title]
    units = list(line_break_units(title))
    for size in range(55, 39, -1):
        face = font(size)
        if face.getlength(title) > TITLE_WIDTH * 2:
            continue
        best = None
        for i in range(1, len(units)):
            left, right = "".join(units[:i]).rstrip(), "".join(units[i:]).lstrip()
            width = max(face.getlength(left), face.getlength(right))
            if width <= TITLE_WIDTH and (best is None or width < best[0]):
                best = width, [left, right]
        if best:
            return face, best[1]

    # 超长单词按字素拆分，保留组合字符。只有第三行确实放不下时才省略。
    lines = [""]
    for unit in units:
        for part in grapheme_clusters(unit) if face.getlength(unit) > TITLE_WIDTH else [unit]:
            if face.getlength((lines[-1] + part).rstrip()) > TITLE_WIDTH:
                if len(lines) == 2:
                    last = list(grapheme_clusters(lines[-1].rstrip()))
                    while face.getlength("".join(last) + "…") > TITLE_WIDTH:
                        last.pop()
                    return face, [lines[0].rstrip(), "".join(last) + "…"]
                lines.append("")
            lines[-1] += part
    return face, lines


@lru_cache
def gradient():
    # 与搜索横幅相同的 28° 渐变，左下角最深。
    ramp = Image.linear_gradient("L").resize((256, 256))
    mask = ramp.transform((1200, 387), Image.Transform.AFFINE,
                          (0, 0, 0, .132, -.248, 96))
    return mask.point(lambda x: max(0, 238 - x * 1.91))


def asset_folder(banner):
    if banner.get("infobox"):
        return CACHE / "infobox" / common_key().hexdigest()
    return SOURCE / "assets/search"


def render(config):
    banner = config["banner"]
    art, *logos = banner_assets(banner["scene"])
    width = banner.get("width", 45)
    if type(width) not in (int, float) or not 0 < width <= 100:
        raise ValueError(f"{art} 的标志宽度无效：{width}")
    right = banner.get("position") == "right"
    assets = asset_folder(banner)
    image = Image.new("RGB", (1200, 630), "#e6efff")
    header = ImageOps.fit(Image.open(assets / art).convert("RGB"), (1200, 387))
    if logos:
        header.paste("#081817", (0, 0, 1200, 387), ImageOps.mirror(gradient()) if right else gradient())
        mark = Image.open(assets / logos[0]).convert("RGBA")
        scale = min(width * 11.16 / mark.width, 311 / mark.height)
        mark = mark.resize(tuple(max(1, round(n * scale)) for n in mark.size), Image.Resampling.LANCZOS)
        x, y = 1158 - mark.width if right else 42, 349 - mark.height
        if banner.get("shadow", True):
            mask = Image.new("L", header.size)
            mask.paste(mark.getchannel("A").point(lambda a: a * .6), (x, y + 4))
            header.paste("black", (0, 0, *header.size), mask.filter(ImageFilter.GaussianBlur(6)))
        header.paste(mark, (x, y), mark)
    image.paste(header)
    draw = ImageDraw.Draw(image)
    face, lines = fit_title(config["title"])
    for i, line in enumerate(lines):
        center = 470 + (i - (len(lines) - 1) / 2) * face.size * 1.15
        _, top, _, bottom = face.getbbox(line)
        draw.text((54, round(center - (top + bottom) / 2)), line, INK, font=face)
    icon = Image.open(SOURCE / "favicon.png").convert("RGBA").resize((51, 51), Image.Resampling.LANCZOS)
    image.paste(icon, (54, 545), icon)
    draw.text((122, 570), config["site"], INK, font=font(37), anchor="lm")
    draw.text((1146, 570), urlsplit(config["url"]).hostname, "#466180", font=domain_font(), anchor="rm")
    buf = BytesIO()
    image.save(buf, "JPEG", quality=91)
    return buf.getvalue()


@lru_cache
def common_key():
    face, index = title_face()
    key = hashlib.sha256(str(index).encode())
    for file in (Path(__file__), Path(infobox_banner.__file__), SITE.parent / "requirements.txt", face,
                 SOURCE / "favicon.png", SOURCE / "fonts/kosugi-maru-latin-400-normal.woff2"):
        with file.open("rb") as stream:
            key.update(hashlib.file_digest(stream, "sha256").digest())
    return key


def card(config):
    # 搜索别名不参与图片排版。
    banner = config["banner"]
    key = common_key().copy()
    layout = {k: banner[k] for k in ("scene", "position", "width", "shadow") if k in banner}
    key.update(json.dumps(dict(config, banner=layout), sort_keys=True).encode())
    paths = [asset_folder(banner) / name for name in banner_assets(banner["scene"])]
    if banner.get("infobox"):
        infobox_banner.generate(config, paths, font)
    for path in paths:
        key.update(hashlib.sha256(path.read_bytes()).digest())
    folder = CACHE / key.hexdigest()
    folder.mkdir(parents=True, exist_ok=True)
    for cached in folder.glob("*.jpg"):
        if re.fullmatch(r"[0-9a-f]{16}", cached.stem) and cached.stat().st_size:
            return cached, False
    image = render(config)
    dest = folder / (hashlib.sha256(image).hexdigest()[:16] + ".jpg")
    with NamedTemporaryFile(dir=folder, delete=False) as temp:
        temp.write(image)
    Path(temp.name).replace(dest)
    return dest, True


def prepare(config_path):
    """与 Zensical 并行，只读源文件。草稿及特殊页面留给最终 HTML 核对。"""
    settings = yaml.load(config_path.read_text(), Loader=yaml.BaseLoader)
    cards = {}
    for path in SOURCE.rglob("*.md"):
        if path.name.startswith("_") or path.is_relative_to(SOURCE / "mkdocs/测试"):
            continue
        with path.open(encoding="utf-8") as stream:
            header = stream.read(8192).split("\n---\n", 1)
        if len(header) != 2 or "\nbanner:" not in header[0] or not header[0].startswith("---\n"):
            continue
        meta = yaml.safe_load(header[0])
        if meta.get("title") and meta.get("banner"):
            config = dict(title=meta["title"], banner=resolve_banner(path, meta["title"], meta["banner"]),
                          site=settings["site_name"], url=settings["site_url"])
            cards[json.dumps(config, sort_keys=True)] = card(config)
    return cards


def publish(cards):
    output = SITE / "assets/social"
    output.mkdir(exist_ok=True)
    count = created = 0
    for path in SITE.rglob("*.html"):
        html = path.read_text(encoding="utf-8")
        match = CONFIG.search(html)
        if not match:
            continue
        config = json.loads(match[1])
        source = SOURCE / path.relative_to(SITE).with_suffix(".md")
        banner = config["banner"] = resolve_banner(source, config["title"], config["banner"])
        pair = cards.get(json.dumps(config, sort_keys=True))
        cached, fresh = pair if pair else card(config)
        shutil.copyfile(cached, output / cached.name)
        html = html[:match.start()] + html[match.end():]
        if banner.get("infobox"):
            for name in banner_assets(banner["scene"]):
                shutil.copyfile(asset_folder(banner) / name, SITE / "assets/search" / name)
            html = html.replace('data-pagefind-meta="banner">__infobox__<',
                                f'data-pagefind-meta="banner">{banner["scene"]}<')
        path.write_text(html.replace("assets/social/__card__.jpg", "assets/social/" + cached.name), encoding="utf-8")
        count += 1
        created += fresh
    print(f"分享卡片：共 {count} 张，新绘 {created} 张，复用 {count-created} 张")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        publish({})
    else:
        with ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(prepare, Path(sys.argv[1]))
            subprocess.run(["zensical", "build", "--clean", "-f", sys.argv[1]], check=True)
            publish(job.result())
