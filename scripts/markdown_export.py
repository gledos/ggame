"""Remove decorative icons so card labels survive Markdown conversion."""
import re

ICON = re.compile(r'<span\b[^>]*\bclass="twemoji"[^>]*>\s*<svg\b.*?</svg>\s*</span>', re.S)

# 板块首页条目清单的排序、筛选和「显示更多」按钮（extensions/category_listing.py），在 Markdown 里没有用
LISTING_TOOLS = re.compile(r'<div class="gg-listing__tools">.*?(?=<div class="gg-listing__list")|<button\b[^>]*data-gg-listing-more.*?</button>', re.S)

def preprocess(html, output):
    return LISTING_TOOLS.sub("", ICON.sub("", html))
