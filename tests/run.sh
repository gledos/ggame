#!/bin/sh
# 运行测试，按需要的条件分四组：
#   tests/run.sh unit      不用先构建，几秒跑完（要有 Node）
#   tests/run.sh site      要先运行 ./build-preview.sh
#   tests/run.sh browser   要先构建，并装有 Chrome；只访问本机预览
#   tests/run.sh archive   存档脚本的测试，不用先构建，不联网，约半分钟
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/extensions:$PWD/scripts" PYTHONDONTWRITEBYTECODE=1
case "${1:-}" in
unit)
    node --test tests/unit/*.mjs
    uv run --isolated --python 3.12 --with-requirements requirements.txt python -m unittest discover -s tests/unit
    ;;
site)
    uv run --isolated --python 3.12 --with-requirements requirements.txt python -m unittest discover -s tests/site
    ;;
browser)
    for file in tests/browser/test_*.py; do
        uv run --no-project --python 3.12 --with playwright --with pyyaml python "$file"
    done
    ;;
archive)
    # 每个文件写明了自己的依赖，各开一个环境，三个一起跑；没通过的才打印输出
    # 用户目录换成空的，免得读到、改到本机真实的存档记录
    UV_CACHE_DIR=$(uv cache dir) UV_PYTHON_INSTALL_DIR=$(uv python dir)
    export UV_CACHE_DIR UV_PYTHON_INSTALL_DIR
    home=$(mktemp -d)
    trap 'rm -rf "$home"' EXIT
    printf '%s\n' scripts/archive/test_*.py | HOME="$home" xargs -P 3 -n 1 sh -c '
        if said=$(uv run -q --python 3.12 "$0" 2>&1); then echo "通过 $0"; else printf "没通过 %s\n%s\n" "$0" "$said"; exit 1; fi'
    ;;
*)
    sed -n '2,6s/^# *//p' "$0" >&2
    exit 2
    ;;
esac
