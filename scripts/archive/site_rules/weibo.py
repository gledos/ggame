"""微博。"""

from __future__ import annotations

from site_rules.base import Site, without_query


def drop_link_cards(status: dict, known: set[str]) -> None:
    """去掉微博里 parsehub 不认识的附加卡片（例如网页链接），否则整条解析失败。"""
    for item in (status, status.get("retweeted_status") or {}):
        if item.get("page_info") and item["page_info"].get("object_type") not in known:
            del item["page_info"]


def weibo_text(status: dict) -> str:
    """微博原文和转发的原微博。parsehub 会改写话题标签，也不带转发的文字，所以用原始数据。"""
    text = status.get("text_raw") or ""
    if source := status.get("retweeted_status"):
        text += f"\n\n转发 {(source.get('user') or {}).get('screen_name', '')}：\n{source.get('text_raw') or ''}"
    return text.strip()


def weibo_desktop(status: dict) -> str:
    """微博电脑版网址：手机版 m.weibo.cn 没有 Telegram 预览。"""
    user, number = (status.get("user") or {}).get("idstr"), status.get("mblogid")
    return f"https://weibo.com/{user}/{number}" if user and number else ""


def refine(post, url: str, raw: dict) -> None:
    post.text = weibo_text(raw) or post.text
    post.preview = weibo_desktop(raw)


SITES = [Site("微博", ("weibo.com", "weibo.cn"), public_url=without_query, refine=refine,
              profile="https://weibo.com/n/{}", handle=r"[\w-]+")]  # 昵称可以有汉字
