"""为有横幅的条目生成静态分享图，更新 HTML 里的图片地址。"""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
from tempfile import NamedTemporaryFile
import time

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from uniseg.graphemecluster import grapheme_clusters
from uniseg.linebreak import line_break_units

from banner_assets import asset_url, banner_assets, resolve_banner
from wiki_content import is_draft, read_meta

from . import infobox_banner, media
from .site import DOCS, ROOT, main_checkout

CACHE = main_checkout() / ".social-cache"  # 各工作树共用；按内容命名，几个构建同时写也不会冲突
CONFIG = re.compile(r'<script type="application/json" id="gg-social-card">(.*?)</script>', re.S)
INK = "#102948"
SIZE = (1200, 630)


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


def fit_title(title, room, sizes):
    """按实际宽度优先排成一行。两行优先在标点、单词允许的位置平衡断行，写了换行就照写的断。"""
    sizes = list(sizes)
    if "\n" in title:
        lines = title.split("\n", 1)
        face = next((font(n) for n in sizes if max(map(font(n).getlength, lines)) <= room), font(sizes[-1]))
        return face, lines
    title = " ".join(title.split())
    for size in sizes[:len(sizes) // 2]:
        if font(size).getlength(title) <= room:
            return font(size), [title]
    # 外国人名在间隔号后面断开。
    units = re.findall("[^·]+·*", title) if "·" in title else list(line_break_units(title))
    for size in sizes:
        face = font(size)
        if face.getlength(title) > room * 2:
            continue
        best = None
        for i in range(1, len(units)):
            left, right = "".join(units[:i]).rstrip(), "".join(units[i:]).lstrip()
            width = max(face.getlength(left), face.getlength(right))
            if width <= room and (best is None or width < best[0]):
                best = width, [left, right]
        if best:
            return face, best[1]

    # 超长单词按字素拆分，保留组合字符。只有第三行确实放不下时才省略。
    lines = [""]
    for unit in units:
        for part in grapheme_clusters(unit) if face.getlength(unit) > room else [unit]:
            if face.getlength((lines[-1] + part).rstrip()) > room:
                if len(lines) == 2:
                    last = list(grapheme_clusters(lines[-1].rstrip()))
                    while face.getlength("".join(last) + "…") > room:
                        last.pop()
                    return face, [lines[0].rstrip(), "".join(last) + "…"]
                lines.append("")
            lines[-1] += part
    return face, lines


@lru_cache
def gradient():
    # 28° 渐变，左下角最深。
    ramp = Image.linear_gradient("L").resize((256, 256))
    mask = ramp.transform(SIZE, Image.Transform.AFFINE, (0, 0, 0, .11, -.21, 118))
    return mask.point(lambda x: max(0, 226 - x * 1.7))


def badge(image, site):
    """左上角从顶边垂下来的站名角标，底色固定，压在什么图上都看得清。"""
    face = font(34)
    width = round(face.getlength(site)) + 108
    tab = Image.new("L", (width * 2, 168))
    ImageDraw.Draw(tab).rounded_rectangle((0, -80, width * 2 - 1, 167), 48, fill=255)
    tab = tab.resize((width, 84), Image.Resampling.LANCZOS)
    glow = Image.new("L", (width + 80, 140))
    glow.paste(tab.point(lambda a: a * .35), (40, 6))
    image.paste("black", (8, 0, 8 + glow.width, glow.height), glow.filter(ImageFilter.GaussianBlur(14)))
    image.paste("#e6efff", (48, 0, 48 + width, 84), tab)
    icon = Image.open(DOCS / "favicon.png").convert("RGBA").resize((48, 48), Image.Resampling.LANCZOS)
    image.paste(icon, (68, 18), icon)
    ImageDraw.Draw(image).text((130, 43), site, INK, font=face, anchor="lm")
    return image


def infobox_files(scene):
    """由信息框首图生成的宽幅和分享卡。"""
    folder = CACHE / "infobox" / common_key().hexdigest()
    return [folder / name for name in (*banner_assets(scene), f"{scene}-card.webp")]


downloads = {}  # prepare() 提前下载的底图


def read_media(name):
    early = downloads.pop(name, None)
    return Image.open(BytesIO(early.result() if early else media.read_bytes(asset_url(name))))


def render(config):
    banner = config["banner"]
    scene = banner["scene"]
    if banner.get("infobox") or scene.startswith("full-"):
        image = Image.open(infobox_files(scene)[1]) if banner.get("infobox") else read_media(f"{scene}.avif")
        image = image.convert("RGB")
        if image.size != SIZE:
            raise ValueError(f"{scene} 的分享卡应为 1200 × 630，现在是 {image.size}")
    else:
        width = banner.get("width", 45)
        if type(width) not in (int, float) or not 0 < width <= 100:
            raise ValueError(f"{scene} 的标志宽度无效：{width}")
        right = banner.get("position") == "right"
        art, logo = map(read_media, banner_assets(scene))
        image = ImageOps.fit(art.convert("RGB"), SIZE, Image.Resampling.LANCZOS)
        image.paste("#081817", (0, 0, *SIZE), ImageOps.mirror(gradient()) if right else gradient())
        mark = logo.convert("RGBA")
        scale = min(min(width * 1.3, 90) * 12 / mark.width, 330 / mark.height)
        mark = mark.resize(tuple(max(1, round(n * scale)) for n in mark.size), Image.Resampling.LANCZOS)
        x, y = 1144 - mark.width if right else 56, 574 - mark.height
        if banner.get("shadow", True):
            mask = Image.new("L", SIZE)
            mask.paste(mark.getchannel("A").point(lambda a: a * .6), (x, y + 4))
            image.paste("black", (0, 0, *SIZE), mask.filter(ImageFilter.GaussianBlur(6)))
        image.paste(mark, (x, y), mark)
    buf = BytesIO()
    badge(image, config["site"]).save(buf, "JPEG", quality=91)
    return buf.getvalue()


@lru_cache
def common_key():
    face, index = title_face()
    key = hashlib.sha256(str(index).encode())
    for file in (Path(__file__), Path(infobox_banner.__file__), ROOT / "requirements.txt", face,
                 DOCS / "favicon.png"):
        with file.open("rb") as stream:
            key.update(hashlib.file_digest(stream, "sha256").digest())
    return key


def cached(config):
    """返回缓存文件夹和已经画好的图。标题已经画在素材里，正文和搜索别名也不影响分享图。
    媒体库的文件不会原名替换，按名称判断，不用下载。"""
    banner = config["banner"]
    key = common_key().copy()
    layout = {k: banner[k] for k in ("scene", "position", "width", "shadow") if k in banner}
    key.update(json.dumps([config["site"], layout], sort_keys=True).encode())
    if banner.get("infobox"):
        paths = infobox_files(banner["scene"])
        infobox_banner.generate(config, paths, font, fit_title)
        for path in paths:
            key.update(hashlib.sha256(path.read_bytes()).digest())
    folder = CACHE / key.hexdigest()
    return folder, next((file for file in folder.glob("*.jpg")
                         if re.fullmatch(r"[0-9a-f]{16}", file.stem) and file.stat().st_size), None)


def card(config):
    folder, ready = cached(config)
    if ready:
        return ready, False
    folder.mkdir(parents=True, exist_ok=True)
    image = render(config)
    dest = folder / (hashlib.sha256(image).hexdigest()[:16] + ".jpg")
    with NamedTemporaryFile(dir=folder, delete=False) as temp:
        temp.write(image)
    Path(temp.name).replace(dest)
    return dest, True


def prepare(settings):
    """与 Zensical 并行，只读源文件，把图片先画进缓存。草稿及特殊页面留给最终 HTML 核对。"""
    configs = [dict(title=meta["title"], banner=resolve_banner(path, meta["title"], meta["banner"]),
                    site=settings["site_name"], url=settings["site_url"])
               for path in DOCS.rglob("*.md") if not is_draft(path)
               and (meta := read_meta(path) or {}).get("title") and meta.get("banner")]
    with ThreadPoolExecutor(8) as pool:
        for config in configs:
            scene = config["banner"]["scene"]
            if scene.startswith("full-") and not cached(config)[1]:
                name = f"{scene}.avif"
                downloads[name] = pool.submit(media.read_bytes, asset_url(name))
                time.sleep(.05)  # 媒体库限制每 10 秒 300 次请求
        for config in configs:
            card(config)


def run(site):
    output = site.root / "assets/social"
    output.mkdir(exist_ok=True)
    (site.root / "assets/search").mkdir(exist_ok=True)
    count = created = 0
    for page in site:
        match = CONFIG.search(page.html)
        if not match:
            continue
        config = json.loads(match[1])
        source = (DOCS / page.path).with_suffix(".md")
        written = "__infobox__" if config["banner"].get("infobox") else config["banner"]["scene"]
        banner = config["banner"] = resolve_banner(source, config["title"], config["banner"])
        image, fresh = card(config)
        shutil.copyfile(image, output / image.name)
        html = page.html[:match.start()] + page.html[match.end():]
        if banner.get("infobox"):
            art = infobox_files(banner["scene"])[0]
            shutil.copyfile(art, site.root / "assets/search" / art.name)
        html = html.replace(f'data-pagefind-meta="banner">{written}<', f'data-pagefind-meta="banner">{banner["scene"]}<')
        page.html = html.replace("assets/social/__card__.jpg", "assets/social/" + image.name)
        count += 1
        created += fresh
    return f"{count} 张分享图，{created} 张没有提前画好"
