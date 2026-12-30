"""列表与分享图使用同一套横幅素材。"""
import hashlib
import json
import re


def banner_assets(scene):
    if not isinstance(scene, str) or not re.fullmatch(r"[a-z0-9-]+", scene):
        raise ValueError(f"横幅名称无效：{scene}")
    if scene.startswith(("full-", "infobox-")):
        return (f"{scene}.webp",)
    if scene == "birch":
        return "birch.jpg", "minecraft-logo.png"
    return f"{scene}.webp", f"{scene}-logo.webp"


INFOBOX = re.compile(r"^> \[!summary\b[^\n]*\n(?:>[^\n]*\n?)*", re.M)
FIRST_IMAGE = re.compile(r"!\[[^\]\n]*\]\(([^\s]+?)\)(?=\s|[{\[]|$)", re.M)
MEDIA = "https://media.gledos.science/ggame/"


def resolve_banner(path, title, banner):
    """自动横幅只取信息框首图。列表、搜索和制图都用同一组文件名。"""
    if not banner or banner.get("infobox") is not True:
        return banner
    if "scene" in banner:
        raise ValueError(f"{path}：横幅的 infobox 和 scene 只能选一个")
    box = INFOBOX.search(path.read_text(encoding="utf-8"))
    image = box and FIRST_IMAGE.search(box[0])
    if not image or not image[1].startswith(MEDIA):
        raise ValueError(f"{path}：请检查信息框首图，须使用 {MEDIA} 下的图片")
    url = image[1]
    subtitle = str(banner.get("subtitle", ""))
    style = banner.get("style", "photo")
    if style not in ("photo", "vinyl", "book"):
        raise ValueError(f"{path}：横幅样式无效 {style}")
    fields = [title, subtitle, url]
    focus = banner.get("focus", [50, 30])
    if not (isinstance(focus, list) and len(focus) == 2 and all(type(n) in (int, float) and 0 <= n <= 100 for n in focus)):
        raise ValueError(f"{path}：横幅的 focus 要写成两个 0 到 100 的数，例如 [50, 30]")
    width = banner.get("width")
    if width is not None and not (type(width) in (int, float) and 20 <= width <= 80):
        raise ValueError(f"{path}：信息框横幅的 width 是照片占画面宽度的百分比，填 20 到 80")
    fields.extend([style, banner.get("heading"), focus, width])
    key = hashlib.sha256(json.dumps(fields).encode()).hexdigest()[:16]
    return dict(banner, scene="infobox-" + key, source=url, subtitle=subtitle, focus=focus)
