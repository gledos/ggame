# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0", "pillow-jxl-plugin==1.3.8", "pyyaml==6.0.4", "uniseg==0.10.1"]
# ///
"""用 Pillow 把 art/banners/ 里的 TOML 画成横幅和分享卡。

uv run scripts/banners/compose.py --sheet 图.jpg 名称…    画出成品，另存一张对照图，从左到右是深色、浅色、分享卡
uv run scripts/banners/compose.py --all                  全部重画
成品存进 ggame-media/files/ggame/banner/，文件名带版本，版本写在源稿第一行，不用手填。
两种模式各有一张的，版本以 -auto 结尾，浅色那张的文件名再加 -light。
图片网址里的 src/ 指向主签出同级 ggame-media/sources/ggame/banner/名称/，media/ 指向 ggame-media/files/ggame/。
SVG 用 macOS 自带的 sips 转成大尺寸透明 PNG，存进 .social-cache/svg/。

每份 TOML 写 sources（出处）、name（名字）或 logo（标志），再选一种画面：
full   铺满的图，bright 压暗深色版。wide、card 写 [左, 上, 宽]，没有碰到左右边的一侧融进底色
object 正面物件，crop 裁原图，round 是圆角占宽度的比例，tint = true 让单色图标跟着字色变。
       wide、card 写宽度，或 [中心横坐标, 上边, 宽]
lines  界面里的一句，画成大圆角卡片，写法见 panel()。wide、card 写字号
lens   放大镜里的几行字，on 是选中的那一行，mark 是它的底色，fill 是圈的颜色。wide、card 写 [圆心横坐标, 圆心纵坐标, 外圈直径]

配色只有一个源色，默认从标志取，标志是黑白的就从物件取。取不准才写 color：换一张图来取，或直接写色值，并注明出自哪里。
深色横幅和分享卡的底色是色调 45，配白字，黑白标志没有彩度，改用色调 25。浅色横幅是色调 88，配色调 20 的字。
主视觉上的标志太暗时写 white = true，改成白色。个别条目可以用 tone 改深色底的色调。shared = true 时两种模式共用深色那张。
full 不写 color 就是主视觉铺满，压左下暗角，也是两种模式共用。
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import hashlib
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, ImageStat
import pillow_jxl  # noqa: F401  注册 JPEG XL 解码器

from hct import color, hct
from turns import turn

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "extensions"), str(ROOT / "scripts")]
from sitebuild.social_cards import font  # noqa: E402  字体与分享图相同，所以要装 pyyaml、uniseg

ART = ROOT / "art/banners"
MAIN = Path(subprocess.check_output(
    ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT, text=True).strip()).parent
MEDIA = MAIN.parent / "ggame-media"
OUTPUT = MEDIA / "files/ggame/banner"
SCALE = 2  # 先画两倍大再缩小，边缘平滑
LANCZOS = Image.Resampling.LANCZOS
INK = "#080a0f"
# left、bottom 是名字的边距，物件离右边也至少有 left。text 是名字的字号，标志按面积统一大小，再限制高和宽。
# spot 是物件的中心，corner 是卡片的圆角
LAYOUTS = {
    "wide": dict(size=(1240, 400), left=52, bottom=46, text=88, area=36000, high=(72, 138), long=420, spot=(920, 200), corner=56),
    "card": dict(size=(1200, 630), left=64, bottom=64, text=116, area=62000, high=(94, 184), long=560, spot=(880, 300), corner=72),
}


def locate(name, url):
    kind, _, rest = url.partition("/")
    own = MEDIA / "sources/ggame/banner" / name
    file = (own if kind == "src" else MEDIA / "files/ggame") / rest
    if file.suffix != ".svg":
        return file
    png = ROOT / ".social-cache/svg" / f"{name}-{file.stem}.png"
    if not png.exists() or png.stat().st_mtime < file.stat().st_mtime:
        # sips 按 SVG 写明的宽高画，先改大，线条才清楚。
        svg = file.read_text(encoding="utf-8")
        tag = re.search(r"<svg\b[^>]*>", svg)[0]
        view = re.search(r"""viewBox=["']([^"']+)""", tag)
        width, height = (map(float, re.split(r"[\s,]+", view[1].strip())[2:]) if view else
                         (float(re.search(rf"""\s{side}=["']([\d.]+)""", tag)[1]) for side in ("width", "height")))
        if not view:
            tag, svg = (text.replace("<svg", f'<svg viewBox="0 0 {width} {height}"', 1) for text in (tag, svg))
        big = re.sub(r"""\s(width|height)=["'][^"']*["']""", "", tag).replace(
            "<svg", f'<svg width="1600" height="{round(1600 * height / width)}"', 1)
        png.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory() as folder:
            temp = Path(folder, "big.svg")
            temp.write_text(svg.replace(tag, big), encoding="utf-8")
            subprocess.run(["sips", "-s", "format", "png", temp, "--out", png], check=True, capture_output=True)
    return png


def read(name, url):
    return ImageOps.exif_transpose(Image.open(locate(name, url))).convert("RGBA")


def widen(image, width):
    return image.resize((round(width), round(image.height * width / image.width)), LANCZOS)


def rounded(size, radius):
    mask = Image.new("L", [n * 2 for n in size])
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] * 2 - 1, size[1] * 2 - 1), radius * 2, fill=255)
    return mask.resize(size, LANCZOS)


def seed(image):
    """图里占得最多、又够鲜艳的颜色，返回色相、彩度、色调。照 MD3 的办法给每种颜色打分，黑白图彩度为 0。"""
    image = image.copy()
    image.thumbnail((128, 128))
    counts = Counter((r >> 3, g >> 3, b >> 3) for r, g, b, a in image.get_flattened_data() if a > 128)
    found = [(*hct(*(n * 8 + 4 for n in key)), count) for key, count in counts.items()]
    found = [row for row in found if row[1] > 16]
    if not found:
        return 0, 0, 45

    def score(row):
        near = sum(count for hue, _, _, count in found if abs((hue - row[0] + 180) % 360 - 180) < 15)
        return 70 * near / counts.total() + (row[1] - 48) * (.3 if row[1] > 48 else .1)
    return max(found, key=score)[:3]


def source(name, data):
    if data.get("color", "").startswith("#"):
        return hct(*ImageColor.getrgb(data["color"]))
    urls = [data["color"]] if "color" in data else [data[key] for key in ("logo", "object") if key in data]
    return next((found for url in urls if (found := seed(read(name, url)))[1]), (0, 0, 45))


def smooth(n, top=255):
    n = min(1, n / top)
    return n * n * (3 - 2 * n)


@lru_cache
def shade(size):
    """左下暗角，所有图相同。"""
    w, h = size
    rx, ry = round(w * .66), round(h * 1.2)
    mask = Image.new("L", size)
    # radial_gradient 四边中点的值是 181，到那里正好全透明。
    glow = Image.radial_gradient("L").resize((rx * 2, ry * 2), Image.Resampling.BICUBIC)
    mask.paste(glow.point(lambda n: round(205 * (1 - smooth(n, 180)))), (-rx, h - ry))
    return mask


def drop(canvas, art, x, y, soft=12 * SCALE, strength=.28):
    """贴上物件，下面垫一层柔和投影。"""
    x, y = round(x), round(y)
    shadow = Image.new("L", canvas.size)
    shadow.paste(art.getchannel("A").point(lambda a: round(a * strength)), (x, round(y + soft * .5)))
    canvas.paste("black", (0, 0, *canvas.size), shadow.filter(ImageFilter.GaussianBlur(soft)))
    canvas.paste(art, (x, y), art)


def place(canvas, art, box):
    """铺满的图。没有碰到左右边的一侧融进底色。"""
    x, y, width = (round(n * SCALE) for n in box)
    art = widen(art, width)
    fade = Image.new("L", art.size, 255)
    edge = Image.linear_gradient("L").rotate(90).resize((round(width * .34), art.height)).point(
        lambda n: round(255 * smooth(n)))
    if x > 0:
        fade.paste(edge, (0, 0))
    if x + width < canvas.width:
        fade.paste(ImageOps.mirror(edge), (width - edge.width, 0))
    canvas.paste(art, (x, y), ImageChops.multiply(art.getchannel("A"), fade))


def panel(data, size, corner):
    """大圆角卡片。每行写 text，前面可以加 dots（每个字一个圆点），box = true 时画成输入框。mark 是圆点和框的颜色。
    fill、ink 是卡片的底色和字色，不写就由源色算。"""
    pad, face, rows = round(size * .8), font(size), []
    for row in data["lines"]:
        text, dots = row["text"], row.get("dots", "")
        # 书名号靠外的半边是空的，不算宽度，文字才对得齐。
        left = size * .5 * (text[0] == "《") - size * (.5 if "box" in row else 1.2 * len(dots) + .15 * bool(dots))
        width = face.getlength(text) - left - size * .5 * ((text[-1] == "》") - ("box" in row))
        rows.append((text, dots, "box" in row, left, width, round(size * (1.7 if "box" in row else 1.3))))
    width = round(max(row[4] for row in rows)) + pad * 2
    art = Image.new("RGBA", (width, sum(row[5] for row in rows) + pad * 2 - round(size * .2)))
    art.paste(data["fill"], (0, 0, *art.size), rounded(art.size, corner))
    draw, y = ImageDraw.Draw(art), pad - size * .1
    for text, dots, box, left, _, height in rows:
        middle = y + height / 2 - size * .1 * box
        if box:
            draw.rounded_rectangle((pad, y, width - pad, y + height - size * .2), size * .45,
                                   outline=data["mark"], width=round(size * .07))
        for i, char in enumerate(dots):
            x = pad + (i * 1.2 + .55) * size
            draw.circle((x, middle), size * .55, data["mark"])
            draw.text((x, middle), char, "#fff", font(round(size * .66)), "mm")
        draw.text((pad - left, middle), text, data["ink"], face, "lm")
        y += height
    return art


def lens(data, size):
    """正面的放大镜，圈和柄照 Everything 图标，镜片里是列表的几行。圆圈在右上角。"""
    ring = round(size * .145)
    glass, step = size - ring * 2, round(size * .2)
    face = font(round(step * .58))
    sheet = Image.new("RGB", (glass, glass), "#fff")
    draw = ImageDraw.Draw(sheet)
    # 各行左对齐，选中那行的最后一个词居中。
    x = glass / 2 + face.getlength(data["on"].split()[-1]) / 2 - face.getlength(data["on"])
    for i, row in enumerate(data["lens"], -data["lens"].index(data["on"])):
        y = glass / 2 + i * step
        if not i:
            draw.rectangle((0, y - step / 2, glass, y + step / 2), fill=data["mark"])
        draw.text((x, y), row, "#1a1c22" if i else "#fff", face, "lm")
    side = round(size * 1.5)
    art = Image.new("RGBA", (side, side))
    draw = ImageDraw.Draw(art)
    x, y, reach, thick = side - size / 2, size / 2, size * .6, size * .105
    draw.line((x, y, x - reach, y + reach), data["fill"], round(thick * 2))
    draw.circle((x - reach, y + reach), thick, data["fill"])
    draw.circle((x, y), size / 2 - 1, data["fill"])
    art.paste(sheet, (side - size + ring, ring), rounded((glass, glass), glass // 2))
    return art


@lru_cache
def latin(size):
    face = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size)
    face.set_variation_by_name("Semibold")
    return face


def paint(art, ink):
    """整个图形换成一种颜色。原来彩色的，里面的白色镂空。"""
    red, green, blue, alpha = art.split()
    lowest = ImageChops.darker(ImageChops.darker(red, green), blue)
    if ImageStat.Stat(lowest, alpha.point(lambda a: 255 * (a > 128))).mean[0] < 200:
        alpha = ImageChops.multiply(alpha, lowest.point(lambda n: min(255, round((255 - n) * 2.3))))
    art = Image.new("RGBA", art.size, ink)
    art.putalpha(alpha)
    return art


def wrap(text, face, room):
    """放不下就断成最匀称的两行。英文只在空格处断。"""
    if "\n" in text or face.getlength(text) <= room:
        return text
    spots = [i for i, char in enumerate(text) if char == " "]
    if not text.isascii():
        spots += [i for i in range(1, len(text)) if not (text[i - 1].isascii() and text[i].isascii())]
    pairs = [(text[:i].strip(), text[i:].strip()) for i in spots]
    return "\n".join(min(pairs, key=lambda pair: max(map(face.getlength, pair)), default=(text,)))


def title(canvas, name, data, layout, ink, room):
    """左下角的名字或标志，宽度不超过 room。ink 为空时标志用原来的颜色，下面垫投影。"""
    left, bottom = layout["left"] * SCALE, canvas.height - layout["bottom"] * SCALE
    art = Image.new("RGBA", canvas.size)
    if "logo" in data:
        logo = read(name, data["logo"])
        logo = paint(logo, ink or "#fff") if (ink and "keep" not in data) or "white" in data else logo
        logo = logo.crop(logo.getchannel("A").point(lambda a: 255 * (a > 12)).getbbox())
        ratio = logo.width / logo.height
        low, high = layout["high"]
        logo = widen(logo, min(max((layout["area"] / ratio) ** .5, low), high, min(layout["long"], room / SCALE) / ratio) * ratio * SCALE)
        art.paste(logo, (left, bottom - logo.height))
    else:
        load, size = latin if data["name"].isascii() else font, layout["text"] * SCALE
        text = wrap(data["name"], load(size), room)
        longest = max(load(size).getlength(line) for line in text.split("\n"))
        face, lines = load(round(size * min(1, room / longest))), text.split("\n")
        for i, line in enumerate(reversed(lines)):
            ImageDraw.Draw(art).text((left - face.getbbox(line)[0], bottom - face.size * (.07 + i * 1.14)),
                                     line, ink or "#fff", face, "ls")
    drop(canvas, art, 0, 0, 8 * SCALE, 0 if ink else .4)


def compose(name, kind, light=False):
    """返回一张图。两种模式共用的没有浅色版，返回 None。"""
    data = tomllib.loads((ART / f"{name}.toml").read_text(encoding="utf-8"))
    layout, box = LAYOUTS[kind], data[kind]
    size = tuple(n * SCALE for n in layout["size"])
    plain = "full" not in data or "color" in data
    if light and (not plain or "shared" in data):
        return None
    canvas, ink = Image.new("RGB", size), None
    room = size[0] * .62 - layout["left"] * SCALE
    if plain:
        hue, chroma, tone = source(name, data)
        if light:
            back, ink = color(hue, min(chroma, 34), 88), color(hue, min(chroma, 40), 20)
        else:
            back, ink = color(hue, chroma, data.get("tone", 45 if chroma > 12 else 25)), (255, 255, 255)
        canvas.paste(back, (0, 0, *size))
    if "full" in data:
        art = read(name, data["full"])
        art = art.crop(data["crop"]) if "crop" in data else art
        place(canvas, ImageEnhance.Brightness(art).enhance(1 if light else data.get("bright", 1)), box)
        if not ink:
            canvas.paste(INK, (0, 0, *size), shade(size))
    elif "lens" in data:
        art = lens(data, box[2] * SCALE)
        drop(canvas, art, (box[0] + box[2] / 2) * SCALE - art.width, (box[1] - box[2] / 2) * SCALE)
    else:
        if "lines" in data:
            card = {"fill": color(hue, min(chroma, 8), 98), "ink": color(hue, min(chroma, 12), 10)}
            art = panel(card | data, box * SCALE, layout["corner"] * SCALE)
        else:
            art = read(name, data["object"])
            art = widen(art.crop(data["crop"]) if "crop" in data else art, (box if isinstance(box, int) else box[2]) * SCALE)
            art = paint(art, ink) if "tint" in data else art
        if "round" in data:
            art.putalpha(rounded(art.size, round(art.width * data["round"])))
        x, y = (n * SCALE for n in (layout["spot"] if isinstance(box, int) else box[:2]))
        y -= art.height / 2 if isinstance(box, int) else 0
        x = min(x - art.width / 2, canvas.width - layout["left"] * SCALE - art.width)
        drop(canvas, art, x, y)
        # 分享卡的物件在名字上方，够高时不挡名字。
        room = max(size[0] * .28, x - (layout["left"] + 28) * SCALE)
    title(canvas, name, data, layout, ink, room)
    return canvas.resize(layout["size"], LANCZOS)


def encode(image, kind, **options):
    out = BytesIO()
    image.save(out, kind, **options)
    return out.getvalue()


def save(name):
    """画出成品，按内容取版本，写回源稿。旧版已经上传，不删。返回对照图用的三张图。"""
    dark, light, card = compose(name, "wide"), compose(name, "wide", True), compose(name, "card")
    wide = [encode(image, "WEBP", quality=76, method=6) for image in (dark, light) if image]
    share = encode(card, "AVIF", quality=60, speed=3, max_threads=2)
    version = hashlib.sha256(b"".join([*wide, share])).hexdigest()[:8] + ("-auto" if light else "")
    file = ART / f"{name}.toml"
    text = re.sub(r'^version = .*\n', "", file.read_text(encoding="utf-8"), flags=re.M)
    file.write_text(f'version = "{version}"\n{text}', encoding="utf-8")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for suffix, data in zip((".webp", "-light.webp"), wide):
        (OUTPUT / f"full-{name}-{version}{suffix}").write_bytes(data)
    (OUTPUT / f"full-{name}-{version}.avif").write_bytes(share)
    return [image.resize((620, round(620 * image.height / image.width)), LANCZOS) for image in (dark, light or dark, card)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--sheet", type=Path)
    args = parser.parse_args()
    names = sorted(f.stem for f in ART.glob("*.toml")) if args.all else args.names
    if not names:
        parser.error("写上名称，或用 --all 全部重画")
    with turn("render", 3), ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(save, names))
    if args.sheet:
        out = Image.new("RGB", (1900, 346 * len(rows)), "#fff")
        for y, row in enumerate(rows):
            for x, image in enumerate(row):
                out.paste(image, (640 * x, 346 * y))
        out.save(args.sheet, quality=90)
    print(f"画好 {len(names)} 个，存在 {OUTPUT}")
