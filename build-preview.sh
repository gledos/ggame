#!/bin/sh
# 把 docs/ 构建成 site/。步骤和先后见 scripts/sitebuild/pipeline.py。
# ./build-preview.sh --drafts：本机预览时连草稿和测试页一起构建；CI 和部署不加这个参数，草稿不会发布。
set -eu
cd "$(dirname "$0")"
# mkdocs.yml 按模块名加载 extensions/ 里的本地 Markdown 扩展
export PYTHONPATH="$PWD/extensions:$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
exec uv run --isolated --python 3.12 --with-requirements requirements.txt python -m sitebuild "$@"
