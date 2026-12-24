# Lia 的工作流程

这是维护者 Lia 在自己电脑上写条目、存档来源和管理分支的流程，放在仓库里是为了在多台设备间同步。其他贡献者和他们的 agent **不用照做**，请看 [贡献指南](../CONTRIBUTING.md)。

[AGENTS.md](../AGENTS.md) 里的规则照样适用；两者冲突时（例如运行存档脚本），以本文为准。构建原理、SEO、发布等技术细节见 [维护说明](../MAINTAINING.md)。

## 文件夹和分支

+   `ggame`（主文件夹）：签出 `master`，和 GitHub 保持一致，不在这里改东西。本机设置 `.secrets/`（Internet Archive 密钥、`archive.env`）放在这里，不进 git；`scripts/archive/archive.py` 在工作树里运行时也会到这里找。AGENTS.md 也靠它判断 agent 是否在 Lia 的电脑上，新设备要先建好 `.secrets/`。
+   `ggame-zensical`（工作树）：固定的工作文件夹，在分支上修改、构建、预览（`site/`、`.cache/` 都在这里）。不要删除或清空这个文件夹。
+   Lia 用 rebase 方式合并 PR。PR 合并后：
    1.  在主文件夹拉取 master：`git -C ../ggame pull --ff-only origin master`。
    2.  在工作树里从最新的 master 开新分支：`git fetch origin && git switch -c 新分支名 origin/master`，再删除已合并的旧分支（`git branch -D 旧分支名`；rebase 合并后提交号会变，`-d` 可能拒绝）。
+   推送和开 PR 前先问 Lia。

## 写条目

写作规范和脚注格式见 [写作规范](../docs/mkdocs/写作规范.md)，动手写之前先读一遍；元数据侧边栏见 [元数据侧边栏](../docs/mkdocs/元数据侧边栏.md)。

1.  写正文，遵循写作规范。
2.  每引用一个来源，运行一次存档脚本。它会存档、把来源存进 Zotero，并打印出一行写好的脚注：

    ```sh
    uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md
    ```

3.  把打印出的脚注贴到页面底部，在正文引用处的标点后面写上脚注标签，例如 `……共 26 款。[^cad24]`。
4.  「相关链接」提示框里的外部链接也用这个脚本，加 `--related`，打印的是写法与脚注相同、但没有标签的一行。
5.  构建并预览，检查页面和脚注的显示。检查正文首次提到的名称，确认是同一对象后链接到已有条目。

**脚注不用手写。** 写作规范里的「脚注格式」是脚本遵循的规则，用来读懂、检查脚本的输出，或者在脚本用不了时手写。新页面、新内容的来源可以直接存档，不必先问 Lia。

最容易写错的几条：

+   **脚注标签的位置**：标签放在标点后面；标签后面还有文字时加一个空格，几个标签连写时不加空格，例如 `……抹黑中国，[^1][^2] 并暗示应该封禁此游戏。[^3]`。
+   **更新时间**：新增内容或修正内容时才更新 front matter 的 `date`；只改样式、排版、格式（包括批量整理旧页面）时不更新。`dateCreated` 建页时写一次，之后不改。时间用北京时间的实际时间，不要编造。
+   **更新旧条目**：只按现在的规范更新、重置已有条目（改格式、换脚注写法，不加新内容）时，只用条目里已有的链接（多为当时的存档快照）。没有 Lia 的特别说明，不要打开原网址，也不要对旧来源运行 `scripts/archive/archive.py`。条目是照这些快照写的，它们就是证据；原网页可能已经失效、改动或被审查，重新存档只会存下改过的版本或错误页，还会触发 archive.today 的人机验证。补写空白条目、给条目加新内容属于写新内容，照常查找、存档新来源。

+   **完全重置条目**：逐条读脚注和相关链接的正文，核实作者、日期和说法，检查存档是否确实保存了正文。已有历史快照时，保留快照地址并把当时的内容存进 Zotero。缺少存档的来源按上面的流程存档。能支持具体叙述的材料改作句后脚注，剩余的延伸阅读才放进相关链接。只剩标题或验证页时注明缺口，不凭标题补写事实。

## 图片、视频等媒体

条目用到的图片、视频、PDF 不进仓库，放在 Cloudflare R2，地址是 `https://media.gledos.science/ggame/<路径>`，路径按条目所在的 `docs/` 目录取。工作目录是 `../ggame-media`（说明见那里的 README.md），rclone remote 为 `r2-gledos:media`。

1.  原图放进 `ggame-media/files/ggame/<路径>/`。
2.  图片转 JPEG XL：`./jxl_pick.py 源目录 files/ggame/<路径> --prefix ggame/<路径>/ --manifest manifest.csv`。脚本试几种方案，选体积最小、SSIMULACRA2 不低于 90 的一个；SVG、AVIF、有损 WebP 原样保留。要不要缩小分辨率由 Lia 手动决定。
3.  视频转 AV1 + Opus 的 WebM：`./av1_pick.py files/ggame/<路径> --base files/ggame --out files/ggame --prefix ggame/ --manifest manifest.csv`。脚本试几档 CRF，选 VMAF 不低于 93 里体积最小的；AV1 压不过原片时保留原片（码率本来就很低的旧视频常常这样）。
4.  上传：`./upload.py files/ggame/<路径>`。默认不覆盖已有文件，并写入一年的缓存头；已发布的文件不要原名替换，改了就换个文件名。
5.  页面里直接写完整地址：图片 `![说明](https://media.gledos.science/ggame/…/图.jxl)`，视频 `![type:video](https://media.gledos.science/ggame/…/视频.webm)`。
6.  把 `ggame-media/manifest.csv` 复制到仓库的 `media/manifest.csv`，随页面一起提交。清单记着每个文件压缩前后的 SHA-256、大小、来源路径和压缩方案。

不支持 JPEG XL 或 AV1 的浏览器由 `docs/js/media-polyfill.js` 处理：它按需加载 jxl-rs-polyfill 和 ogv.js（放在 `media.gledos.science/lib/`，按版本号分目录）。要测试视频回退，在页面地址后加 `?polyfill=force`。

旧图床 Tebi 已经关闭。它的图片大多从 Wayback Machine 找回并上传了；还有 31 张没找到，原图在 Lia 的旧电脑上，页面里仍是 `s3.tebi.io` 的失效链接。

## 处理外部 PR

外部贡献者不必遵守写作规范，脚注也只写了标题和网址。合并前后按写作规范调整格式，对新来源运行 `scripts/archive/archive.py` 存档并换成统一的脚注。贡献者要求署名但不是通过 PR 贡献的，写在 README 末尾。

## 存档与 Zotero

每个来源都存进本地 Zotero，并做网络存档。`scripts/archive/archive.py` 依次做这些事：

1.  用 Internet Archive 的 API 存档。
2.  下载原网页和存档，比较正文，确认存到的不是验证页、登录页或空白页；拿不准时交给本机的 Qwen 服务判断。
3.  Internet Archive 存不了或存不全时，在 agent-browser 的浏览器窗口里提交 archive.today。遇到人机验证会发通知，需要人在窗口里完成。
4.  在 Zotero 建文件夹和条目，加本地快照（网页或 PDF）和存档链接。
5.  打印脚注。

几个会话可以同时运行 `archive.py`。浏览器窗口和 Zotero 只有一份，脚本用 `scripts/archive/machine_lock.py` 自动排队，始终在同一个专用标签页（`ggame-archive-tab`）里跳转，不会盖掉别的标签页，也不会每次都把窗口抢到前台。archive.today 的快照会核对原网址，对不上时不采用，并以错误退出。在脚本以外手动操作 `ggame-archive` 窗口时也要排队，把要执行的命令写进一个脚本再运行：

```sh
python3 scripts/archive/machine_lock.py browser -- 命令 参数…
```

发布日期只在网页或网址里找得到依据时才采用，否则留空并提醒，需要时用 `--date` 指定。

自动识别的作者、网站、日期会列在输出里，不对时加 `--author`、`--site`、`--date`、`--title` 重跑；已经建立的条目和链接不会重复建立。

需要浏览器时用 agent-browser 的 `ggame-archive` 会话（登录状态和 archive.today 的验证都留在里面；curl 和别的浏览器打开 archive.today 会遇到人机验证）。它启动时加载 `~/.agent-browser/extensions/` 里的 Zotero Connector 和 SingleFile。要登录才能看、或拦截脚本的网页（包括返回 403 的 Cloudflare 验证页），`archive.py` 会在这个窗口里打开，停在人机验证时发通知等人完成，再用 SingleFile 存成单个 HTML 文件，附进 Zotero 条目。

### 网络存档

+   以 Internet Archive 为主；Archive Today 只在 Internet Archive 存不了或存不全时使用。
+   两种都存不了的网站，只存 Zotero，并记入 [`scripts/archive/archive_unavailable.txt`](../scripts/archive/archive_unavailable.txt)，
    以后不再尝试。只有一种存不了时，也记下来，注明是哪一种（例如微信公众号文章只能存 Archive Today）。
+   清单中的「略」表示主动跳过该服务。SteamGridDB 的标志来源只保存到 Zotero，无需网络存档。维基百科、维基文库和维基共享资源的页面通常也不需要存档。

### Zotero 文件夹

本地 Zotero 的 `ggame_mac` 文件夹对应 `docs/`，子文件夹与页面路径一致，脚本会自动建立：

| 页面                                              | Zotero 文件夹                          |
| ------------------------------------------------- | -------------------------------------- |
| `docs/game/Steam.md`                              | `ggame_mac/game/Steam`                 |
| `docs/game/index.md`                              | `ggame_mac/game/index`                 |
| `docs/punish/涉诈情况突出APP通报/2026年第四批.md` | `ggame_mac/punish/涉诈情况突出APP通报` |

普通条目各建一个文件夹；板块的 `index.md` 也建文件夹；同一系列里只有一两个页面的条目（例如各批次的通报），
来源放在系列文件夹里，用 `--zotero-folder punish/涉诈情况突出APP通报` 指定。

每个来源一个 Zotero 条目：字段有标题、作者、日期、网站名或出版者、原网址、访问日期；
附件是本地快照和存档链接（标题为 `Internet Archive`、`Archive Today`、`Archive Today（短链）`）。
网页的附件（例如通报附带的 PDF）单独建条目，放在同一文件夹。推文、动态等没有标题的内容，条目类型用「论坛帖子」，
脚注会用「」。

已经在 Zotero 里的条目，可以只生成脚注：

```sh
uv run scripts/archive/footnote.py 条目KEY [--attach 附件条目KEY …] --page docs/路径/页面.md
```

## 搜索摘要

每个内容页在 front matter 的 `description` 写自己的中文摘要。先读正文，选出读者可以从这一页查到的对象、事件或文献。信息较少时可以只写一句。保存当事人自述、报道归属、待考或日期不明等限定。人物和作品条目的摘要应说明本站具体记录了什么。法规页区分征求意见稿、正式文本和转载说明。不要从标题推断处罚原因或审查动机。

沿用页面自己的标题、日期和正文。单纯补摘要时保留原有日期。首页摘要由 Lia 单独编辑。可以在本机使用模型辅助起草，再对照来源校读；已保存的摘要随仓库构建，CI 无需模型服务或密钥。

## 本机设置

+   `.secrets/`（不进 git）：`ia-s3.env` 放 Internet Archive 的 S3 密钥；`archive.env` 放本机常驻 Qwen 服务的地址、模型名和密钥文件路径（可选；脚本只调用已在运行的服务，不自己加载模型）。
+   Zotero 需开启「允许此计算机上的其他应用程序与 Zotero 通信」，并用 `zotero-mcp authorize-local` 授权本地写入。
+   浏览器用 [agent-browser](https://github.com/vercel-labs/agent-browser)（`brew install agent-browser && agent-browser install`），资料目录在 `~/.agent-browser/profiles/ggame-archive`。
