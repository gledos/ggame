"""Mark the items of「相关链接」lists that are nothing but one link.

A「相关链接」box is an abstract callout holding only a list (see docs/css/md3.css). Its items come in
two shapes: a bare link (`+   [标题](网址)`), and a link with more text around it (`《[标题](网址)》,
网站, 日期.`). CSS cannot tell them apart (`:only-child` ignores text), so items of the first shape
get class="gg-link-only": they are shown as a whole clickable row, the others as text with a link.
"""
from markdown import Extension
from markdown.treeprocessors import Treeprocessor


def _blank(text):
    return not (text or "").strip()


def _only_link(item):
    children = list(item)
    # 松散列表（条目之间有空行）的条目包着一层 <p>
    if len(children) == 1 and children[0].tag == "p" and _blank(item.text) and _blank(children[0].tail):
        item = children[0]
        children = list(item)
    return (
        len(children) == 1 and children[0].tag == "a"
        and _blank(item.text) and _blank(children[0].tail)
    )


class RelatedLinks(Treeprocessor):
    def run(self, root):
        for box in root.iter("details"):
            classes = (box.get("class") or "").split()
            if "abstract" not in classes or "inline" in classes:
                continue
            for item in box.iter("li"):
                if _only_link(item):
                    item.set("class", " ".join((item.get("class") or "").split() + ["gg-link-only"]))


class RelatedLinksExtension(Extension):
    def extendMarkdown(self, md):
        # 在提示框（inline_callouts，21）生成之后运行
        md.treeprocessors.register(RelatedLinks(md), "gg_related_links", 6)


def makeExtension(**kwargs):
    return RelatedLinksExtension(**kwargs)
