"""Render the Wiki's Obsidian-style inline callouts with Zensical's native classes."""
import re
from xml.etree.ElementTree import Element

from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor


HEADER = re.compile(r"\[!([\w-]+) inline( end)?\]([+-]?)\s*(.*)")


class InlineCallouts(Treeprocessor):
    def run(self, root):
        for quote in root.iter("blockquote"):
            if not len(quote) or quote[0].tag != "p":
                continue
            heading = quote[0]
            first, _, remainder = (heading.text or "").partition("\n")
            match = HEADER.fullmatch(first)
            if not match:
                continue
            kind, end, fold, title = match.groups()
            kind = "abstract" if kind == "summary" else kind
            classes = f"{kind} inline{end or ''}"
            quote.tag = "details" if fold else "div"
            quote.set("class", classes if fold else f"admonition {classes}")
            if fold == "+":
                quote.set("open", "open")
            heading.text = title or kind.capitalize()
            if fold:
                heading.tag = "summary"
            else:
                heading.set("class", "admonition-title")
            if remainder:
                body = Element("p")
                body.text = remainder
                quote.insert(1, body)


class ExcludeRuleFromSearch(Treeprocessor):
    """法规全文不进站内搜索：超过 LONG_RULE 字的 rule 提示框加上 data-search-exclude。
    简介、说明文字和较短的法规摘录仍然可以搜到。

    已被取代：2026-12-19 起站内搜索改用 Pagefind，它不理会 data-search-exclude，
    正文全部收录（见 MAINTAINING.md 的「站内搜索」）。这段保留作记录，加上的属性不影响页面。"""

    LONG_RULE = 1000

    def run(self, root):
        for element in root.iter():
            if element.tag not in ("details", "div"):
                continue
            if "rule" not in (element.get("class") or "").split():
                continue
            if len("".join(element.itertext()).strip()) > self.LONG_RULE:
                element.set("data-search-exclude", "")


class ClearBeforeSidebar(Treeprocessor):
    """侧边栏可以越过下一个标题；但下一节自己也有侧边栏时，这一节的标题要排到上一个侧边栏的下方，
    让每个侧边栏和自己的小节对齐。做法是给侧边栏所在小节的标题加上 sidebar-clear。"""

    HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}

    def run(self, root):
        for parent in root.iter():
            children = list(parent)
            for index, child in enumerate(children):
                classes = (child.get("class") or "").split()
                if child.tag not in ("details", "div") or not {"inline", "end"} <= set(classes):
                    continue
                for previous in reversed(children[:index]):
                    if previous.tag in self.HEADINGS:
                        previous.set("class", " ".join(filter(None, [previous.get("class"), "sidebar-clear"])))
                        break


class SidebarBeforeTitle(Treeprocessor):
    """不能折叠的提示框里，标题后面紧跟着侧边栏时（例如「其它人所记录的审查内容」每本书的元数据），
    把侧边栏挪到标题前面：浮动从卡片顶上开始，标题自己绕开它、长了就换行，不用按标题有几行去算侧边栏往上提多少。
    可以折叠的提示框（details）不挪：summary 必须是第一个子元素。"""

    def run(self, root):
        for card in root.iter("div"):
            if "admonition" not in (card.get("class") or "").split() or len(card) < 2:
                continue
            title, sidebar = card[0], card[1]
            if "admonition-title" not in (title.get("class") or "").split():
                continue
            if sidebar.tag not in ("details", "div") or not {"inline", "end"} <= set((sidebar.get("class") or "").split()):
                continue
            card.remove(sidebar)
            card.insert(0, sidebar)


class ContextNotes(Treeprocessor):
    """背景说明（> [!context]-）在宽屏浮在正文右侧，样式在 custom_admonitions.css。这里在构建时标好旁边的内容：
    - 标题里的「背景说明：」包进 span，宽屏收起时只显示要解释的词；
    - 相邻的说明框包进同一个 <div class="gg-context">，一起浮动、上下排列；
    - 后面的提示框、表格加 data-context-beside（不用类名，主题的表格样式只认没有类名的表格），让出说明框的位置；
    - 下一个标题加 data-context-clear，说明框不会伸进下一节。
    旁边有没有信息框要看实际高度，由 settings-init.html 的 ggPlaceContext 判断，有的话取消后两条。
    前面有信息框的加 data-near，没有脚本时按「旁边有信息框」排。"""

    PREFIX = "背景说明："

    def run(self, root):
        for parent in list(root.iter()):
            group, near = None, False
            for child in list(parent):
                classes = (child.get("class") or "").split()
                if child.tag == "details" and "context" in classes:
                    self.label(child)
                    if group is None or previous is not group:
                        group = Element("div", {"class": "gg-context"})
                        if near:
                            group.set("data-near", "")
                        parent.insert(list(parent).index(child), group)
                        marking = True
                    parent.remove(child)
                    group.append(child)
                    previous = group
                    continue
                previous = child
                if {"inline", "end"} <= set(classes):
                    near, marking = True, False
                elif child.tag in ClearBeforeSidebar.HEADINGS:
                    if group is not None and marking:
                        child.set("data-context-clear", "near" if group.get("data-near") is not None else "")
                    marking = False
                    if "sidebar-clear" in classes:
                        near = False
                elif group is not None and marking and child.tag in ("details", "table", "div"):
                    child.set("data-context-beside", "near" if group.get("data-near") is not None else "")

    def label(self, note):
        summary = note.find("summary")
        if summary is None or not (summary.text or "").startswith(self.PREFIX):
            return
        label = Element("span", {"class": "gg-context-label"})
        label.text = self.PREFIX
        label.tail = summary.text[len(self.PREFIX):]
        summary.text = None
        summary.insert(0, label)


class InlineCalloutExtension(Extension):
    def extendMarkdown(self, md):
        # Keep title footnotes and emphasis available to the inline parser.
        md.treeprocessors.register(InlineCallouts(md), "wiki_inline_callouts", 21)
        md.treeprocessors.register(ExcludeRuleFromSearch(md), "wiki_rule_search_exclude", 0)
        md.treeprocessors.register(ClearBeforeSidebar(md), "wiki_sidebar_clear", 1)
        md.treeprocessors.register(SidebarBeforeTitle(md), "wiki_sidebar_before_title", 0.5)
        md.treeprocessors.register(ContextNotes(md), "wiki_context_notes", 0.4)


def makeExtension(**kwargs):
    return InlineCalloutExtension(**kwargs)
