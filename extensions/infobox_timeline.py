"""Turn dated continuation rows inside infoboxes into static timelines."""
import logging
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import cache
from xml.etree import ElementTree as ET

from markdown import Extension
from markdown.util import HTML_PLACEHOLDER_RE
from markdown.treeprocessors import Treeprocessor

from category_listing import DOCS, entry_pages

DATE = r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2}(?: [0-9]{2}:[0-9]{2})?)?)?"
PREFIX = re.compile(rf"(?P<start>{DATE})?(?:(?P<range>~)(?P<end>{DATE}|至今)?)?(?: +|: *)")
LABEL = re.compile(r"([^:\n]+): *")
WIKI = re.compile(r"\[\[([^\[\]\n]+)\]\]")
FORMATS = {4: "%Y", 7: "%Y-%m", 10: "%Y-%m-%d", 16: "%Y-%m-%d %H:%M"}
LOG = logging.getLogger(__name__)


@dataclass
class Item:
    label: str
    value: str
    end: str = ""
    kind: str = "event"


def parse(cell):
    text = (cell.text or "").lstrip()
    match = PREFIX.match(text)
    # A label may begin with a year, e.g. "2023 年登记资料: ...".
    if re.match(r"^[0-9]{4} +年[^:]*:", text):
        match = None
    if match and (match["start"] or match["end"]):
        start, end = match["start"], match["end"]
        for stamp in (start, end):
            if stamp and stamp != "至今":
                datetime.strptime(stamp, FORMATS[len(stamp)])
        value = text[match.end():]
        if not start:
            if end == "至今":
                raise ValueError
            item = Item(end, value, kind="until")
        elif not match["range"]:
            item = Item(start, value)
        elif end in (None, "至今"):
            item = Item(start, value, end or "", "open")
        else:
            if start[:len(end)] > end[:len(start)]:
                raise ValueError
            item = Item(start, value, end, "span")
    else:
        match = LABEL.match(text)
        if not match or text[match.end():].startswith("//"):
            raise ValueError
        label = match[1].strip()
        item = Item(label.removesuffix("~"), text[match.end():],
                    kind="open" if label.endswith("~") else "event")
    if re.fullmatch(DATE, item.label):
        datetime.strptime(item.label, FORMATS[len(item.label)])
    if not item.label or not (item.value.strip() or len(cell)):
        raise ValueError
    return item


def gap(end, start):
    """Compare only like precisions. An adjacent day/month/year has no gap."""
    if len(end) != len(start) or not re.fullmatch(DATE, start):
        return False
    if len(end) == 4:
        return int(start) - int(end) > 1
    a, b = (datetime.strptime(t, FORMATS[len(end)]) for t in (end, start))
    if len(end) == 7:
        return (b.year - a.year) * 12 + b.month - a.month > 1
    return b - a > (timedelta(days=1) if len(end) == 10 else timedelta(minutes=1))


@cache
def wiki_targets():
    targets = {}
    for page in entry_pages():
        name = page.parent.name if page.stem == "index" else page.stem
        targets[name] = None if name in targets else "/" + page.relative_to(DOCS).with_suffix(".html").as_posix()
    return targets


def content(node, text, cell):
    # Move existing inline elements intact, including their tails and footnote IDs.
    body = ET.SubElement(node, "div")
    last = None
    pos = 0
    for match in WIKI.finditer(text):
        url = wiki_targets().get(match[1])
        if not url:
            LOG.warning("信息框内双括号链接没有唯一目标：%s", match[1])
            continue
        if last is None:
            body.text = text[pos:match.start()]
        else:
            last.tail = text[pos:match.start()]
        last = ET.SubElement(body, "a", href=url)
        last.text = match[1]
        pos = match.end()
    if last is None:
        body.text = text
    else:
        last.tail = text[pos:]
    body.extend(cell)


def stamp(node, label, prefix="", suffix=""):
    line = ET.SubElement(node, "div", {"class": "gg-stamp"})
    line.text = prefix
    if re.fullmatch(DATE, label):
        time = ET.SubElement(line, "time", datetime=label.replace(" ", "T"))
        time.text = label
        time.tail = suffix
    else:
        line.text += label + suffix


def timeline(rows, color):
    try:
        items = [parse(row[1]) for row in rows]
    except ValueError:
        LOG.warning("信息框时间线格式有误，保留原表格：%s", rows[0][0].text)
        return False
    field = rows[0][0]
    if (field.text or "").endswith("（历任）"):
        field.text = field.text.removesuffix("（历任）")
        if items[-1].kind == "event":
            items[-1].kind = "open"
    track = ET.Element("ol", {"class": "gg-history", "data-color": str(color), "role": "list"})
    for i, (item, row) in enumerate(zip(items, rows)):
        node = ET.SubElement(track, "li", {"class": "gg-" + item.kind})
        if item.kind == "open":
            node.set("aria-label", item.label + "，延续中")
        stamp(node, item.label, "至 " if item.kind == "until" else "",
              " 至今" if item.end == "至今" else "")
        content(node, item.value, row[1])
        if item.kind == "span":
            close = ET.SubElement(node, "div", {"class": "gg-until"})
            stamp(close, item.end)
            close.find("./div/time").set("aria-label", "结束日期 " + item.end)
            if i + 1 < len(items) and gap(item.end, items[i + 1].label):
                node.set("data-gap", "")
    cell = rows[0][1]
    cell.text = None
    cell[:] = [track]
    return True


class InfoboxTimeline(Treeprocessor):
    def boxes(self, root):
        for box in root.iter():
            if box.tag == "div" and "infobox" in box.get("class", "").split():
                yield box.findall("./table/tbody")
            # In a blockquote md_in_html leaves the wrapper as two HTML
            # placeholders. Only accept a table enclosed by that exact pair.
            if box.tag not in ("details", "div", "blockquote"):
                continue
            for i, child in enumerate(box):
                if child.tag != "table" or not 0 < i < len(box) - 1:
                    continue
                if (self.raw(box[i - 1]) == '<div markdown=1 class="infobox">'
                        and self.raw(box[i + 1]) == "</div>"):
                    yield child.findall("tbody")

    def raw(self, element):
        match = HTML_PLACEHOLDER_RE.fullmatch((element.text or "").strip())
        if match and element.tag == "p":
            return self.md.htmlStash.rawHtmlBlocks[int(match[1])]

    def run(self, root):
        for bodies in self.boxes(root):
            color = 0
            for body in bodies:
                groups = []
                for row in body:
                    if len(row) == 2 and not len(row[0]) and not (row[0].text or "").strip() and groups:
                        groups[-1].append(row)
                    else:
                        groups.append([row])
                for rows in groups:
                    if len(rows) < 2 or len(rows[0]) != 2 or not "".join(rows[0][0].itertext()).strip():
                        continue
                    if timeline(rows, color):
                        color = (color + 1) % 4
                        for row in rows[1:]:
                            body.remove(row)


class TimelineExtension(Extension):
    def extendMarkdown(self, md):
        md.treeprocessors.register(InfoboxTimeline(md), "gg_infobox_timeline", 6)


def makeExtension(**kwargs):
    return TimelineExtension(**kwargs)
