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


class InlineCalloutExtension(Extension):
    def extendMarkdown(self, md):
        # Keep title footnotes and emphasis available to the inline parser.
        md.treeprocessors.register(InlineCallouts(md), "wiki_inline_callouts", 21)


def makeExtension(**kwargs):
    return InlineCalloutExtension(**kwargs)
