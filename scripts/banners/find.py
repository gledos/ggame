# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# ///
"""给横幅找图：列出候选，拼成带编号的缩略图，再下载选中的原图。

uv run scripts/banners/find.py steam 名称或appid          商店库横图、标志、封面
uv run scripts/banners/find.py sgdb 名称 [--type logo]     SteamGridDB 横图、标志、封面，用英文名搜
uv run scripts/banners/find.py tmdb 名称或 tv/387          TMDB 剧照，加 --type logo 看片名标志
uv run scripts/banners/find.py commons 关键词              维基共享资源，附作者和许可
uv run scripts/banners/find.py appstore 应用名             App Store 图标和宣传图
以上都可加 --sheet 图.jpg --limit 12。看中后按打印的网址下载：
uv run scripts/banners/find.py get 网址 场景名 hero        存进 ggame-media/sources/ggame/banner/场景名/
uv run scripts/banners/find.py page 网址 文件              存下网页源码，用来找图片网址
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw

from turns import turn

sys.path.append(str(Path(__file__).resolve().parents[1] / "archive"))
import ia_queue  # noqa: E402
from machine_lock import drop_proxies  # noqa: E402

drop_proxies()

MAIN = Path(subprocess.check_output(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                    cwd=Path(__file__).parent, text=True).strip()).parent
SOURCES = MAIN.parent / "ggame-media/sources/ggame/banner"
AGENT = "banner-image-finder/1.0"  # 如实标明是程序，Wikimedia 会拦冒充浏览器的请求
LIMIT = 40 * 1024 * 1024


def archived(request):
    """Internet Archive 和存档脚本共用一个队列。找图可以换来源，正在暂停就直接退出，不占着队。"""
    with ia_queue._state() as state:
        until = state.get("until", 0)
    if until > time.time():
        raise SystemExit(f"Internet Archive 限流，停到 {time.strftime('%H:%M', time.localtime(until))}。先换别的来源，不要直连")
    with ia_queue.turn(request.full_url):
        try:
            with urlopen(request, timeout=60) as response:
                return response.read(LIMIT + 1)
        except HTTPError as error:
            if error.code == 429:
                ia_queue.pause(error.headers.get("Retry-After"))
                raise SystemExit("Internet Archive 返回 429，已让所有会话暂停。先换别的来源") from None
            raise


def fetch(url, data=None):
    url = quote(url, safe=":/%?=&+,;@()!*'~#[]$")
    headers = {"User-Agent": AGENT, **({"Content-Type": "application/json"} if data else {})}
    request = Request(url, data=data and json.dumps(data).encode(), headers=headers)
    host = urlsplit(url).hostname
    if ia_queue.is_ia(url):
        return archived(request)
    # Wikimedia 限得最严，接口一次只放一个请求。等待时不让位，被限流后所有会话一起停
    with turn(host, *((1, 1) if host == "commons.wikimedia.org" else (2, .5) if host.endswith("wikimedia.org") else (6, 0))):
        for wait in (5, 40, None):
            try:
                with urlopen(request, timeout=25) as response:
                    body = response.read(LIMIT + 1)
                break
            except URLError as error:  # 连接中断、请求太频繁时等一等再试，其余状态码直接报错
                if wait is None or getattr(error, "code", 429) != 429:
                    raise
                asked = getattr(error, "headers", None) and error.headers.get("Retry-After", "")
                time.sleep(min(int(asked), 90) if asked and asked.isdigit() else wait)
    if len(body) > LIMIT:
        raise ValueError(f"文件超过 40 MB：{url}")
    return body


def steam(term, kind, limit):
    """返回 (说明, 原图网址, 来源页)。"""
    if not term.isdigit():
        found = json.loads(fetch("https://store.steampowered.com/api/storesearch/?" +
                                 urlencode({"term": term, "l": "schinese", "cc": "HK"})))["items"]
        for item in found[:8]:
            print(f"  appid {item['id']}  {item['name']}")
        if not found:
            return []
        term = str(found[0]["id"])
    rows, seen = [], set()
    for language in ("schinese", "tchinese", "english"):
        query = {"ids": [{"appid": int(term)}], "context": {"language": language, "country_code": "HK"},
                 "data_request": {"include_assets": True}}
        item = json.loads(fetch("https://api.steampowered.com/IStoreBrowseService/GetItems/v1?" +
                                urlencode({"input_json": json.dumps(query)})))["response"]["store_items"][0]
        assets = item.get("assets") or {}
        base = "https://shared.akamai.steamstatic.com/store_item_assets/" + assets.get("asset_url_format", "")
        for key in ("library_hero_2x", "library_hero", "raw_page_background", "library_capsule_2x", "main_capsule_2x"):
            if assets.get(key) and assets[key] not in seen:
                seen.add(assets[key])
                rows.append((f"{key} {language}", base.replace("${FILENAME}", assets[key]),
                             f"https://store.steampowered.com/app/{term}/"))
    for name in ("logo_schinese_2x.png", "logo_schinese.png", "logo_tchinese_2x.png", "logo_2x.png", "logo.png",
                 "library_hero.jpg"):
        if name not in seen:
            rows.insert(0, (name, f"https://cdn.cloudflare.steamstatic.com/steam/apps/{term}/{name}",
                         f"https://store.steampowered.com/app/{term}/"))
    return rows


def sgdb(term, kind, limit):
    games = json.loads(fetch("https://www.steamgriddb.com/api/public/search/autocomplete?" +
                             urlencode({"term": term})))["data"]
    for game in games[:6]:
        print(f"  {game['id']}  {game['name']}")
    if not games:
        return []
    kind = kind or "hero"
    data = json.loads(fetch("https://www.steamgriddb.com/api/public/search/assets",
                            {"static": True, "animated": False, "humor": False, "nsfw": False, "epilepsy": False,
                             "untagged": True, "asset_type": kind, "limit": limit, "game_id": [games[0]["id"]],
                             "order": "score_desc"}))["data"]
    return [(f"{a['width']}×{a['height']} {a.get('style') or ''} {a.get('language') or ''}", a["url"],
             f"https://www.steamgriddb.com/{kind}/{a['id']}") for a in data["assets"] if not a["nsfw"]]


def tmdb(term, kind, limit):
    if not re.fullmatch(r"(tv|movie|person)/\d+[^/]*", term):
        page = fetch("https://www.themoviedb.org/search?" + urlencode({"query": term, "language": "zh-CN"})).decode()
        found = list(dict.fromkeys(re.findall(r'href="/((?:tv|movie)/\d+[^"?/]*)', page)))
        for path in found[:8]:
            title = re.search(rf'href="/{re.escape(path)}[^"]*"[^>]*>\s*<h2[^>]*>(.*?)</h2>', page, re.S)
            print(" ", path, unescape(re.sub("<[^>]+>", " ", title[1])).strip() if title else "")
        if not found:
            return []
        term = found[0]
    pages = ["images/backdrops"] if kind != "logo" else [f"images/logos?image_language={n}" for n in ("zh", "ja", "en")]
    if kind == "grid":
        pages = [f"images/posters?image_language={n}" for n in ("zh", "xx", "en")]  # xx 是去掉文字的海报
    rows = []
    for page in pages:
        url = f"https://www.themoviedb.org/{term}/{page}"
        for path in dict.fromkeys(re.findall(r"/t/p/original/[A-Za-z0-9]+\.(?:jpg|png|svg)", fetch(url).decode())):
            rows.append((page.rpartition("=")[2] if "=" in page else "", "https://image.tmdb.org" + path, url))
    return rows


def commons(term, kind, limit):
    query = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": limit,
             "gsrsearch": term + " filetype:bitmap|drawing", "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 330}
    data = json.loads(fetch("https://commons.wikimedia.org/w/api.php?" + urlencode(query)))
    if "error" in data:
        raise SystemExit("维基共享资源没有查成：" + data["error"].get("info", str(data["error"])))
    rows = []
    for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
        info = page["imageinfo"][0]
        meta = info["extmetadata"]
        # 大图原件常被限流，超过 1920 像素就给站方常备的 1920 像素版
        small, large = info.get("thumburl") or "", info["width"] > 1920 and not info["url"].endswith(".svg")
        best = small.replace("/330px-", "/1920px-") if large and "/330px-" in small else info["url"]
        artist = re.sub(r"<[^>]+>|\s+", " ", meta.get("Artist", {}).get("value", "")).strip()[:50]
        rows.append((f"{info['width']}×{info['height']} {meta.get('LicenseShortName', {}).get('value', '')} {artist}"
                     f" {page['title'][5:60]}", best, info["descriptionurl"], info.get("thumburl")))
    return rows


def appstore(term, kind, limit):
    """中国区搜不到的应用多半已下架，再搜美国区。"""
    rows = []
    for country in ("cn", "us"):
        found = json.loads(fetch("https://itunes.apple.com/search?" + urlencode(
            {"term": term, "entity": "software", "country": country, "limit": 4})))["results"]
        for app in found:
            page = app["trackViewUrl"].partition("?")[0]
            rows.append((f"{country} {app['trackName']} 图标", app["artworkUrl512"].replace("512x512bb", "1024x1024bb"), page))
            rows += [(f"{country} {app['trackName']} 宣传图", re.sub(r"/\d+x\d+bb", "/1290x2796bb", shot), page)
                     for shot in app.get("screenshotUrls", [])[:4]]
    return rows


def thumb(row):
    url = row[1]
    small = row[3] if len(row) > 3 else url if url.endswith(".svg") else url.replace("/t/p/original/", "/t/p/w500/")
    try:
        image = Image.open(BytesIO(fetch(small))).convert("RGBA")
    except (OSError, ValueError):  # 下载失败、图片不完整
        return None
    size = image.size
    image.thumbnail((400, 190), Image.Resampling.LANCZOS)
    return size, image


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site", choices=["steam", "sgdb", "tmdb", "commons", "appstore", "get", "page"])
    parser.add_argument("term")
    parser.add_argument("rest", nargs="*")
    parser.add_argument("--type", choices=["hero", "logo", "grid"])
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--sheet", type=Path)
    args = parser.parse_args()
    if args.site == "page":
        return print(Path(args.rest[0]).write_bytes(fetch(args.term)), "字节")
    if args.site == "get":
        scene, name = args.rest
        if not re.fullmatch(r"[a-z0-9-]+", scene) or not re.fullmatch(r"[\w-]+", name):
            parser.error("场景名和文件名只用小写字母、数字、连字符")
        data = fetch(args.term)
        suffix = Path(urlsplit(args.term).path).suffix.lower()
        if suffix == ".svg" or data.lstrip()[:5] in (b"<svg ", b"<?xml"):
            suffix = ".svg"
        else:
            with Image.open(BytesIO(data)) as image:
                image.verify()
                suffix = {"JPEG": ".jpg", "MPO": ".jpg", "PNG": ".png", "WEBP": ".webp", "AVIF": ".avif", "GIF": ".gif"}[image.format]
                print(image.format, image.size)
        dest = SOURCES / scene / (name + suffix)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return print(dest)
    rows = {"steam": steam, "sgdb": sgdb, "tmdb": tmdb, "commons": commons, "appstore": appstore}[args.site](args.term, args.type, args.limit)
    rows = rows[:args.limit]
    with ThreadPoolExecutor(6) as pool:
        thumbs = list(pool.map(thumb, rows)) if args.sheet else [None] * len(rows)
    canvas = Image.new("RGB", (1230, 215 * ((len(rows) + 2) // 3) or 1), "#777")
    draw = ImageDraw.Draw(canvas)
    for i, ((note, url, page, *_), image) in enumerate(zip(rows, thumbs)):
        if args.site == "steam" and args.sheet and image is None:
            continue  # 猜的文件名，没有这张
        print(f"{i + 1:>2}. {note}{' 看到的尺寸 %d×%d' % image[0] if image else ''}\n    {url}\n    来源 {page}")
        x, y = i % 3 * 410, i // 3 * 215
        draw.text((x + 6, y + 194), str(i + 1), "yellow", font_size=20)
        if image:
            canvas.paste(image[1], (x, y), image[1])
    if args.sheet and rows:
        canvas.save(args.sheet, quality=88)
        print(args.sheet)


if __name__ == "__main__":
    main()
