#!/bin/sh
set -eu
cd "$(dirname "$0")"
# mkdocs.yml 按模块名加载 extensions/ 里的本地 Markdown 扩展
export PYTHONPATH="$PWD/extensions${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
uv run --isolated --python 3.12 --with-requirements requirements.txt zensical build --clean
python3 scripts/compact_llms_index.py
# 侧栏：拆出目录数据 site/nav/*.json，生成图标样式 site/css/nav-icons.css（要读 Zensical 的图标库）
uv run --isolated --python 3.12 --with-requirements requirements.txt python scripts/nav_data.py
python3 scripts/mark_pagefind_body.py
python3 scripts/image_attrs.py        # 正文图片：延迟加载，按 media/image-sizes.csv 补宽高
# 站内搜索：Pagefind 读 pagefind.yml，生成 site/pagefind/（extended 版带中文分词）
uv run --isolated --python 3.12 --with "pagefind[extended]==1.6.0" python -m pagefind
python3 scripts/pagefind_titles.py
uv run --isolated --python 3.12 --with-requirements requirements.txt python scripts/sitemap_lastmod.py
python3 scripts/homepage_canonical.py
python3 scripts/split_sitemap.py      # 完整版给搜索引擎（sitemap-full.xml），sitemap.xml 只留地址给主题用
python3 scripts/feed_fulltext.py
python3 scripts/contributors.py
python3 scripts/cloudflare_files.py   # Cloudflare 部署用的 _headers、_redirects、.assetsignore
