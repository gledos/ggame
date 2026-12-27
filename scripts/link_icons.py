# /// script
# requires-python = ">=3.12"
# dependencies = ["zensical==0.1.8"]
# ///
"""生成 docs/css/external_link_icon.css：正文链接旁的小图标。

图标取自 Zensical 自带的图标库（Simple Icons、Material Design Icons、Lucide），
本站自己画的图标放在 overrides/.icons/custom/。
以 SVG 遮罩显示，颜色跟随链接文字。图标各存一个文件 docs/css/icons/*.svg，浏览器只下载页面里用到的；
最常用的几个（INLINE）直接嵌在 CSS 里，不另外请求。改了下面的表以后运行：

    uv run scripts/link_icons.py

- SITES：常见网站。图标显示在链接文字前面，这些链接不再加外链箭头。
- FILES：按扩展名标出文件类型（文档、图片、视频、PDF），图标显示在链接后面。
- 其它站外链接在后面加一个上标位置的外链箭头。

同时更新 docs/mkdocs/外部链接符号.md 里两个标记之间的演示表。

样式里不比对网址：几百个 [href*=…] 要对每个链接逐个试，链接多的页面样式计算要多花几倍时间。
哪个链接显示哪个图标由下面的 marks() 在构建时按同一张表算好，scripts/link_marks.py 写成链接的 class，样式只认 class。
"""
import re
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "css" / "external_link_icon.css"
FILES_DIR = OUT.parent / "icons"  # 只放这个脚本生成的图标，每次重新生成
DEMO = ROOT / "docs" / "mkdocs" / "外部链接符号.md"

# 网站：(说明, 图标, 网址开头的域名)；子域名也算，例如 zh.wikipedia.org 归 wikipedia.org
SITES = [
    ("Internet Archive / Wayback Machine", "simple/internetarchive", ["web.archive.org", "archive.org"]),
    ("archive.today", "material/archive-outline", ["archive.is", "archive.ph", "archive.today", "archive.md", "archive.vn", "archive.fo", "archive.li",
                                                    "archiveiya74codqgiixo33q62qlrqtkgmcitqx5u2oeqnmn5bpcbiyd.onion"]),
    ("维基百科", "simple/wikipedia", ["wikipedia.org"]),
    ("维基文库", "simple/wikisource", ["wikisource.org"]),
    ("维基共享资源", "simple/wikimediacommons", ["commons.wikimedia.org"]),
    ("哔哩哔哩", "simple/bilibili", ["bilibili.com", "b23.tv"]),
    ("YouTube", "simple/youtube", ["youtube.com", "youtu.be"]),
    ("YouTube Music", "simple/youtubemusic", ["music.youtube.com"]),
    ("Spotify", "simple/spotify", ["spotify.com"]),
    ("X", "simple/x", ["x.com"]),
    ("Twitter（改名为 X 之前的推文用 twitter.com 网址）", "material/twitter", ["twitter.com", "t.co"]),
    ("新浪微博", "simple/sinaweibo", ["weibo.com", "weibo.cn"]),
    ("知乎", "simple/zhihu", ["zhihu.com"]),
    ("QQ / 腾讯", "simple/qq", ["qq.com"]),
    ("微信公众号", "simple/wechat", ["mp.weixin.qq.com"]),
    ("百度", "simple/baidu", ["baidu.com"]),
    ("V2EX", "simple/v2ex", ["v2ex.com"]),
    ("GitHub", "simple/github", ["github.com"]),
    ("Telegram", "simple/telegram", ["t.me", "telegram.me"]),
    ("Steam", "simple/steam", ["store.steampowered.com", "steamcommunity.com"]),
    ("Reddit", "simple/reddit", ["reddit.com"]),
    ("GreatFire", "material/wall-fire", ["greatfire.org"]),
    ("中国政府网站", "custom/gov-emblem", ["gov.cn"]),
    ("豆瓣", "simple/douban", ["douban.com"]),
    ("niconico", "simple/niconico", ["nicovideo.jp", "nico.ms"]),
    ("pixiv", "simple/pixiv", ["pixiv.net"]),
    ("小红书", "simple/xiaohongshu", ["xiaohongshu.com", "xhslink.com"]),
    ("抖音 / TikTok", "simple/tiktok", ["douyin.com", "tiktok.com"]),
    ("爱发电", "simple/afdian", ["afdian.com", "afdian.net"]),
    ("淘宝", "simple/taobao", ["taobao.com"]),
    ("Facebook", "simple/facebook", ["facebook.com"]),
    ("Instagram", "simple/instagram", ["instagram.com"]),
    ("Twitch", "simple/twitch", ["twitch.tv"]),
    ("Fandom", "simple/fandom", ["fandom.com"]),
    ("SteamDB", "simple/steamdb", ["steamdb.info"]),
    ("Epic Games", "simple/epicgames", ["epicgames.com"]),
    ("PlayStation", "simple/playstation", ["playstation.com"]),
    ("GOG", "simple/gogdotcom", ["gog.com"]),
    ("itch.io", "simple/itchdotio", ["itch.io"]),
    ("Apple", "simple/apple", ["apple.com"]),
    ("App Store", "simple/appstore", ["apps.apple.com"]),
    ("Apple Music", "simple/applemusic", ["music.apple.com"]),
    ("Google", "simple/google", ["google.com"]),
    ("Google Play", "simple/googleplay", ["play.google.com"]),
    ("网易", "custom/site-netease", ["163.com"]),
    ("网易云音乐", "simple/neteasecloudmusic", ["music.163.com"]),
    ("新浪", "custom/site-sina", ["sina.com.cn", "sina.cn", "sina.com"]),
    ("搜狐", "custom/site-sohu", ["sohu.com"]),
    ("BBC", "custom/site-bbc", ["bbc.com", "bbc.co.uk"]),
    ("澎湃新闻", "custom/site-thepaper", ["thepaper.cn"]),
    ("中国数字时代", "custom/site-cdt", ["chinadigitaltimes.net"]),
    ("观察者网", "custom/site-guancha", ["guancha.cn"]),
    ("环球网", "custom/site-huanqiu", ["huanqiu.com"]),
    ("人民网", "custom/site-people", ["people.com.cn"]),
    ("新华网", "custom/site-xinhua", ["xinhuanet.com", "news.cn"]),
    ("中国青年网", "custom/site-youth", ["youth.cn"]),
    ("自由亚洲电台", "custom/site-rfa", ["rfa.org"]),
    ("IT之家", "custom/site-ithome", ["ithome.com"]),
    ("Bangumi 番组计划", "custom/site-bangumi", ["bgm.tv", "bangumi.tv", "chii.in"]),
    ("TapTap", "custom/site-taptap", ["taptap.cn", "taptap.com", "taptap.io"]),
    ("NGA", "custom/site-nga", ["nga.cn", "ngabbs.com", "nga.178.com"]),
    ("其乐", "custom/site-keylol", ["keylol.com"]),
    ("巴哈姆特", "custom/site-bahamut", ["gamer.com.tw", "bahamut.com.tw"]),
    ("萌娘百科", "custom/site-moegirl", ["moegirl.org.cn", "moegirl.org"]),
    ("SteamGridDB", "custom/site-steamgriddb", ["steamgriddb.com"]),
    ("PTT", "lucide/square-terminal", ["ptt.cc"]),
    ("Arquivo.pt", "custom/site-arquivo", ["arquivo.pt"]),
    ("Ghostarchive", "material/archive-outline", ["ghostarchive.org"]),
    ("纽约时报", "simple/newyorktimes", ["nytimes.com"]),
    ("TechCrunch", "simple/techcrunch", ["techcrunch.com"]),
    ("Nexon", "simple/nexon", ["nexon.com"]),
    ("米哈游", "simple/mihoyo", ["mihoyo.com", "miyoushe.com", "hoyoverse.com"]),
    ("4chan", "simple/4chan", ["4chan.org", "4channel.org"]),
    ("联合国", "simple/unitednations", ["un.org"]),
    ("Material Design", "simple/materialdesign", ["material.io"]),
    ("DOI", "simple/doi", ["doi.org"]),
    ("Creative Commons", "simple/creativecommons", ["creativecommons.org"]),
]

# 文件类型：(说明, 图标, 扩展名)
FILES = [
    ("文档", "material/file-document-outline", [".doc", ".docx", ".docs", ".odt"]),
    ("图片", "material/image-outline", [".png", ".jpg", ".jpeg", ".webp", ".jxl", ".avif", ".gif", ".svg"]),
    ("视频", "material/video-outline", [".mp4", ".webm", ".flv"]),
    ("PDF", "material/file-pdf-box", [".pdf"]),
]

EXTERNAL = "lucide/arrow-up-right"
# 直接嵌在 CSS 里的图标：外链箭头、两种存档图标，以及用得最多的 4 个网站（2026-12 统计，各占 14%～20% 的页面）。
# 名单过时了也不会出错，只是多几次小请求。
INLINE = {EXTERNAL, "simple/internetarchive", "material/archive-outline",
          "custom/gov-emblem", "simple/wikipedia", "material/twitter", "simple/zhihu"}
ARCHIVES = {"simple/internetarchive", "material/archive-outline", "custom/site-arquivo"}
OWN = {"ggame.gledos.science", "127.0.0.1", "localhost"}

# 不加图标的链接：灯箱里的图片、标题锚点、脚注回链、致谢页的卡片
# 正文，和脚注的悬浮预览（主题把它放在 <body> 末尾，不在 article 里）。div:where(…) 的优先级和 article 一样
IN = ":is(article,div:where(.md-tooltip2))"
SKIP = ":not(.glightbox):not(.headerlink):not(.footnote-backref):not(.credits a)"


CUSTOM = ROOT / "overrides" / ".icons"  # 本站自己画的图标


def read_icon(name: str) -> str:
    if name.startswith("custom/"):
        base = CUSTOM
    else:
        import zensical_ui  # 只有生成样式时要用；link_marks.py 引用这个文件时没有装
        base = Path(zensical_ui.__file__).parent / "templates" / ".icons"
    return (base / f"{name}.svg").read_text(encoding="utf-8").strip()


def data_uri(name: str) -> str:
    svg = read_icon(name)
    return 'url("data:image/svg+xml,' + quote(svg, safe=" =:/;,'") + '")'


def slug(icon: str) -> str:
    """图标名 → class 里用的短名，如 simple/bilibili、custom/site-bbc → bilibili、bbc。"""
    return icon.split("/")[1].removeprefix("site-")


# 从完整域名逐级查找，优先使用子域名的图标（如 mp.weixin.qq.com 优先于 qq.com）。
BY_HOST = {domain: icon for _, icon, domains in SITES for domain in domains}


def site_icon(host):
    while host:
        if host in BY_HOST:
            return BY_HOST[host]
        host = host.partition(".")[2]
    return None


def parse_url(url):
    try:
        return urlsplit(url)
    except ValueError:
        return None


def archived_icon(url):
    # 旧快照有的省略协议，有的重复了协议。只取原网址的主机名。
    source = re.search(r"/(?:https?://)+([^/]+)", url.path)
    if source:
        original = parse_url("//" + source[1])
        host = original.hostname if original else None
        # 早期条目也存过 Google 网页快照，原网址在 q=cache: 参数里。
        if host == "webcache.googleusercontent.com":
            cached = re.search(r"(?:^|&)q=cache:(?:[^:&]*:)?(https?://[^&]+)", url.query)
            if cached:
                original = parse_url(cached[1])
                host = original.hostname if original else None
        return site_icon(host)
    for part in url.path.split("/"):
        if "." in part:
            icon = site_icon(part.lower())
            if icon:
                return icon
    return None


def marks(href: str) -> list[str]:
    """这个网址的链接该带哪些 class（没有图标就是空的）。

    gg-ext          其它站外链接：后面加外链箭头
    gg-site gg-s-*  常见网站：前面加图标
    gg-o-*          存档链接里的原网站：存档图标后面再加一个图标
    gg-one          存档网站自己的页面，只有一个图标的位置
    gg-f-*          文件类型：后面加图标
    """
    out = []
    if href.startswith("http"):
        url = parse_url(href)
        host = url.hostname if url else None
        site = site_icon(host)
        if site:
            out += ["gg-site", f"gg-s-{slug(site)}"]
        elif host not in OWN and not (host == "raw.githubusercontent.com" and
                                     url.path.startswith("/gledos/ggame/")):
            out.append("gg-ext")
        if site in ARCHIVES:
            inner = archived_icon(url)
            if inner and inner not in ARCHIVES:
                out.append(f"gg-o-{slug(inner)}")
            elif not url.path or host not in BY_HOST:
                out.append("gg-one")
    lower = href.lower()
    for _, icon, exts in FILES:
        if lower.endswith(tuple(exts)):
            out.append(f"gg-f-{slug(icon)}")
    return out


ICON = """    content: "";
    display: inline-block;
    width: .9em;
    height: .9em;
    vertical-align: -.1em;
    background-color: currentColor;
    opacity: .7;
    -webkit-mask: var(--icon) center / contain no-repeat;
    mask: var(--icon) center / contain no-repeat;"""


def main():
    vars_ = {}
    files_ = set()

    def var(icon):
        if icon not in INLINE:
            files_.add(icon)
            return f'url("icons/{icon.replace("/", "-")}.svg")'
        vars_.setdefault(icon, f"--link-icon-{icon.replace('/', '-')}")
        return f"var({vars_[icon]})"

    slugs = {}
    for _, icon, _ in SITES + FILES:
        if slugs.setdefault(slug(icon), icon) != icon:
            raise SystemExit(f"{icon} 和 {slugs[slug(icon)]} 的短名相同，class 会混在一起，给其中一个图标换个文件名")
    css = []
    # 只关闭外链装饰，保留链接指向的文件类型提示。
    external_icon = ICON.replace("display: inline-block", "display: var(--gg-external-display, inline-block)")

    # 三组规则的优先级相同，后写的覆盖先写的。
    # 1. 站外链接：后面加外链箭头
    # 箭头像脚注编号一样放在上标位置
    css += ["/* 站外链接：后面加外链箭头，位置和脚注编号一样高 */",
            f'{IN} a.gg-ext{SKIP}::after,\n{IN} a.gg-site{SKIP}::after {{\n{external_icon.replace("var(--icon)", var(EXTERNAL))}'
            '\n    content: "" / "（外部链接）";\n    margin-left: .05em;\n    width: .62em;\n    height: .62em;\n    vertical-align: .5em;\n}', ""]

    # 2. 常见网站：图标放在链接前面，后面不加箭头
    css.append("/* 常见网站：图标放在链接前面，后面不加箭头 */")
    # 几个网站可以共用一个图标（archive.today、Ghostarchive），规则只写一次
    sites = list({icon: label for label, icon, _ in SITES}.items())
    for icon, label in sites:
        css.append(f"/* {label} */\n{IN} a.gg-s-{slug(icon)}{SKIP}::before {{ --icon: {var(icon)}; }}")
    site = f"{IN} a.gg-site{SKIP}"
    css += [f"{site}::before {{\n{external_icon}\n    margin-right: .2em;\n}}", f"{site}::after {{ content: none; }}", ""]

    # 2b. 存档链接里的原网址也是常见网站时（如 web.archive.org/web/…/https://www.bilibili.com/…）：
    #     存档网站的图标后面再加原网站的图标，两个图标画在同一个 ::before 里（两层遮罩并排）。
    #     gg-o-* 记下第二个图标（--icon2），再由存档网站的规则画出来。
    css.append("/* 存档链接：存档网站的图标后面加上原网站的图标 */")
    for icon, _ in sites:
        if icon not in ARCHIVES:
            css.append(f"{IN} a.gg-o-{slug(icon)}::before {{ --icon2: {var(icon)}; --icon2-width: 1.05em; }}")
    for icon, label in sites:
        if icon not in ARCHIVES:
            continue
        layers = f"{var(icon)} left center / .9em .9em no-repeat, var(--icon2, linear-gradient(transparent, transparent)) right center / .9em .9em no-repeat"
        css.append(f"/* {label} */\n{IN} a.gg-s-{slug(icon)}:where(:not(.gg-one)){SKIP}::before {{\n    width: calc(.9em + var(--icon2-width, 0em));\n    -webkit-mask: {layers};\n    mask: {layers};\n}}")
    css.append("")

    # 3. 文件：链接后面标出类型（写在网站规则后面，链到文件时覆盖上面的 content: none）
    css.append("/* 文件：链接后面标出类型，站内文件也加 */")
    for label, icon, _ in FILES:
        css.append(f'/* {label} */\n{IN} a.gg-f-{slug(icon)}{SKIP}::after {{\n    --icon: {var(icon)};\n{ICON}'
                   f'\n    content: "" / "（{label}）";\n    margin-left: .15em;\n}}')
    css.append("")

    # 登录限制只标在明确指定的原文链接上。关闭外链装饰时仍保留访问条件。
    lock = f"{var('material/lock-outline')} right center / .86em .86em no-repeat"
    arrow = f"{var(EXTERNAL)} left center / .66em .66em no-repeat"
    gated = f'{IN} a.login-required[href^="http"]{SKIP}::after'
    css += ["/* 需登录：文字后依次显示外链箭头、锁 */",
            f'{gated} {{',
            '    content: "" / "（需登录）";',
            '    display: inline-block;',
            '    width: 1.56em;',
            '    height: .9em;',
            '    margin-left: .05em;',
            '    vertical-align: .28em;',
            '    background-color: currentColor;',
            f'    -webkit-mask: {arrow}, {lock};',
            f'    mask: {arrow}, {lock};',
            '}',
            f'[data-gg-hide-icons] {gated} {{',
            '    width: .9em;',
            f'    -webkit-mask: {lock};',
            f'    mask: {lock};',
            '}', ""]

    # 图标还没下载完：js/link-icons.js 加上 gg-icon-wait，原位先显示模糊的圆点；到了换成 gg-icon-in，由模糊变清晰。
    dot = "radial-gradient(closest-side, rgb(0 0 0 / .45), rgb(0 0 0 / .3) 40%, transparent)"
    css += ["/* 图标还在下载：先显示模糊的圆点，到了再变清晰（js/link-icons.js） */",
            f"article a.gg-icon-wait::before, article a.gg-icon-wait::after {{ --icon: {dot} !important; }}",
            f'{IN} a.gg-icon-wait:is([href*="/http"],[href*="archive"])::before {{ --icon2: {dot} !important; }}',
            "article a.gg-icon-in::before, article a.gg-icon-in::after { animation: gg-icon-in .2s ease-out; }",
            "@keyframes gg-icon-in { from { filter: blur(.25em); opacity: .3; } }", ""]

    head = ["/* 由 scripts/link_icons.py 生成，不要手改：改脚本里的表，再运行 uv run scripts/link_icons.py。 */",
            "/* 图标来自 Zensical 自带的图标库（Simple Icons、Material Design Icons、Lucide），以遮罩显示，颜色跟随链接文字。 */",
            "", ":root {"] + [f"    {v}: {data_uri(i)};" for i, v in vars_.items()] + ["}", ""]
    OUT.write_text("\n".join(head + css), encoding="utf-8")
    FILES_DIR.mkdir(exist_ok=True)
    for old in FILES_DIR.glob("*.svg"):
        old.unlink()
    for icon in files_:
        (FILES_DIR / f"{icon.replace('/', '-')}.svg").write_text(read_icon(icon) + "\n", encoding="utf-8")
    write_demo()
    print(f"已生成 {OUT.relative_to(ROOT)}，并更新了 {DEMO.relative_to(ROOT)} 的演示表：{len(SITES)} 个网站、{len(FILES)} 种文件类型。")


def write_demo():
    """把 SITES、FILES 写成「外部链接符号」页里的演示表。"""
    rows = ["| 网站 | 匹配的域名（含子域名） |", "| ---- | ---------------------- |"]
    for label, _, domains in SITES:
        rows.append(f"| [{label}](https://{domains[0]}/) | {'、'.join(f'`{d}`' for d in domains)} |")
    rows += ["", "| 文件类型 | 匹配的扩展名 |", "| -------- | ------------ |"]
    for label, _, exts in FILES:
        rows.append(f"| [{label}](https://example.example/demo{exts[0]}) | {'、'.join(f'`{e}`' for e in exts)} |")
    block = "\n".join(["<!-- link-icons:start 由 scripts/link_icons.py 生成，不要手改 -->", "", *rows, "", "<!-- link-icons:end -->"])
    text = DEMO.read_text(encoding="utf-8")
    new, n = re.subn(r"<!-- link-icons:start.*?<!-- link-icons:end -->", lambda m: block, text, flags=re.S)
    if n != 1:
        raise SystemExit(f"{DEMO.relative_to(ROOT)} 里没有找到 link-icons:start / link-icons:end 标记")
    DEMO.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
