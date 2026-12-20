"""把站点地图拆成两份。

- site/sitemap-full.xml：完整版（带 lastmod），给搜索引擎，robots.txt 指向它。
- site/sitemap.xml：精简版，只有地址。Zensical 的 navigation.instant 在每位新访客打开第一页时
  都会下载这个固定文件名的 sitemap.xml，用来判断哪些链接走局部更新；它只用地址，
  完整版 gzip 后约 30 KB，比页面本身还大，精简后约 20 KB。精简版仍是合法的站点地图。

要在 sitemap_lastmod.py、homepage_canonical.py 改完站点地图之后运行。
"""

import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"


def main() -> None:
    full = SITE / "sitemap.xml"
    text = full.read_text(encoding="utf-8")
    locs = re.findall(r"<loc>[^<]+</loc>", text)
    if not locs:
        raise SystemExit("split_sitemap：site/sitemap.xml 里没有地址，构建可能失败了")
    # 标题索引仅用于导航，保留在主题的地址列表中。
    public = re.sub(r"<url>\s*<loc>https://[^/]+/catalog\.html</loc>.*?</url>\s*", "", text, flags=re.S)
    (SITE / "sitemap-full.xml").write_text(public, encoding="utf-8")
    slim = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url>{loc}</url>\n" for loc in locs)
            + "</urlset>\n")
    full.write_text(slim, encoding="utf-8")
    print(f"split_sitemap：{len(locs)} 个地址；完整版写到 sitemap-full.xml，sitemap.xml 只留地址")


if __name__ == "__main__":
    main()
