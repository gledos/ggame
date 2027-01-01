"""把站内旧路径和迁移清单编译为 Cloudflare 静态 301。"""
import csv
import re
from urllib.parse import quote

from .site import ROOT, BuildError, split_article


def page_aliases(site):
    """站内路径不带开头的斜线，目标保留章节。"""
    config = site.config
    maps = [plugin["redirects"]["redirect_maps"] for plugin in config["plugins"]
            if isinstance(plugin, dict) and "redirects" in plugin]
    maps.append(config.get("extra", {}).get("cloudflare_redirects", {}))
    aliases = {}
    for mapping in maps:
        for old, new in mapping.items():
            target, sep, fragment = new.partition("#")
            if not old.endswith(".md") or not target.endswith(".md"):
                raise BuildError(f"重定向应使用 .md 路径：{old} → {new}")
            source = old[:-3] + ".html"
            if source in aliases:
                raise BuildError(f"重复的重定向：{source}")
            aliases[source] = target[:-3] + ".html" + sep + fragment
    # 目录本身也可能是迁移前的目录，两种拼法都直接指向最终页。
    for page in site:
        if page.path.endswith("/index.html"):
            directory = page.path.removesuffix("/index.html")
            target = aliases.get(page.path, page.path)
            aliases[directory] = aliases[directory + "/"] = target
    return aliases


def encode(path):
    if not path or path.startswith("/") or ".." in path.split("/") or "\\" in path:
        raise BuildError(f"需要站内相对路径：{path}")
    return quote(path, safe="/()'@&")


def rules(site):
    aliases = page_aliases(site)
    redirects = {}

    def add(source, target):
        if source in redirects:
            raise BuildError(f"重复的重定向：{source}")
        redirects[source] = target

    for source, dest in aliases.items():
        path, sep, anchor = dest.partition("#")
        if path in aliases:
            raise BuildError(f"重定向应直接指向最终页：{source} → {dest}")
        if source in site.pages and split_article(site[source].html):
            raise BuildError(f"重定向会覆盖正文：{source}")
        html = site[path].html
        if anchor and not re.search(r"""\sid=["']""" + re.escape(anchor) + r"""["']""", html):
            raise BuildError(f"重定向的锚点不存在：{source} → {dest}")
        add(source, "/" + encode(path) + sep + quote(anchor, safe=""))

    with (ROOT / "media/redirects.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            add("src/" + row["source"], "https://media.gledos.science/ggame/" + encode(row["target"]))

    lines = ["/ /index.html 200"]
    for source, target in sorted(redirects.items()):
        # 旧链接里括号、&、@ 和撇号既有原字符，也有百分号编码。静态规则逐字匹配。
        for encoded in sorted({encode(source), quote(source)}):
            line = f"/{encoded} {target} 301"
            if len(line) > 1000:
                raise BuildError(f"重定向超过 1000 字符：{source}")
            lines.append(line)
    if len(lines) > 2000:
        raise BuildError("静态重定向超过 2000 条")
    return lines
