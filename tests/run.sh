#!/bin/sh
# 运行测试，按需要的条件分三组：
#   tests/run.sh unit      不用先构建，几秒跑完（要有 Node）
#   tests/run.sh site      要先运行 ./build-preview.sh
#   tests/run.sh browser   要先构建，并装有 Chrome；只访问本机预览
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/extensions:$PWD/scripts" PYTHONDONTWRITEBYTECODE=1
case "${1:-}" in
unit)
    node --test tests/unit/*.mjs
    uv run --isolated --python 3.12 --with-requirements requirements.txt python -m unittest discover -s tests/unit
    ;;
site)
    uv run --no-project --python 3.12 python -m unittest discover -s tests/site
    ;;
browser)
    for file in tests/browser/test_*.py; do
        uv run --no-project --python 3.12 --with playwright python "$file"
    done
    ;;
*)
    sed -n '2,5s/^# *//p' "$0" >&2
    exit 2
    ;;
esac
