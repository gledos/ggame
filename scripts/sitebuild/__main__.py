"""由 build-preview.sh 在锁定的环境里运行：python -m sitebuild [--drafts]"""
import argparse
import sys

from .pipeline import build, turn
from .site import BuildError

parser = argparse.ArgumentParser(prog="./build-preview.sh", description="把 docs/ 构建成 site/")
parser.add_argument("--drafts", action="store_true",
                    help="连 _ 开头的草稿和 docs/mkdocs/测试/ 下的测试页一起构建，只在本机预览时用")
drafts = parser.parse_args().drafts
try:
    with turn():
        build(drafts)
except (BuildError, TimeoutError) as error:
    sys.exit(f"构建失败。{error}")
