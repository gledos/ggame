"""在本机安装 ggame-footnote 命令并打包 Zotero 10 右键菜单。"""
import json
from pathlib import Path
import shlex
import shutil
import sys
import zipfile

if sys.platform != "darwin":
    sys.exit("剪贴板工具需要 macOS")
source = Path(__file__).resolve().parent
dest = Path.home() / ".local/share/ggame-zotero/bin"
launcher = Path.home() / ".local/bin/ggame-footnote"
dest.mkdir(parents=True, exist_ok=True)
launcher.parent.mkdir(parents=True, exist_ok=True)
marker = "# ggame-footnote launcher"
if launcher.exists() and marker not in launcher.read_text():
    sys.exit(f"已有其它命令，未覆盖 {launcher}")
for filename in ("footnote.py", "archive_unavailable.yml"):
    shutil.copyfile(source / filename, dest / filename)
uv = shutil.which("uv") or sys.exit("找不到 uv")
(dest / "archive_unavailable.txt").unlink(missing_ok=True)  # 旧格式的名单
cmd = shlex.join([uv, "run", "-q", "--script", str(dest / "footnote.py")])
launcher.write_text(f'#!/bin/sh\n{marker}\nexec {cmd} "$@"\n')
launcher.chmod(0o755)
menu = source / "zotero-menu"
package = dest.parent / "ggame-footnote.xpi"
with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
    archive.write(menu / "manifest.json", "manifest.json")
    script = (menu / "bootstrap.js").read_text()
    archive.writestr("bootstrap.js", script.replace('"__LAUNCHER__"', json.dumps(str(launcher))))
print(f"已安装 {launcher}。把 {package} 拖入 Zotero 的插件管理器。")
