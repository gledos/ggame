"""给本站自己的 css/、js/ 文件加版本号，避免上线后浏览器把新 HTML 和缓存里的旧 CSS、JS 混用。

主题文件名里带哈希（bundle.ef37db6d.min.js），本站的 css/base.css 之类没有。这里按文件内容算出
8 位哈希，把引用改成 css/base.css?v=1a2b3c4d：内容一变网址就变，所以 _headers 可以让 css/、js/
缓存一年（immutable）。Cloudflare 静态资源找文件时不看查询参数，文件本身不用改名。

改写三类文件里的引用，顺序有讲究，因为被引用的文件要先定下内容才能算哈希：
1. CSS 里引用的 css/ 下其它文件（md3.css 的 shapes/*.svg），按 CSS 文件自己的位置解析；
2. JS 里写在字符串里的 css/ 地址（search.js 往 Shadow DOM 里加的 search-dialog.css），
   按站点根目录解析（search.js 的 asset() 就是这样拼地址的）；"./x.js" 这样的相对地址按 JS 文件自己的位置解析。
   被别的 JS 引用的先处理，隔几层都行，不能互相引用；
3. 所有 HTML 页面，按页面自己的位置解析。
最后检查 HTML、JS 里还有没有漏改的 css/、js/ 引用，有就让构建失败：漏改的文件会被浏览器缓存一年。

须在所有改写 HTML 的步骤之后、cloudflare_files.py 之前运行。
"""

import hashlib
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit

SITE = Path(__file__).resolve().parent.parent / "site"
FOLDERS = ("css", "js")

# 引号或 url( 后面的站内地址，已带查询参数或锚点的不动
REF = re.compile(r"""(["'(])([^"'()\s?#<>]+\.[A-Za-z0-9]+)(?=["')])""")
# 漏改检查：css/xxx.css、js/xxx.js 后面没跟 ?v=
#（只看紧跟在引号、url( 后面的，正文里提到 docs/css/md3.css 之类的文字不算）
BARE = re.compile(r"""["'(](?:\.\./|\./|/)*((?:css|js)/[\w./-]+\.(?:css|js))(?=["')])""")
# JS 里用相对地址引用的脚本、样式，如 import("./x.js")，同样不能漏
RELATIVE = re.compile(r"""["'](\.{1,2}/[\w./-]+\.(?:css|js))["']""")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


# 有播放器的页面直接加载。其他页面把带版本的地址交给 video.js，供即时导航使用。
AUDIO_SCRIPTS = re.compile(
    r'(<script src="[^"]*js/video\.js")></script>\s*<script src="([^"]*js/audio\.js)"></script>'
)


def target(ref: str, base: str) -> str:
    """base 这个文件里写的地址指向哪个站内文件，不在本站时返回空。"""
    if base.endswith(".js") and not ref.startswith("."):
        base = ""  # JS 里的 css/、js/ 从站点根目录写起
    url = urlsplit(urljoin("https://site/" + base, ref))
    return url.path.lstrip("/") if url.netloc == "site" else ""


def rewrite(text: str, base: str, versions: dict[str, str]) -> tuple[str, int]:
    """把 text 里解析后落在 versions 中的地址加上 ?v=。base 是 text 所在文件的站内路径。"""
    count = 0

    def sub(m: re.Match) -> str:
        nonlocal count
        ref = m[2]
        # HTML 都在资源目录外，指向本站资源的路径必定含有目录名。
        # CSS 中的 icons/*.svg 等相对路径仍按当前文件位置解析。
        if base.endswith(".html") and "css/" not in ref and "js/" not in ref:
            return m[0]
        version = versions.get(target(ref, base))
        if not version:
            return m.group(0)
        count += 1
        return f"{m[1]}{ref}?v={version}"

    return REF.sub(sub, text), count


def main() -> None:
    files = sorted(f for folder in FOLDERS for f in (SITE / folder).rglob("*") if f.is_file() and f.name != ".DS_Store")
    rel = lambda f: f.relative_to(SITE).as_posix()

    # 1. 非 CSS、JS 的文件（图形等）内容不再变，先定版本，再改 CSS 里的引用
    versions = {rel(f): digest(f) for f in files if f.suffix not in (".css", ".js")}
    for f in files:
        if f.suffix == ".css":
            text, n = rewrite(f.read_text(encoding="utf-8"), rel(f), versions)
            if n:
                f.write_text(text, encoding="utf-8")
    versions.update({rel(f): digest(f) for f in files if f.suffix == ".css"})

    # 2. JS：引用的文件都定下版本了才轮到它
    scripts = {rel(f): f.read_text(encoding="utf-8") for f in files if f.suffix == ".js"}
    uses = {name: {to for _, ref in REF.findall(text) if (to := target(ref, name)) in scripts and to != name} for name, text in scripts.items()}
    while uses:
        ready = [name for name, needs in uses.items() if not needs & uses.keys()]
        if not ready:
            raise SystemExit(f"这些 JS 互相引用，算不出版本号：{'、'.join(uses)}")
        for name in ready:
            text, n = rewrite(scripts[name], name, versions)
            if n:
                (SITE / name).write_text(text, encoding="utf-8")
        for name in ready:
            versions[name] = digest(SITE / name)
            del uses[name]

    # 3. HTML
    pages = refs = 0
    missed = []
    for page in sorted(SITE.rglob("*.html")):
        path = rel(page)
        if path.split("/", 1)[0] in FOLDERS:
            continue
        old = page.read_text(encoding="utf-8")
        if 'js/audio.js"' in old and '<div class="gg-audio__ui">' not in old:
            old, count = AUDIO_SCRIPTS.subn(r'\1 data-audio="\2"></script>', old)
            if count != 1:
                raise ValueError(f"{path} 的音频脚本顺序有变化，请检查按需加载")
        text, n = rewrite(old, path, versions)
        if n:
            page.write_text(text, encoding="utf-8")
            pages += 1
            refs += n
        missed += [f"{path}：{m}" for m in BARE.findall(text) if m in versions]
    for f in files:
        if f.suffix == ".js":
            text = f.read_text(encoding="utf-8")
            missed += [f"{rel(f)}：{m}" for m in BARE.findall(text) if m in versions]
            missed += [f"{rel(f)}：{m}" for m in RELATIVE.findall(text) if target(m, rel(f)) in versions]

    if missed:
        raise SystemExit(f"有 {len(missed)} 处 css/、js/ 引用没加上版本号（会被缓存一年），检查 scripts/asset_versions.py：\n"
                         + "\n".join(missed[:20]))
    if not refs:
        raise SystemExit("HTML 里没找到 css/、js/ 的引用，检查 scripts/asset_versions.py 的匹配规则")
    print(f"asset_versions：{len(versions)} 个 css/、js/ 文件，{pages} 页共 {refs} 处引用加上了版本号")


if __name__ == "__main__":
    main()
