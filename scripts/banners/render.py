# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.57.0", "pillow==13.0.0", "pillow-jxl-plugin==1.3.8"]
# ///
"""把 art/banners/ 里的 HTML 画成横幅和分享卡。

uv run scripts/banners/render.py 场景名…          画出两个版式
uv run scripts/banners/render.py --all           全部重画
uv run scripts/banners/render.py --sheet 图 场景名…  另拼一张对照图，含手机宽度的列表尺寸
HTML 里的 src/ 指向主签出同级 ggame-media/sources/ggame/banner/场景名/，
media/ 指向本站媒体库 ggame/，本机没有时联网读取。JXL 会先转成 PNG。
标志四周有透明边时在网址后面加 ?trim，例如 src/logo.png?trim。

成品存进 ggame-media/files/ggame/banner/，文件名带版本，例如 full-muse-dash-1a2b3c4d.webp（宽幅）
和同名的 .avif（分享卡）。版本由两张图的内容算出，写回 HTML。确认后上传，网站才能显示：
../ggame-media/upload.py files/ggame/banner
"""
import argparse
import hashlib
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit
from urllib.request import ProxyHandler, Request, build_opener

from PIL import Image
import pillow_jxl  # noqa: F401  注册 JPEG XL 解码器
from playwright.sync_api import sync_playwright

from turns import turn

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/banners"
MAIN = Path(subprocess.check_output(
    ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT, text=True).strip()).parent
MEDIA = MAIN.parent / "ggame-media"
SIZES = {"wide": (1240, 400), "card": (1200, 630)}
OUTPUT = MEDIA / "files/ggame/banner"
VERSION = re.compile(r'<meta name="version" content="([0-9a-f]{8})">')
SOURCE = re.compile(r'<meta name="source" content="([^"]+)">')
CHECK = """async () => {
  await document.fonts.ready;
  const bad = [];
  for (const img of document.images) {
    try { await img.decode(); } catch { bad.push('图片读不出来：' + img.getAttribute('src')); }
  }
  for (const el of document.querySelectorAll('.name, .sub, .logo, [data-keep]')) {
    const r = el.getBoundingClientRect();
    if (!r.width) continue;
    if (r.left < 24 || r.top < 16 || r.right > innerWidth - 16 || r.bottom > innerHeight - 16)
      bad.push('太靠边或出界：' + (el.className || el.tagName) + ' ' + [r.left, r.top, r.right, r.bottom].map(Math.round));
    if (document.documentElement.classList.contains('card') && r.left < 460 && r.top < 110)
      bad.push('压住角标：' + (el.className || el.tagName));
  }
  return bad;
}"""


def save(scene, wide, card):
    """按内容取版本，写回源稿。旧版只删本机的，已经上传的留在媒体库。"""
    source = ART / f"{scene}.html"
    html = source.read_text(encoding="utf-8")
    version = hashlib.sha256(wide + card).hexdigest()[:8]
    line = f'<meta name="version" content="{version}">'
    html = VERSION.sub(line, html) if VERSION.search(html) else html.replace('<meta name="source"', line + '\n<meta name="source"', 1)
    source.write_text(html, encoding="utf-8")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for old in OUTPUT.glob(f"full-{scene}-*"):
        if re.fullmatch(rf"full-{re.escape(scene)}-[0-9a-f]{{8}}", old.stem) and version not in old.stem:
            old.unlink()
    (OUTPUT / f"full-{scene}-{version}.webp").write_bytes(wide)
    (OUTPUT / f"full-{scene}-{version}.avif").write_bytes(card)


def outputs(scene):
    version = VERSION.search((ART / f"{scene}.html").read_text(encoding="utf-8"))[1]
    return {"wide": OUTPUT / f"full-{scene}-{version}.webp", "card": OUTPUT / f"full-{scene}-{version}.avif"}


def body(file_bytes, suffix, trim):
    if suffix.lower() != ".jxl" and not trim:
        return file_bytes
    image = Image.open(BytesIO(file_bytes))
    if trim:
        image = image.convert("RGBA")
        image = image.crop(image.getchannel("A").point(lambda a: 255 * (a > 12)).getbbox())
    out = BytesIO()
    image.save(out, "PNG", compress_level=1)
    return out.getvalue()


def serve(route, scene):
    path = unquote(urlsplit(route.request.url).path).lstrip("/")
    kind, _, rest = path.partition("/")
    if kind == "src":
        file = MEDIA / "sources/ggame/banner" / scene / rest
    elif kind == "media":
        file = MEDIA / "files/ggame" / rest
    else:
        file = ART / path
    if file.is_file():
        data = file.read_bytes()
    elif kind == "media":
        url = "https://media.gledos.science" + urlsplit(route.request.url).path.replace("/media/", "/ggame/", 1)
        data = build_opener(ProxyHandler({})).open(Request(url, headers={"User-Agent": "banner-render"}), timeout=30).read()
    else:
        print(f"{scene}：没有文件 {file}", file=sys.stderr)
        return route.fulfill(status=404)
    types = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml",
             ".js": "text/javascript"}
    kind = types.get(file.suffix.lower())
    route.fulfill(body=body(data, file.suffix, urlsplit(route.request.url).query == "trim"), **({"content_type": kind} if kind else {}))


def render(scenes):
    shells = sorted(Path.home().glob("Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell"))
    failed = False
    with sync_playwright() as p:
        browser = p.chromium.launch(**({"executable_path": str(shells[-1])} if shells else {"channel": "chrome"}))
        for scene in scenes:
            html = (ART / f"{scene}.html").read_text(encoding="utf-8")
            if not SOURCE.search(html):
                print(f"{scene}：缺 <meta name=\"source\" …>", file=sys.stderr)
                failed = True
                continue
            images = []
            for kind, (w, h) in SIZES.items():
                page = browser.new_page(viewport={"width": w, "height": h})
                page.route("http://banner/**", lambda route, _, scene=scene: serve(route, scene))
                page.goto(f"http://banner/{scene}.html", timeout=15000)
                page.evaluate(f"document.documentElement.className = '{kind}'")
                for problem in page.evaluate(CHECK):
                    print(f"{scene} {kind}：{problem}", file=sys.stderr)
                    failed = True
                image = Image.open(BytesIO(page.screenshot())).convert("RGB")
                page.close()
                out = BytesIO()
                if kind == "wide":
                    image.save(out, "WEBP", quality=76, method=6)
                else:
                    image.save(out, "AVIF", quality=60, speed=3, max_threads=2)
                images.append(out.getvalue())
            save(scene, *images)
        browser.close()
    return failed


def sheet(scenes, dest):
    sys.path[:0] = [str(ROOT / "extensions"), str(ROOT / "scripts")]
    rows = []
    for scene in scenes:
        files = outputs(scene)
        wide, card = (Image.open(files[k]).convert("RGB") for k in ("wide", "card"))
        row = Image.new("RGB", (1240, 336), "#f4f5fa")
        row.paste(wide.resize((620, 200), Image.Resampling.LANCZOS), (0, 8))
        row.paste(wide.resize((358, 115), Image.Resampling.LANCZOS), (0, 216))
        row.paste(card.resize((600, 315), Image.Resampling.LANCZOS), (632, 8))
        rows.append(row)
    out = Image.new("RGB", (1240, 336 * len(rows)), "#f4f5fa")
    for i, row in enumerate(rows):
        out.paste(row, (0, 336 * i))
    out.save(dest, quality=90)
    print(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenes", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--sheet", type=Path)
    args = parser.parse_args()
    names = sorted(f.stem for f in ART.glob("*.html")) if args.all else args.scenes
    with turn("render", 3):
        bad = render(names)
    if args.sheet:
        sheet(names, args.sheet)
    sys.exit(bad)
