"""发到频道的文字里的 @用户名：链接到原网站的主页，免得 Telegram 链接到同名的别人。

各网站的主页网址和用户名写法在 site_rules/ 的 profile、handle；不知道主页的用等宽字体。
"""

from __future__ import annotations

import html
import re
from urllib.parse import quote

import site_rules

# 长度有上限，遇到很长的一串字母也不会变慢
DOMAIN = r"(?:[A-Za-z0-9-]{1,63}\.){1,8}[A-Za-z]{2,63}"
NAME = r"[A-Za-z0-9_]+(?:[.-][A-Za-z0-9_]+)*"


def pattern(handle: str) -> re.Pattern:
    """handle 是原网站用户名的正则，没有时为空。网址和邮箱排在前面，先整段认出来，里面的 @ 就不会当成用户名。"""
    return re.compile(rf"""
        https?://[!-~]+
      | (?<![A-Za-z0-9_@.-]){DOMAIN}/[!-~]*                   # 没写 https 的网址
      | [A-Za-z0-9_][A-Za-z0-9_.+%-]{{0,63}}@{DOMAIN}         # 邮箱
      | (?<![A-Za-z0-9_])@(?:                                 # 中文紧挨着 @ 时也要认得出
            (?P<user>{NAME})@(?P<server>{DOMAIN})             # Mastodon、Misskey 等
          | (?P<bluesky>(?:[A-Za-z0-9-]{{1,63}}\.)+bsky\.social)(?![A-Za-z0-9])
          | (?P<local>(?>{handle or "(?!)"}))(?!…|\.\.\.)     # 后面是省略号的可能被截断过，不链接
          | (?P<other>{NAME})
        )""", re.X)


def profile(found: re.Match, site: site_rules.Site) -> str:
    """主页网址，不知道时为空。"""
    if found["server"]:
        return f"https://{found['server']}/@{found['user']}"
    if found["bluesky"]:
        return f"https://bsky.app/profile/{found['bluesky']}"
    return site.profile.format(quote(found["local"])) if found["local"] else ""


def markup(text: str, url: str, tag: str = "") -> str:
    """转成 Telegram 的 HTML。url 是原网址；tag 是其余文字的样式，等宽不能和它嵌套。"""
    def styled(part: str) -> str:
        part = html.escape(part)
        return f"<{tag}>{part}</{tag}>" if tag and part else part

    site = site_rules.find(url)
    done, place = [], 0
    for found in pattern(site.handle if site.profile else "").finditer(text):
        if not (name := found[0]).startswith("@"):
            continue
        link = profile(found, site)
        done += [styled(text[place:found.start()]), f'<a href="{html.escape(link)}">{name}</a>' if link else f"<code>{name}</code>"]
        place = found.end()
    return "".join([*done, styled(text[place:])])


def plain(markup: str) -> str:
    """去掉 markup 加的标签，还原成看到的文字。"""
    return html.unescape(re.sub(r"</?(?:b|code|a)\b[^>]*>", "", markup))
