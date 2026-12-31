"""生成部署到 Cloudflare Workers 时用的文件，写进 site/。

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
- site/no-crawl.json：Worker 打包用的禁抓路径，与 robots.txt 共用来源。
- site/.assetsignore：不上传的文件（.DS_Store、检查域名用的 CNAME 和打包用的 no-crawl.json）。
"""

import json
from pathlib import PurePosixPath
from urllib.parse import quote

from .site import BuildError

HEADERS = """\
# 由 scripts/sitebuild/cloudflare_files.py 生成，不要手改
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


def run(site):
    (site.root / "_headers").write_text(HEADERS, encoding="utf-8")

    robots = site.root / "robots.txt"
    blocked = ["/" + page.path for page in site if page.no_crawl]
    (site.root / "no-crawl.json").write_text(json.dumps(blocked, ensure_ascii=False), encoding="utf-8")
    rules = [f"Disallow: {quote(PurePosixPath(path).with_suffix(ext).as_posix())}"
             for path in blocked for ext in (".html", ".md")]
    if rules:
        text = robots.read_text(encoding="utf-8")
        if text.count("User-agent: *\n") != 1:
            raise BuildError("robots.txt 缺少唯一的通用抓取规则")
        robots.write_text(text.replace("User-agent: *\n", "User-agent: *\n" + "\n".join(rules) + "\n"), encoding="utf-8")

    lines = ["# 由 scripts/sitebuild/cloudflare_files.py 生成，不要手改", "/ /index.html 200"]
    for page in site:
        path = PurePosixPath(page.path)
        if path.name != "index.html" or page.path == "index.html":
            continue
        encoded = quote(path.parent.as_posix())
        lines.append(f"/{encoded}/ /{encoded}/index.html 301")
        lines.append(f"/{encoded} /{encoded}/index.html 301")
    (site.root / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")

    (site.root / ".assetsignore").write_text(".DS_Store\nCNAME\nno-crawl.json\n", encoding="utf-8")
    return f"_headers、_redirects（{len(lines) - 1} 条）、.assetsignore"
