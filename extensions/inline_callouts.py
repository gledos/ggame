"""Render the Wiki's Obsidian-style inline callouts with Zensical's native classes."""
import re
from xml.etree.ElementTree import Element

from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor
from markdown.util import HTML_PLACEHOLDER_RE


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
    正文全部收录（见 maintaining/搜索.md）。这段保留作记录，加上的属性不影响页面。"""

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
    - 说明框写在段落后面、再往下没有文字可以环绕时（紧跟着标题、表格、代码块，或者到了末尾），挪到那一段前面；
    - 后面的提示框、表格加 data-context-beside（不用类名，主题的表格样式只认没有类名的表格），让出说明框的位置；
    - 下一个标题后面是文字时，说明框可以越过它，标题和文字照样环绕；后面是表格之类，或者那一节自己也有说明框、
      信息框时，标题加 data-context-clear 排到说明框下面。最多越过一个标题。页尾的脚注面板也加，不和说明框并排；
    旁边有没有信息框要看实际高度，由 settings-init.html 的 ggPlaceContext 判断，有的话取消后两条。
    前面有信息框的加 data-near，没有脚本时按「旁边有信息框」排。"""

    PREFIX = "背景说明："
    HEADINGS = ClearBeforeSidebar.HEADINGS

    def run(self, root):
        for parent in list(root.iter()):
            if self.group(parent):
                self.lift(parent)
                self.mark(parent)

    def group(self, parent):
        """相邻的说明框包成一组，返回这一层有没有说明框。"""
        group = previous = None
        for child in list(parent):
            if child.tag == "details" and "context" in (child.get("class") or "").split():
                self.label(child)
                if group is None or previous is not group:
                    group = Element("div", {"class": "gg-context"})
                    parent.insert(list(parent).index(child), group)
                parent.remove(child)
                group.append(child)
                previous = group
            else:
                previous = child
        return group is not None

    def lift(self, parent):
        for group in [child for child in parent if child.get("class") == "gg-context"]:
            children = list(parent)
            index = children.index(group)
            following = children[index + 1] if index + 1 < len(children) else None
            if following is not None and (self.is_text(following) or self.is_box(following)):
                continue
            if index and children[index - 1].tag == "p" and self.is_text(children[index - 1]):
                parent.remove(group)
                parent.insert(index - 1, group)

    def mark(self, parent):
        children = list(parent)
        group, near, marking, crossed = None, False, False, False
        for index, child in enumerate(children):
            classes = (child.get("class") or "").split()
            if classes == ["gg-context"]:
                group, marking, crossed = child, True, False
                if near:
                    group.set("data-near", "")
                continue
            if {"inline", "end"} <= set(classes):
                near, marking = True, False
                continue
            value = "near" if group is not None and group.get("data-near") is not None else ""
            if child.tag in self.HEADINGS:
                if marking:
                    # 紧挨着的几级标题一起越过，不算两个
                    adjacent = children[index - 1].tag in self.HEADINGS
                    if (crossed and not adjacent) or not self.can_cross(children[index:]):
                        child.set("data-context-clear", value)
                        marking = False
                    crossed = True
                if "sidebar-clear" in classes:
                    near = False
            elif marking and child.get("class") == "footnote":
                child.set("data-context-clear", value)
                marking = False
            elif marking and (child.tag == "table" or self.is_box(child)):
                child.set("data-context-beside", value)

    def can_cross(self, section):
        """说明框能不能越过 section 开头的标题：标题后面先是文字，而且这一节自己没有说明框、信息框。"""
        body = 0
        while body < len(section) and section[body].tag in self.HEADINGS:
            body += 1
        if body == len(section) or not self.is_text(section[body]):
            return False
        for child in section[body:]:
            if child.tag in self.HEADINGS:
                break
            classes = (child.get("class") or "").split()
            if "gg-context" in classes or {"inline", "end"} <= set(classes):
                return False
        return True

    @staticmethod
    def is_box(element):
        """提示框等能和说明框并排的块。页尾的脚注面板排到说明框下面，不算。"""
        return element.tag in ("details", "div") and element.get("class") != "footnote"

    @staticmethod
    def is_text(element):
        """能环绕说明框的段落和列表。只有图片的段落、代码块和原样写的 HTML（这时还是占位符）不算。"""
        if element.tag in ("ul", "ol"):
            return True
        text = "".join(element.itertext()).strip()
        return element.tag == "p" and bool(text) and not HTML_PLACEHOLDER_RE.fullmatch(text)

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
