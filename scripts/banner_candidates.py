"""扫描已有条目，向标准输出写出横幅候选 CSV，不下载图片、不改条目。"""
import csv
import re
import sys
from urllib.parse import unquote

from banner_assets import INFOBOX
from category_listing import DOCS, entry_pages, read_meta

MEDIA = r'https://media\.gledos\.science/([^\s"<>?#]+?)(?=[?#\s"<>]|\)(?:\s|$|\{)|$)'
IMAGE = re.compile(r"!\[([^\]]*)\]\(" + MEDIA, re.M)


def candidates(path, sizes):
    meta = read_meta(path)
    if not meta or meta.get("exclude_from_blog"):
        return
    text = path.read_text(encoding="utf-8")
    logos, covers, wide = [], [], set()
    info = INFOBOX.search(text)
    if info:
        for alt, key in IMAGE.findall(info[0]):
            key = unquote(key)
            if re.search("logo|标志|標誌|商标", alt + " " + key, re.I):
                logos.append(key)
            elif re.search("封面|海报|cover|poster", alt + " " + key, re.I):
                covers.append(key)
    for key in map(unquote, re.findall(MEDIA, text, re.M)):
        w, h = sizes.get(key, (0, 0))
        if w >= 1200 and h >= 387 and w / h >= 1.75 and key not in logos:
            wide.add(key)
    rel = path.relative_to(DOCS)
    return [rel.parts[0], str(meta["title"]), "docs/" + rel.as_posix(),
            "infobox" if (meta.get("banner") or {}).get("infobox") else (meta.get("banner") or {}).get("scene", ""), " | ".join(dict.fromkeys(logos)),
            " | ".join(dict.fromkeys(covers)), " | ".join(sorted(wide))]


def main():
    with (DOCS.parent / "media/image-sizes.csv").open(encoding="utf-8") as source:
        sizes = {r["key"]: (int(r["width"]), int(r["height"]))
                 for r in csv.DictReader(source) if r["width"] and r["height"]}
    rows = [row for path in entry_pages() if (row := candidates(path, sizes))]
    rows.sort(key=lambda r: (bool(r[3]), not r[4], not r[5], not r[6], r[2]))
    writer = csv.writer(sys.stdout)
    writer.writerow(["板块", "标题", "文件", "现有横幅", "信息框标志线索", "封面或海报线索", "宽图线索（可能是截图）"])
    for row in rows:
        writer.writerow(["'" + s if s.startswith(("=", "+", "-", "@")) else s for s in row])


if __name__ == "__main__":
    main()
