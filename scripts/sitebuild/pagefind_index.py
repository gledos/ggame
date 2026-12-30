"""运行 Pagefind，读 pagefind.yml，生成 site/pagefind/（extended 版带中文分词）。

Pagefind 从磁盘读网页，所以先保存。之后的步骤怎么改网页都不影响搜索摘要，
只给浏览器看的按钮、标签因此都放在它后面加。
"""
import subprocess
import sys

from .site import ROOT, BuildError

AFTER = ("social_cards", "mark_pagefind_body")  # 前者把信息框横幅的占位符换成真正的名称


def run(site):
    site.save()
    if subprocess.run([sys.executable, "-m", "pagefind", "--site", str(site.root)], cwd=ROOT).returncode:
        raise BuildError("Pagefind 运行失败，见上面的报错")
    return "索引写到 site/pagefind/"
