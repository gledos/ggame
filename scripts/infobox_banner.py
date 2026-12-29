"""将信息框首图排成横幅背景，另存透明标题供列表、搜索和分享图共用。"""
from pathlib import Path
import math
import re
from http.client import HTTPSConnection
from io import BytesIO
from tempfile import NamedTemporaryFile
from urllib.parse import quote, unquote, urlsplit

from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont
import pillow_jxl  # 注册 JPEG XL 解码器


def read_image(url):
    # 只向本站媒体库请求图片，不跟随重定向。
    path = quote(unquote(urlsplit(url).path), safe="/")
    connection = HTTPSConnection("media.gledos.science", timeout=20)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"信息框首图 HTTP {response.status}：{url}")
        data = response.read(25 * 1024 * 1024 + 1)
    finally:
        connection.close()
    if len(data) > 25 * 1024 * 1024:
        raise ValueError(f"信息框首图过大：{url}")
    with Image.open(BytesIO(data)) as image:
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


def background(image, style="photo"):
    base = Image.new("RGB", image.size, "#25334a")
    base.paste(image, mask=image.getchannel("A"))
    blur = ImageOps.fit(base, (1240, 400), centering=(.5, .39))
    blur = blur.filter(ImageFilter.GaussianBlur(38))
    shade = Image.linear_gradient("L").rotate(90).resize(blur.size)
    blur.paste("#08142a", (0, 0, *blur.size), shade.point(lambda v: max(0, 130 - v * .75)))
    if style == "vinyl":
        disc = vinyl(base)
        blur.paste(disc, (825, 32), disc)
        cover = ImageOps.contain(image, (348, 348), Image.Resampling.LANCZOS)
        blur.paste(cover, (856 - cover.width // 2, 200 - cover.height // 2), cover)
        return blur
    if style == "book":
        cover = ImageOps.contain(image, (480, 364), Image.Resampling.LANCZOS)
        x, y = 918 - cover.width // 2, 200 - cover.height // 2
        draw = ImageDraw.Draw(blur)
        for n in range(10, 0, -1):
            color = "#343039" if n == 10 else ("#bab5ab" if n % 3 == 0 else "#ece9de")
            draw.line((x + cover.width + n - 1, y + n // 2,
                       x + cover.width + n - 1, y + cover.height + n // 2), fill=color)
        blur.paste(cover, (x, y), cover)
        return blur
    photo = ImageOps.contain(image, (570, 400), Image.Resampling.LANCZOS)
    blur.paste(photo, (918 - photo.width // 2, (400 - photo.height) // 2), photo)
    return blur


def lettering(title, subtitle, font):
    layer = Image.new("RGBA", (558, 190))
    draw = ImageDraw.Draw(layer)
    lines = subtitle.splitlines()
    if len(lines) > 2:
        raise ValueError(f"{title} 的横幅副标题最多两行")
    entries = [(title, 84, [110, 67, 48][len(lines)])]
    entries.extend((line, 36, 145 if len(lines) == 1 else 112 + 40 * i)
                   for i, line in enumerate(lines))
    for text, size, y in entries:
        face = font
        if re.search("[가-힣]", text):
            apple = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
            windows = Path("C:/Windows/Fonts/malgunbd.ttf")
            if apple.exists():
                face = lambda n: ImageFont.truetype(apple, n, index=4)
            elif windows.exists():
                face = lambda n: ImageFont.truetype(windows, n)
        while size > 20 and face(size).getlength(text) > 518:
            size -= 1
        chosen = face(size)
        if chosen.getlength(text) > 518:
            while chosen.getlength(text + "…") > 518:
                text = text[:-1]
            text += "…"
        draw.text((22, y), text, "white", font=chosen, anchor="lm")
    return layer


def generate(config, paths, font):
    if all(path.is_file() for path in paths):
        return
    banner = config["banner"]
    photo = read_image(banner["source"])
    label = lettering(banner.get("heading", config["title"]), banner["subtitle"], font)
    for path, image in zip(paths, (background(photo, banner.get("style", "photo")), label)):
        path.parent.mkdir(exist_ok=True, parents=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            image.save(temporary, "WEBP", lossless=image is label, quality=90)
        Path(temporary.name).replace(path)
