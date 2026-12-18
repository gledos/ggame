# /// script
# requires-python = ">=3.12"
# dependencies = ["zensical==0.1.5"]
# ///
"""生成 docs/css/external_link_icon.css：正文链接旁的小图标。

图标取自 Zensical 自带的图标库（Simple Icons、Material Design Icons、Lucide），
本站自己画的图标放在 overrides/.icons/custom/。
以 SVG 遮罩显示，颜色跟随链接文字。改了下面的表以后运行：

    uv run scripts/link_icons.py

- SITES：常见网站。图标显示在链接文字前面，这些链接不再加外链箭头。
- FILES：按扩展名标出文件类型（文档、图片、视频、PDF），图标显示在链接后面。
- 其它站外链接在后面加一个上标位置的外链箭头。

同时更新 docs/mkdocs/外部链接符号.md 里两个标记之间的演示表。
"""
import re
from pathlib import Path
from urllib.parse import quote

import zensical_ui

ROOT = Path(__file__).resolve().parents[1]
ICONS = Path(zensical_ui.__file__).parent / "templates" / ".icons"
OUT = ROOT / "docs" / "css" / "external_link_icon.css"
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
    ("X（Twitter）", "simple/x", ["x.com", "twitter.com"]),
    ("新浪微博", "simple/sinaweibo", ["weibo.com", "weibo.cn"]),
    ("知乎", "simple/zhihu", ["zhihu.com"]),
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
    ("App Store", "simple/appstore", ["apps.apple.com"]),
    ("Google Play", "simple/googleplay", ["play.google.com"]),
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
ARCHIVES = {"simple/internetarchive", "material/archive-outline"}
OWN = ["ggame.gledos.science", "127.0.0.1", "localhost", "raw.githubusercontent.com/gledos/ggame"]

# 不加图标的链接：灯箱里的图片、标题锚点、脚注回链、致谢页的卡片
SKIP = ":not(.glightbox):not(.headerlink):not(.footnote-backref):not(.credits a)"


CUSTOM = ROOT / "overrides" / ".icons"  # 本站自己画的图标


def data_uri(name: str) -> str:
    base = CUSTOM if name.startswith("custom/") else ICONS
    svg = (base / f"{name}.svg").read_text(encoding="utf-8").strip()
    return 'url("data:image/svg+xml,' + quote(svg, safe=" =:/;,'") + '")'


def site_selectors(domains):
    """域名本身和它的子域名（如 zh.wikipedia.org、www.bilibili.com）。"""
    out = []
    for d in domains:
        out += [f'[href^="https://{d}"]', f'[href^="http://{d}"]', f'[href*=".{d}/"]', f'[href$=".{d}"]']
    return ",".join(out)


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

    def var(icon):
        vars_.setdefault(icon, f"--link-icon-{icon.replace('/', '-')}")
        return f"var({vars_[icon]})"

    own = ",".join(f'[href^="https://{d}"],[href^="http://{d}"]' for d in OWN)
    files = {label: ",".join(f'[href$="{e}" i]' for e in exts) for label, _, exts in FILES}
    css = []

    # 三组规则的优先级相同（站内排除写在 :where() 里不计优先级），后写的覆盖先写的。
    # 1. 站外链接：后面加外链箭头
    # 箭头像脚注编号一样放在上标位置
    css += ["/* 站外链接：后面加外链箭头，位置和脚注编号一样高 */",
            f'article a[href^="http"]:where(:not({own})){SKIP}::after {{\n{ICON.replace("var(--icon)", var(EXTERNAL))}'
            '\n    content: "" / "（外部链接）";\n    margin-left: .05em;\n    width: .62em;\n    height: .62em;\n    vertical-align: .5em;\n}', ""]

    # 2. 常见网站：图标放在链接前面，后面不加箭头
    css.append("/* 常见网站：图标放在链接前面，后面不加箭头 */")
    any_site = []
    # 存档网站写在最后：存档链接里含有原网址（如 web.archive.org/web/…/www.gov.cn/…），要显示存档网站的图标
    for label, icon, domains in sorted(SITES, key=lambda t: t[1] in ARCHIVES):
        sel = f"article a:is({site_selectors(domains)}){SKIP}"
        any_site.append(site_selectors(domains))
        css.append(f"/* {label} */\n{sel}::before {{ --icon: {var(icon)}; }}")
    site = f"article a:is({','.join(any_site)}){SKIP}"
    css += [f"{site}::before {{\n{ICON}\n    margin-right: .2em;\n}}", f"{site}::after {{ content: none; }}", ""]

    # 3. 文件：链接后面标出类型（写在网站规则后面，链到文件时覆盖上面的 content: none）
    css.append("/* 文件：链接后面标出类型，站内文件也加 */")
    for label, icon, _ in FILES:
        css.append(f'/* {label} */\narticle a:is({files[label]}){SKIP}::after {{\n{ICON.replace("var(--icon)", var(icon))}'
                   f'\n    content: "" / "（{label}）";\n    margin-left: .15em;\n}}')
    css.append("")

    head = ["/* 由 scripts/link_icons.py 生成，不要手改：改脚本里的表，再运行 uv run scripts/link_icons.py。 */",
            "/* 图标来自 Zensical 自带的图标库（Simple Icons、Material Design Icons、Lucide），以遮罩显示，颜色跟随链接文字。 */",
            "", ":root {"] + [f"    {v}: {data_uri(i)};" for i, v in vars_.items()] + ["}", ""]
    OUT.write_text("\n".join(head + css), encoding="utf-8")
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
