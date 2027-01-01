"""构建产物 site/ 在内存里的样子。各步骤改这里的页面，不自己遍历和读写文件。

网页一次读进内存，改过的在 save() 时才写回磁盘。要让外部程序（Pagefind）读到最新的网页时，先调用 save()。
CSS、JS、站点地图、订阅等其它文件不多，仍由用到它们的步骤经 site.root 直接读写。
"""
from pathlib import Path

import yaml

from wiki_content import read_meta

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
SITE = ROOT / "site"


def main_checkout(root: Path = ROOT) -> Path:
    """主签出的目录。独立工作树里的 .git 是一个文件，写着它在主签出 .git/worktrees/ 下的位置。"""
    link = root / ".git"
    if link.is_file():
        folder = (root / link.read_text(encoding="utf-8").removeprefix("gitdir:").strip()).resolve()
        if folder.parent.name == "worktrees":
            return folder.parents[2]
    return root


class BuildError(Exception):
    """产物和步骤预期的不一样。说明写给维护者看，流水线会在前面加上步骤名并停止构建。"""


class ConfigLoader(yaml.BaseLoader):
    """在 YAML 映射被转换为字典之前指出重复键的位置。"""

    def construct_mapping(self, node, deep=False):
        first = {}
        for key, _ in node.value:
            name = self.construct_object(key, deep=deep)
            line = key.start_mark.line + 1
            if name in first:
                raise BuildError(f"配置键 {name} 重复，见第 {first[name]} 和 {line} 行")
            first[name] = line
        return super().construct_mapping(node, deep=deep)


def load_config(path: Path = ROOT / "mkdocs.yml") -> dict:
    """只取文字。BaseLoader 不执行 !!python/name 之类的标记。"""
    return yaml.load(path.read_text(encoding="utf-8"), Loader=ConfigLoader)


def split_article(html: str) -> tuple[str, str, str] | None:
    """分成 <article> 之前、正文、正文之后三段。没有正文（如重定向页）时返回 None。"""
    start = html.find("<article")
    stop = html.rfind("</article>")
    return (html[:start], html[start:stop], html[stop:]) if 0 <= start < stop else None


class Page:
    """一个网页。path 是站内路径，如 game/index.html。"""
    __slots__ = ("path", "_html", "changed", "reading_password", "no_crawl")

    def __init__(self, path: str, html: str, changed: bool = False):
        self.path, self._html, self.changed = path, html, changed
        source = DOCS / Path(path).with_suffix(".md")
        meta = (read_meta(source) or {}) if source.is_file() else {}
        self.reading_password = meta.get("reading_password")
        if "reading_password" in meta and (not isinstance(self.reading_password, str) or not self.reading_password.strip()):
            raise BuildError(f"{path} 的 reading_password 应为非空字符串，请用引号包住口令")
        if "reading_notice" in meta:
            if not self.reading_password:
                raise BuildError(f"{path} 的 reading_notice 需要同时设置 reading_password")
            notice = meta["reading_notice"]
            if not isinstance(notice, str) or not notice.strip():
                raise BuildError(f"{path} 的 reading_notice 应为非空字符串")
        self.no_crawl = bool(self.reading_password or meta.get("no_crawl"))

    @property
    def html(self) -> str:
        return self._html

    @html.setter
    def html(self, html: str) -> None:
        if html != self._html:
            self._html = html
            self.changed = True


class Site:
    def __init__(self, root: Path = SITE, config: dict | None = None):
        self.root = root
        self.config = load_config() if config is None else config
        paths = sorted(path.relative_to(root).as_posix() for path in root.rglob("*.html"))
        self.pages = {path: Page(path, (root / path).read_text(encoding="utf-8")) for path in paths}

    @property
    def url(self) -> str:
        """站点根地址，以 / 结尾。"""
        return self.config["site_url"].rstrip("/") + "/"

    @property
    def excluded_urls(self):
        return {self.url + page.path for page in self if page.no_crawl}

    def __iter__(self):
        return iter(self.pages.values())

    def __getitem__(self, path: str) -> Page:
        try:
            return self.pages[path]
        except KeyError:
            raise BuildError(f"site/ 里没有 {path}") from None

    def add(self, path: str, html: str) -> None:
        self.pages[path] = Page(path, html, changed=True)

    def save(self) -> None:
        for page in self:
            if page.changed:
                (self.root / page.path).write_text(page.html, encoding="utf-8")
                page.changed = False
