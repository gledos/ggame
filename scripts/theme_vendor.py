"""让主题从自己的域名加载图片灯箱 GLightbox，不连公共 CDN（构建后运行）。

主题脚本 bundle.*.js 里写死了 https://unpkg.com/glightbox@3/…：有图的页面一打开就会连 unpkg，
而且只写了大版本。这里换成 media.gledos.science/lib/ 下固定版本的同一份文件。
bundle 会被浏览器缓存一年，内容变了，文件名里的哈希也跟着换，再更新各页的引用。

升级 GLightbox：从 npm 下载新版本，上传到新的版本目录（../ggame-media/upload.py 的 --key），再改 VERSION。
升级 Zensical 后主题的写法变了，这里会让构建失败，按报错调整。
"""

import hashlib
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
VERSION = "3.3.1"
LIB = f"https://media.gledos.science/lib/glightbox@{VERSION}/"
OLD = "https://unpkg.com/glightbox@3/dist/"
FILES = {f"{OLD}js/glightbox.min.js": f"{LIB}glightbox.min.js",
         f"{OLD}css/glightbox.min.css": f"{LIB}glightbox.min.css"}


def main() -> None:
    bundles = list((SITE / "assets" / "javascripts").glob("bundle.*.min.js"))
    if len(bundles) != 1:
        raise SystemExit(f"应该只有一个主题脚本 bundle.*.min.js，找到 {len(bundles)} 个")
    bundle = bundles[0]
    text = bundle.read_text(encoding="utf-8")
    for old, new in FILES.items():
        if text.count(old) != 1:
            raise SystemExit(f"主题脚本里没有找到 {old}，检查 scripts/theme_vendor.py")
        text = text.replace(old, new)
    if "unpkg.com/glightbox" in text:
        raise SystemExit("主题脚本里还有别的 unpkg 灯箱地址，检查 scripts/theme_vendor.py")

    name = f"bundle.{hashlib.sha256(text.encode()).hexdigest()[:8]}.min.js"
    bundle.with_name(name).write_text(text, encoding="utf-8")
    pages = 0
    for page in SITE.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        if bundle.name in html:
            page.write_text(html.replace(bundle.name, name), encoding="utf-8")
            pages += 1
    if not pages:
        raise SystemExit(f"没有页面引用 {bundle.name}")
    bundle.unlink()
    print(f"theme_vendor：灯箱改用 {LIB}，{pages} 页")


if __name__ == "__main__":
    main()
