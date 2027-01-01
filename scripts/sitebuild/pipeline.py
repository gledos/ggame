"""构建的全部步骤和先后。

先由 Zensical 把 docs/ 渲染成 site/，同时在另一个线程里画分享图，再依次运行 STEPS。
每个步骤是一个模块：run(site) 改好产物，返回一句说明；和预期不符时抛出 BuildError，构建停止。
模块里的 AFTER 写明必须排在哪些步骤之后，check_order() 会核对，排错时立即报错，不会悄悄产出错的网页。
加步骤时在这里登记，并在模块开头说明它改什么、为什么放在这个位置。
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from pathlib import Path
import re
import subprocess
from time import perf_counter

from . import (a11y_markup, asset_versions, audio_embeds, cloudflare_files, compact_llms_index, contributors,
               feed_fulltext, image_attrs, image_layout, inlinks, link_marks, mark_pagefind_body, md3_native, nav_data,
               pagefind_index, pagefind_titles, reading_curtain, sitemap, social_cards, stable_styles, strip_comments, tags_page,
               theme_vendor, video_embeds)
from .site import ROOT, SITE, BuildError, Site, load_config

STEPS = (
    # 补全和修正 Zensical 的产物
    social_cards,         # 分享图写进网页
    compact_llms_index,   # 给 agent 的入口
    theme_vendor,         # 主题脚本的补丁
    tags_page,            # 标签页：筛选标签 + 分组列表
    a11y_markup,          # 读屏软件需要的标记
    nav_data,             # 侧栏目录数据和图标样式
    mark_pagefind_body,   # 标出要索引的正文
    image_attrs,          # 图片的延迟加载和宽高
    md3_native,           # MD3 说明页的对比副本
    stable_styles,        # 样式表的引入方式
    # 搜索索引。后面的步骤改动的文字不会进索引
    pagefind_index,
    pagefind_titles,
    # 站点地图和订阅
    sitemap,
    feed_fulltext,
    # 正文的最终排版
    contributors,         # 致谢页的参与者
    image_layout,         # 图片大小、占位和对照表
    video_embeds,
    audio_embeds,
    link_marks,           # 链接图标
    # 发布用的文件
    strip_comments,       # 压缩 CSS、JS
    asset_versions,       # css/、js/ 引用加 ?v=内容哈希
    reading_curtain,      # 排版和资源地址定稿后加密阅读黑幕
    inlinks,              # 本地正文入链报告
    cloudflare_files,     # _headers、_redirects、.assetsignore
)


def turn():
    """几个工作树同时构建会互相拖慢，全机最多两个一起跑，其余排队。"""
    try:
        from archive.machine_lock import machine_lock
    except ImportError:  # Windows 没有 fcntl
        return nullcontext()
    return machine_lock("site-build", slots=2)


def name(step) -> str:
    return step.__name__.rpartition(".")[2]


def check_order(steps=STEPS) -> None:
    done = set()
    for step in steps:
        missing = [other for other in getattr(step, "AFTER", ()) if other not in done]
        if missing:
            raise BuildError(f"{name(step)} 要排在 {'、'.join(missing)} 之后")
        done.add(name(step))


def run_steps(site: Site, steps=STEPS) -> None:
    check_order(steps)
    try:
        for step in steps:
            start = perf_counter()
            try:
                message = step.run(site)
            except BuildError as error:
                raise BuildError(f"{name(step)}：{error}") from error
            print(f"{name(step)}：{message}（{perf_counter() - start:.1f} 秒）", flush=True)
    finally:
        site.save()  # 失败时也写回，磁盘上就是出错时的网页，方便排查


def render(config: Path) -> None:
    if subprocess.run(["zensical", "build", "--clean", "-f", str(config)], cwd=ROOT).returncode:
        raise BuildError("Zensical 构建失败，见上面的报错")


def without_drafts_filter(text: str) -> str:
    """去掉 draft_docs 一节，草稿就会一起构建。"""
    text, count = re.subn(r"^draft_docs:.*\n(?: .*\n|\n)*", "", text, flags=re.M)
    if count != 1:
        raise BuildError("mkdocs.yml 里应该正好有一节 draft_docs")
    return text


def build(drafts: bool = False) -> None:
    check_order()
    config = ROOT / "mkdocs.yml"
    if drafts:  # Zensical 按配置文件的位置找 docs/，所以副本也放在根目录
        source, config = config, ROOT / ".mkdocs-drafts.yml"
        config.write_text(without_drafts_filter(source.read_text(encoding="utf-8")), encoding="utf-8")
    try:
        settings = load_config(config)
        with ThreadPoolExecutor(max_workers=1) as pool:
            cards = pool.submit(social_cards.prepare, settings)
            render(config)
            cards.result()
        run_steps(Site(SITE, settings))
    finally:
        if drafts:
            config.unlink(missing_ok=True)
