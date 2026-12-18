# /// script
# requires-python = ">=3.12"
# dependencies = ["zensical==0.1.5"]
# ///
"""生成 docs/css/external_link_icon.css：正文链接旁的小图标。

图标取自 Zensical 自带的图标库（Simple Icons、Material Design Icons、Lucide），
以 SVG 遮罩显示，颜色跟随链接文字。改了下面的表以后运行：

    uv run scripts/link_icons.py

- SITES：常见网站。图标显示在链接文字前面，这些链接不再加外链箭头。
- FILES：按扩展名标出文件类型（文档、图片、视频、PDF），图标显示在链接后面。
- 其它站外链接在后面加一个外链箭头。
"""
from pathlib import Path
from urllib.parse import quote

import zensical_ui

ROOT = Path(__file__).resolve().parents[1]
ICONS = Path(zensical_ui.__file__).parent / "templates" / ".icons"
OUT = ROOT / "docs" / "css" / "external_link_icon.css"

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
]

# 文件类型：(说明, 图标, 扩展名)
FILES = [
    ("文档", "material/file-document-outline", [".doc", ".docx", ".docs", ".odt"]),
    ("图片", "material/image-outline", [".png", ".jpg", ".jpeg", ".webp", ".jxl", ".avif", ".gif", ".svg"]),
    ("视频", "material/video-outline", [".mp4", ".webm", ".flv"]),
    ("PDF", "material/file-pdf-box", [".pdf"]),
]

EXTERNAL = "lucide/arrow-up-right"
OWN = ["ggame.gledos.science", "127.0.0.1", "localhost", "raw.githubusercontent.com/gledos/ggame"]

# 不加图标的链接：灯箱里的图片、标题锚点、脚注回链、致谢页的卡片
SKIP = ":not(.glightbox):not(.headerlink):not(.footnote-backref):not(.credits a)"


def data_uri(name: str) -> str:
    svg = (ICONS / f"{name}.svg").read_text(encoding="utf-8").strip()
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
    css += ["/* 站外链接：后面加外链箭头 */",
            f'article a[href^="http"]:where(:not({own})){SKIP}::after {{\n{ICON.replace("var(--icon)", var(EXTERNAL))}'
            '\n    content: "" / "（外部链接）";\n    margin-left: .1em;\n    width: .75em;\n    height: .75em;\n}', ""]

    # 2. 常见网站：图标放在链接前面，后面不加箭头
    css.append("/* 常见网站：图标放在链接前面，后面不加箭头 */")
    any_site = []
    for label, icon, domains in SITES:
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
    print(f"已生成 {OUT.relative_to(ROOT)}：{len(SITES)} 个网站、{len(FILES)} 种文件类型。")


if __name__ == "__main__":
    main()
