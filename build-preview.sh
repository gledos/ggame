#!/bin/sh
set -eu
cd "$(dirname "$0")"
# mkdocs.yml 按模块名加载 extensions/ 里的本地 Markdown 扩展
export PYTHONPATH="$PWD/extensions${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
uv run --isolated --python 3.12 --with-requirements requirements.txt zensical build --clean
python3 scripts/compact_llms_index.py
uv run --isolated --python 3.12 --with-requirements requirements.txt python scripts/sitemap_lastmod.py
python3 scripts/homepage_canonical.py
python3 scripts/feed_fulltext.py
python3 scripts/contributors.py
