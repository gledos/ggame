"""把信息框首图和名称排成一张宽幅、一张分享卡。"""
from pathlib import Path
import math
import re
import sys
import time
from http.client import HTTPException, HTTPSConnection
from io import BytesIO
from tempfile import NamedTemporaryFile
from urllib.parse import quote, unquote, urlsplit

from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont
import pillow_jxl  # 注册 JPEG XL 解码器


TRIES = 5  # 取图时断线，最多试几次；间隔 2、4、8、16 秒，熬得过约半分钟的断网


def read_bytes(url):
    for tried in range(1, TRIES + 1):
        try:
            return _read_bytes(url)
        except (OSError, HTTPException) as error:  # 断线、超时；图片不存在等 ValueError 不重试
            if tried == TRIES:
                raise
            print(f"取图断线，{2 ** tried} 秒后再试：{url}（{type(error).__name__}）", file=sys.stderr, flush=True)
            time.sleep(2 ** tried)


def _read_bytes(url):
    # 只向本站媒体库请求图片，不跟随重定向。
    path = quote(unquote(urlsplit(url).path), safe="/")
    connection = HTTPSConnection("media.gledos.science", timeout=20)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"媒体库图片 HTTP {response.status}：{url}")
        data = response.read(25 * 1024 * 1024 + 1)
    finally:
        connection.close()
    if len(data) > 25 * 1024 * 1024:
        raise ValueError(f"媒体库图片过大：{url}")
    return data


def read_image(url):
    with Image.open(BytesIO(read_bytes(url))) as image:
        return ImageOps.exif_transpose(image).convert("RGBA")


def vinyl(cover):
    # 唱片直径略小于封套，右侧露出约四成。中心标签沿用封面配色。
    disc = Image.new("RGBA", (336, 336))
    draw = ImageDraw.Draw(disc)
    for degree in range(360):
        value = 14 + round(54 * math.cos(math.radians(degree - 12)) ** 32)
        draw.pieslice((0, 0, 335, 335), degree, degree + 1, (value, value, value + 5))
    for inset in range(5, 109, 5):
        draw.ellipse((inset, inset, 335-inset, 335-inset), outline=(16, 16, 20), width=2)
    mask = Image.new("L", (116, 116))
    ImageDraw.Draw(mask).ellipse((0, 0, 115, 115), fill=255)
    disc.paste(ImageOps.fit(cover, mask.size), (110, 110), mask)
    draw.ellipse((162, 162, 174, 174), fill="#16161a")
    return disc


def field(image):
    """从照片左缘取底色和字色。白底照片保留浅底配深字，其余压到白字能看清的深浅。"""
    r, g, b = image.convert("RGB").crop((0, 0, max(1, image.width // 6), image.height)).resize(
        (1, 1), Image.Resampling.BOX).getpixel((0, 0))
    light = (.299 * r + .587 * g + .114 * b) / 255
    if light > .82:
        return (r, g, b), "#1b2430"
    scale = min(1, .3 / max(light, .01))
    return tuple(round(c * scale) for c in (r, g, b)), "#ffffff"


def background(image, style="photo", size=(1240, 400), focus=(50, 30), share=None):
    """宽幅和分享卡共用。照片靠右铺满，左边融进底色；封面整张露出来。"""
    w, h = size
    base = Image.new("RGB", image.size, "#25334a")
    base.paste(image, mask=image.getchannel("A"))
    color, ink = field(base)
    canvas = Image.new("RGB", size, color)
    if style == "photo":
        width = round(w * (share or (68 if base.width > base.height * 1.1 else 54)) / 100)
        photo = ImageOps.fit(base, (width, h), Image.Resampling.LANCZOS, centering=[n / 100 for n in focus])
        fade = Image.linear_gradient("L").rotate(90).resize((round(width * .42), h))
        mask = Image.new("L", photo.size, 255)
        mask.paste(fade, (0, 0))
        canvas.paste(photo, (w - width, 0), mask)
        return canvas, ink
    side = round(min(h * .86, w * .36) if style == "vinyl" else h * .86)
    cover = ImageOps.contain(image, (side, side), Image.Resampling.LANCZOS)
    extra = round(cover.width * .33) if style == "vinyl" else 10
    x, y = min(round(w * .74) - cover.width // 2, w - 40 - cover.width - extra), (h - cover.height) // 2
    shadow = Image.new("L", size)
    shadow.paste(120, (x - 8, y + 14, x + cover.width + 8, y + cover.height + 14))
    canvas.paste("black", (0, 0, w, h), shadow.filter(ImageFilter.GaussianBlur(18)))
    if style == "vinyl":
        disc = vinyl(base).resize((side - 12, side - 12), Image.Resampling.LANCZOS)
        canvas.paste(disc, (x + cover.width + extra - disc.width, y + 6), disc)
    else:
        draw = ImageDraw.Draw(canvas)
        for n in range(10, 0, -1):
            color = "#343039" if n == 10 else ("#bab5ab" if n % 3 == 0 else "#ece9de")
            draw.line((x + cover.width + n - 1, y + n // 2,
                       x + cover.width + n - 1, y + cover.height + n // 2), fill=color)
    canvas.paste(cover, (x, y), cover)
    return canvas, ink


def lettering(canvas, ink, title, subtitle, font, fit_title):
    """名称最多两行，副标题最多两行。宽幅垂直居中，分享卡靠下，给左上角的站名角标留位置。"""
    w, h = canvas.size
    lines = subtitle.splitlines()
    if len(lines) > 2:
        raise ValueError(f"{title} 的横幅副标题最多两行")
    wide = w > h * 2.5
    room = round(w * .46)
    face, names = fit_title(title, room, range(104 if wide else 124, 47, -2))
    rows = [(text, face, face.size * 1.14) for text in names]
    for text in lines:
        size = 42
        while size > 24 and font(size).getlength(text) > room:
            size -= 2
        rows.append((text, korean(text, font)(size), size * 1.35))
    if lines:
        rows[len(names) - 1] = (*rows[len(names) - 1][:2], face.size * 1.14 + 10)
    total = sum(row[2] for row in rows)
    y = (h - total) / 2 if wide else h - 60 - total
    draw = ImageDraw.Draw(canvas, "RGBA")
    for i, (text, chosen, step) in enumerate(rows):
        fill = ink if i < len(names) else ink + "d9"
        draw.text((56, y + step / 2), text, fill, font=korean(text, font)(chosen.size), anchor="lm")
        y += step
    return canvas


def korean(text, font):
    if re.search("[가-힣]", text):
        apple = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
        windows = Path("C:/Windows/Fonts/malgunbd.ttf")
        if apple.exists():
            return lambda n: ImageFont.truetype(apple, n, index=4)
        if windows.exists():
            return lambda n: ImageFont.truetype(windows, n)
    return font


def generate(config, paths, font, fit_title):
    """paths 是宽幅和分享卡两个文件。"""
    if all(path.is_file() for path in paths):
        return
    banner = config["banner"]
    photo = read_image(banner["source"])
    for path, size in zip(paths, ((1240, 400), (1200, 630))):
        image, ink = background(photo, banner.get("style", "photo"), size, banner["focus"], banner.get("width"))
        lettering(image, ink, banner.get("heading", config["title"]), banner["subtitle"], font, fit_title)
        path.parent.mkdir(exist_ok=True, parents=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            image.save(temporary, "WEBP", quality=90)
        Path(temporary.name).replace(path)
