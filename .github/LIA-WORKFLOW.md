# Lia 的工作流程

这是维护者 Lia 在自己电脑上写条目、存档来源和管理分支的流程，放在仓库里是为了在多台设备间同步。其他贡献者和他们的 agent **不用照做**，请看 [贡献指南](../CONTRIBUTING.md)。

[AGENTS.md](../AGENTS.md) 里的规则照样适用；两者冲突时（例如运行存档脚本），以本文为准。构建原理、SEO、发布等技术细节见 [维护说明](../MAINTAINING.md)。

## 文件夹和分支

+   `ggame`（主文件夹）：签出 `master`，和 GitHub 保持一致，不在这里改东西。本机设置 `.secrets/`（Internet Archive 密钥、`archive.env`）放在这里，不进 git；`scripts/archive/archive.py` 在工作树里运行时也会到这里找。AGENTS.md 也靠它判断 agent 是否在 Lia 的电脑上，新设备要先建好 `.secrets/`。
+   `ggame-zensical`（工作树）：固定的工作文件夹，在分支上修改、构建、预览（`site/`、`.cache/` 都在这里）。不要删除或清空这个文件夹。
+   Lia 用 rebase 方式合并 PR。PR 合并后：
    1.  在工作树运行 `G=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")`，按本机要求核对所用渠道的身份，确认主签出在 master 且工作区干净，再运行 `git -C "$G" pull --ff-only origin master`。
    2.  在工作树里从最新的 master 开新分支：`git fetch origin && git switch -c 新分支名 origin/master`，确认已合并、没有未发布成果、没有别的工作树使用后，再按 Lia 的安排清理旧分支。rebase 合并后提交号会变，不能只看分支名或提交号。
+   推送和开 PR 前先问 Lia。

同一轮工作在独立任务分支上分批提交，核对完再集中发一个 PR，已有 PR 就更新它。
不要为每个小改动单独推送。需要让未推送的条目分支跟上 master 时，先确认工作树干净并建好备份分支，
再 rebase，核对前后差异和本轮各提交。跨批预览可以用临时合并分支，不把预览合并提交带回条目分支。
并行工作树可能不在主签出旁边。用 `git worktree list` 确认目录和占用情况，别清空或切换别人的工作树。

## 写条目

动手写之前先读 [写作规范](../docs/mkdocs/写作规范.md) 和 [信息框](../docs/mkdocs/元数据侧边栏.md)；[脚注格式](../docs/mkdocs/脚注格式.md)、[图片和媒体](../docs/mkdocs/图片和媒体.md) 按需要查。写作规则都在那几页，这里只写步骤。

重置前先读完整旧稿、脚注、相关链接和注释，查看 Git 历史，有近期实质修订的先核对差异。
用[《国际桥牌社》](../docs/video/国际桥牌社.md)对照文风、信息框和引文格式。批量修订还要读本机交接目录的入门和核对清单。
写稿人亲自阅读适用的规则和样稿。模型可初筛来源，决定说法和引文时要回到原文。

1.  写正文，遵循写作规范。
2.  每引用一个**新来源**，运行一次存档脚本。已有来源按下文的旧条目流程处理。它会存档、把来源存进 Zotero，并打印出一行写好的脚注：

    ```sh
    uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md
    ```

3.  把打印出的脚注贴到页面底部，在正文引用处的标点后面写上脚注标签，例如 `……共 26 款。[^cad24]`。
4.  「相关链接」提示框里的外部链接也用这个脚本，加 `--related`，打印的是写法与脚注相同、但没有标签的一行。
5.  按下文「交稿检查」验收，构建并预览。

**脚注不用手写。** 新页面、新内容的来源可以直接存档，不必先问 Lia。Lia 在看某一页时说「一起存档」，只处理当时那一页。

容易出错的几条：

+   **更新旧条目**：只按现在的规范更新、重置已有条目（改格式、换脚注写法，不加新内容）时，只用条目里已有的链接（多为当时的存档快照）。没有 Lia 的特别说明，不要打开原网址，也不要对旧来源运行 `scripts/archive/archive.py`。条目是照这些快照写的，它们就是证据；原网页可能已经失效、改动或被审查，重新存档只会存下改过的版本或错误页，还会触发 archive.today 的人机验证。补写空白条目、给条目加新内容属于写新内容，照常查找、存档新来源。
+   **改写旧条目的说法**：旧页写得肯定的事不要改淡，想加「据说」「可能」之前，先把页内全部来源连起来看，只有来源互相矛盾或明显是传闻才加限定。
    来源的日期和旧页不一致时，先想是不是发生过多次：旧日期保留，新日期并列写，来源直接证明旧日期写错才改。转述来源要看上下文，不能只照当事方的说法写。
+   **完全重置条目**：逐条读脚注和相关链接的正文，核实作者、日期和说法，检查存档是否确实保存了正文。已有历史快照时，保留快照地址并把当时的内容存进 Zotero。确实缺少存档的来源，在完全重置时按上面的流程补存。不要顺手补存其它页面。能支持具体叙述的材料改作句后脚注，剩余的延伸阅读才放进相关链接。只剩标题或验证页时注明缺口，不凭标题补写事实。

## 交稿检查

1.  动笔前记下本批起点提交。写稿时把正文、来源、对应摘句和快照编号一起记在仓库外的批次依据里，核对后保留。不要写进会随网站发布的 HTML 注释。
2.  对照起点检查标题、摘要、日期、标签、旧说法、来源、引文、图片和内链。逐条看新增的「据说」「可能」「无法确认」及日期变化，结合所有相关来源判断。旧说法在快照里找不到时，先追出处。仍找不到就保留旧记录并交代其依据，不凭空删掉。只改格式时不另开原网页。
3.  重读整节，检查出处、先后和因果。复核脚注里的帖子、缩进引文和长引语，不能只比对网址。对照[写作规范的相关链接](../docs/mkdocs/写作规范.md#相关链接)区分精选链接和旧页余下的链接。看似无关的原有段落先保留原位，拿不准就记入交接。
4.  逐页检查信息框、图源、脚注、图片说明和灯箱。运行本机写法、依据、旧来源和引文检查，修完错误，人工判断提示。确认 Zotero 中的附件有正文，记录缺口。
5.  运行 `./build-preview.sh` 和 `uv run scripts/check_site.py`。多工作树用 `python3 scripts/serve-preview.py --auto`。在桌面和手机宽度查看实际页面，点开内链、脚注及返回链接，检查溢出、遮挡和图片加载。分别报告编辑核对和站点检查结果。

## 图片、视频等媒体

条目用到的图片、视频、PDF 不进仓库，放在 Cloudflare R2，地址是 `https://media.gledos.science/ggame/<路径>`，路径按条目所在的 `docs/` 目录取。工作目录是主签出同级的 `ggame-media/`（说明见那里的 README.md），rclone remote 为 `r2-gledos:media`。

1.  原图留在 `ggame-media/sources/ggame/<路径>/`，供上传的文件放进 `ggame-media/files/ggame/<路径>/`。分批协作时先在本机交接目录留存原图、转码结果和清单，预览后由协调者统一处理。
2.  图片转 JPEG XL：`./jxl_pick.py 源目录 files/ggame/<路径> --prefix ggame/<路径>/ --manifest manifest.csv`。正文截图选达到[画质要求](../docs/mkdocs/图片和媒体.md#信息框图片)的最小文件；SVG、AVIF、有损 WebP 原样保留。要不要缩小分辨率由 Lia 手动决定。信息框图片按同一节的标准单独处理。
3.  视频转 AV1 + Opus 的 WebM：`./av1_pick.py files/ggame/<路径> --base files/ggame --out files/ggame --prefix ggame/ --manifest manifest.csv`。脚本试几档 CRF，选 VMAF 不低于 93 里体积最小的；AV1 压不过原片时保留原片（码率本来就很低的旧视频常常这样）。
4.  经 Lia 授权发布媒体后，优先用工作目录里的脚本上传：`./upload.py files/ggame/<路径>`。默认不覆盖已有文件，并写入一年的缓存头；已发布的文件不要原名替换，改了就换个文件名。
5.  页面里直接写完整地址：图片 `![说明](https://media.gledos.science/ggame/…/图.jxl)`，视频 `![type:video](https://media.gledos.science/ggame/…/视频.webm)`。
6.  核对并同步 `ggame-media/manifest.csv` 到仓库的 `media/manifest.csv`，在 `media/image-sizes.csv` 登记图片宽高。检查差异，避免覆盖其它批次的记录。清单记着每个文件压缩前后的 SHA-256、大小、来源路径和压缩方案。

不支持 JPEG XL 或 AV1 的浏览器由 `docs/js/media-polyfill.js` 处理：它按需加载 jxl-rs-polyfill 和 ogv.js（放在 `media.gledos.science/lib/`，按版本号分目录）。要测试视频回退，在页面地址后加 `?polyfill=force`。

旧图床 Tebi 已经关闭。多数图片已从 Wayback Machine 找回。处理仍指向 `s3.tebi.io` 的旧链接时，先核对页面和媒体清单，找不到的原图再查 Lia 旧电脑的备份。

## 处理外部 PR

外部贡献者不必遵守写作规范，脚注也只写了标题和网址。合并前后按写作规范调整格式，对新来源运行 `scripts/archive/archive.py` 存档并换成统一的脚注。贡献者要求署名但不是通过 PR 贡献的，写在 README 末尾。

## 存档与 Zotero

### 复制一条脚注

在 macOS 运行一次 `python3 scripts/archive/install_footnote.py`，将打印出的本机 XPI 文件拖进 Zotero 10 插件管理器。
在个人文库右键点击有原网址的单条资料，选择「复制 ggame 脚注」。附件、多选和群组文库不启用这个菜单。
菜单只读取本机记录，保留已有的存档链接。粘贴到条目前核对脚注标签有没有重复。
更新脚注脚本后再运行安装命令刷新本机副本。

也可以用 `ggame-footnote 条目KEY --copy --page docs/game/Minecraft.md` 对照指定页面生成。页面已有同网址脚注时会沿用原文，想从 Zotero 重新生成就省略 `--page`。

### 补充旧记录

`archive.py` 遇到同一文件夹的相同网址时，仅补网页或文档的空标题、作者、日期和网站名或出版者。
已有内容请在 Zotero 中核实后手动修改。更新前会检查条目版本，避免覆盖同时进行的编辑。

### 选择存档方式

游戏发售日等只需核对出处的资料，可以加 `--zotero-only`。脚本仍会下载原文和附件，保存本地快照并生成脚注。它会跳过 Internet Archive 和 archive.today 的提交及旧快照查询，无需 Internet Archive 密钥。已有的存档链接仍会出现在脚注里。日后用 `footnote.py` 重新生成时也可加 `--zotero-only`，省略缺少网络存档的提示和附言。检查脚注时，注意区分报道发布日期和游戏发售日。

```sh
uv run scripts/archive/archive.py 原网址 --page docs/game/Minecraft.md --zotero-only
```

`--skip-at` 只跳过 archive.today。默认情况下，每个来源都存进本地 Zotero，并做网络存档。`scripts/archive/archive.py` 依次做这些事：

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

普通公开页面、找图和预览用单独的无窗口会话。只有需要登录或通过验证时才用 agent-browser 的 `ggame-archive` 会话（登录状态和 archive.today 的验证都留在里面；curl 和别的浏览器打开 archive.today 会遇到人机验证）。它启动时加载 `~/.agent-browser/extensions/` 里的 Zotero Connector 和 SingleFile。要登录才能看、或拦截脚本的网页（包括返回 403 的 Cloudflare 验证页），`archive.py` 会在这个窗口里打开，停在人机验证时发通知等人完成，再用 SingleFile 存成单个 HTML 文件，附进 Zotero 条目。

人工操作专用窗口前告诉 Lia，先排队，不另开、关闭或切换标签页。
遇到人机验证时，确认验证页停在专用标签页再通知 Lia，保留页面给她操作。先处理其它工作，稍后重试原先的读取或存档任务。
不要因一次验证失败而跳过后续所有来源。重试仍失败的在批次记录注明，不把验证页当作快照。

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

写法见写作规范的 [摘要](../docs/mkdocs/写作规范.md#摘要)。可以在本机使用模型辅助起草，再对照来源校读；已保存的摘要随仓库构建，CI 无需模型服务或密钥。

## 本机设置

+   `.secrets/`（不进 git）：`ia-s3.env` 放 Internet Archive 的 S3 密钥；`archive.env` 放本机常驻 Qwen 服务的地址、模型名和密钥文件路径（可选；脚本只调用已在运行的服务，不自己加载模型）。
+   Zotero 需开启「允许此计算机上的其他应用程序与 Zotero 通信」，并用 `zotero-mcp authorize-local` 授权本地写入。
+   浏览器用 [agent-browser](https://github.com/vercel-labs/agent-browser)（`brew install agent-browser && agent-browser install`），资料目录在 `~/.agent-browser/profiles/ggame-archive`。
