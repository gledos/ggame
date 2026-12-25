#!/bin/sh
set -eu
cd "$(dirname "$0")"
# mkdocs.yml 按模块名加载 extensions/ 里的本地 Markdown 扩展
export PYTHONPATH="$PWD/extensions${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
# ./build-preview.sh --drafts：本机预览时连 _ 开头的草稿和 docs/mkdocs/测试/ 下的测试页一起构建。
# 做法是复制一份去掉 draft_docs 的配置来构建；CI 和部署不加这个参数，草稿不会发布。
CONFIG=mkdocs.yml
if [ "${1:-}" = "--drafts" ]; then
    CONFIG=.mkdocs-drafts.yml
    awk '/^draft_docs:/ { skip = 1; next } skip && /^[^ ]/ { skip = 0 } !skip' mkdocs.yml > "$CONFIG"
    trap 'rm -f .mkdocs-drafts.yml' EXIT
fi
uv run --isolated --python 3.12 --with-requirements requirements.txt zensical build --clean -f "$CONFIG"
python3 scripts/compact_llms_index.py
python3 scripts/theme_vendor.py       # 图片灯箱改从 media.gledos.science 加载，不连公共 CDN
python3 scripts/tags_page.py          # 标签页：把 Zensical 的标签列表改写成筛选标签 + 分组列表
python3 scripts/a11y_markup.py        # 读屏软件需要的标记：图标、标题链接、脚注编号等
# 侧栏：拆出目录数据 site/nav/*.json，生成图标样式 site/css/nav-icons.css（要读 Zensical 的图标库）
uv run --isolated --python 3.12 --with-requirements requirements.txt python scripts/nav_data.py
python3 scripts/mark_pagefind_body.py
python3 scripts/image_attrs.py        # 正文图片：延迟加载，按 media/image-sizes.csv 补宽高
python3 scripts/md3_native.py         # MD3 说明页的对比窗口：去掉本站样式的副本 mkdocs/MD3-native.html
python3 scripts/stable_styles.py     # 避免即时导航重写样式表地址时闪出无样式页面
# 站内搜索：Pagefind 读 pagefind.yml，生成 site/pagefind/（extended 版带中文分词）
uv run --isolated --python 3.12 --with "pagefind[extended]==1.6.0" python -m pagefind
python3 scripts/pagefind_titles.py
uv run --isolated --python 3.12 --with-requirements requirements.txt python scripts/sitemap_lastmod.py
python3 scripts/homepage_canonical.py
python3 scripts/split_sitemap.py      # 完整版给搜索引擎（sitemap-full.xml），sitemap.xml 只留地址给主题用
python3 scripts/feed_fulltext.py
python3 scripts/contributors.py
python3 scripts/image_layout.py       # 正文图片的大小、占位和对照表；放在搜索索引和订阅之后，不影响它们的文字
python3 scripts/video_embeds.py       # .gg-video：封面、说明和「在 YouTube 打开」排成一张卡片；同样放在搜索索引和订阅之后
python3 scripts/audio_embeds.py       # .gg-audio：封面、控制条、章节和转录稿排成播放器；同样放在搜索索引和订阅之后
python3 scripts/link_marks.py         # 正文链接按网址标好图标（class）；放在所有往正文里加链接的步骤之后
# 发布的 CSS、JS 去掉注释和多余空白；源文件在 docs/css/、docs/js/，不受影响
uv run --isolated --python 3.12 --with "rjsmin==1.2.5" python scripts/strip_comments.py
python3 scripts/asset_versions.py     # 本站 css/、js/ 的引用加 ?v=内容哈希，换版本时不和旧缓存混用
python3 scripts/cloudflare_files.py   # Cloudflare 部署用的 _headers、_redirects、.assetsignore
