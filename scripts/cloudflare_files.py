"""生成部署到 Cloudflare Workers 静态资源时用的三个文件，写进 site/（构建最后运行）。

- site/_headers：缓存。带哈希的主题文件、Pagefind 索引分片一年不变（immutable）；
  自己写的 css/、js/ 由 asset_versions.py 在引用处加了 ?v=内容哈希，也缓存一年；HTML 和其它文件用 Cloudflare 默认值
  （max-age=0, must-revalidate，配合 ETag，没改过的页面只回 304）。
  workers.dev 测试地址加 noindex，免得被搜索引擎收录成重复站点。
  .md（每页的 Markdown 原文）和 .txt（llms.txt 等）补上 charset=utf-8：Cloudflare 按扩展名只给
  text/markdown、text/plain，不写编码，浏览器会按 Latin-1 之类猜，中文就成了乱码。
  .vtt（转录稿）和 .lrc（歌词）也按纯文本给，点开能直接看，不会变成下载。
- site/_redirects：wrangler.jsonc 关掉了 html_handling（否则 /xxx.html 会被重定向到 /xxx，
  和本站所有链接、canonical、站点地图都对不上），所以首页 / 要显式指到 index.html，
  文件夹地址（/game/）重定向到 /game/index.html，和以前在 GitHub Pages 上的行为一致。
- site/.assetsignore：不上传的文件（macOS 的 .DS_Store、只给 check_site.py 核对域名用的 CNAME）。
"""

from pathlib import Path
from urllib.parse import quote

SITE = Path(__file__).resolve().parent.parent / "site"

HEADERS = """\
# 由 scripts/cloudflare_files.py 生成，不要手改
/assets/javascripts/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/assets/stylesheets/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/pagefind/fragment/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/pagefind/index/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/pagefind/filter/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/css/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/js/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/*.md
  ! Content-Type
  Content-Type: text/markdown; charset=utf-8

/*.txt
  ! Content-Type
  Content-Type: text/plain; charset=utf-8

/*.vtt
  ! Content-Type
  Content-Type: text/plain; charset=utf-8

/*.lrc
  ! Content-Type
  Content-Type: text/plain; charset=utf-8

https://:worker.:subdomain.workers.dev/*
  X-Robots-Tag: noindex
"""


def main() -> None:
    (SITE / "_headers").write_text(HEADERS, encoding="utf-8")

    lines = ["# 由 scripts/cloudflare_files.py 生成，不要手改", "/ /index.html 200"]
    for index in sorted(SITE.rglob("index.html")):
        folder = index.parent.relative_to(SITE).as_posix()
        if folder == ".":
            continue
        encoded = quote(folder)
        lines.append(f"/{encoded}/ /{encoded}/index.html 301")
        lines.append(f"/{encoded} /{encoded}/index.html 301")
    (SITE / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")

    (SITE / ".assetsignore").write_text(".DS_Store\nCNAME\n", encoding="utf-8")
    print(f"cloudflare_files：_headers、_redirects（{len(lines) - 1} 条）、.assetsignore")


if __name__ == "__main__":
    main()
