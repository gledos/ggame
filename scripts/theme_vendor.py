"""保留 Zensical 生成的图片链接，只移除主题注册 GLightbox 的步骤。

主题在首次加载和即时导航时都会执行这一步。升级后若入口变化，先核对新 bundle。
改写后更换文件名中的哈希，避免浏览器继续使用缓存的旧脚本。
"""

import hashlib
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
LIGHTBOX = '...[L(".glightbox",e)].filter(a=>a.length>0).map(a=>ic(a)),'


def main() -> None:
    bundles = list((SITE / "assets" / "javascripts").glob("bundle.*.min.js"))
    if len(bundles) != 1:
        raise SystemExit(f"应该只有一个主题脚本 bundle.*.min.js，找到 {len(bundles)} 个")
    bundle = bundles[0]
    text = bundle.read_text(encoding="utf-8")
    if text.count(LIGHTBOX) != 1 or text.count('".glightbox"') != 1:
        raise SystemExit("主题的 GLightbox 入口已变化，请核对 scripts/theme_vendor.py")
    text = text.replace(LIGHTBOX, "")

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
    print(f"theme_vendor：停用主题灯箱，{pages} 页")


if __name__ == "__main__":
    main()
