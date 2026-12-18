# 贡献指南

欢迎来到 ggame 的世界！本文档作为基本指南来为您指引如何向 ggame 进行贡献。如果您发现文档中有错误或缺失的内容，请向 ggame 首页的联系方式进行联系。

确保同意遵守 [行为准则](https://github.com/gledos/ggame/blob/master/docs/CODE_OF_CONDUCT.md) 就好。

下面的流程、写作规范和存档方法是 Lia 自己写条目时的做法，**提交 PR 不必照做**：写清楚内容、附上来源链接就行，合并时 Lia 可能会稍微调整格式。不想写 Markdown 的话，也可以用 issues、邮件或 Telegram 告诉 Lia，见 [README 的「参与」](README.md#参与)。

构建、预览和发布等技术细节见 [维护说明](AGENTS.md)。

## 写一篇条目的流程

1. 写正文，遵循 [写作规范](docs/mkdocs/写作规范.md)。
2. 每引用一个来源，运行一次存档脚本。它会存档、把来源存进 Zotero，并打印出一行写好的脚注：

    ```sh
    uv run scripts/archive.py 原网址 --page docs/路径/页面.md
    ```

3. 把打印出的脚注贴到页面底部，在正文引用处的标点后面写上脚注标签，例如 `……共 26 款。[^cad24]`；标签后面还有文字时加一个空格，见写作规范的「脚注标签的位置」。
4. 「相关链接」提示框里的外部链接也用这个脚本，加 `--related`，打印的是写法与脚注相同、但没有标签的一行。
5. 构建并预览，检查页面和脚注的显示。

**脚注不用手写。** 写作规范里的「脚注格式」是脚本遵循的规则，用来读懂、检查脚本的输出，或者在脚本用不了时手写。

## 写作规范

写作规范放在网站的 mkdocs 文件夹里，和其它建站心得放在一起：

+   [写作规范](docs/mkdocs/写作规范.md)：采用的通用写作律法模块、页面结构、脚注标签的位置、脚注格式。
+   [元数据侧边栏](docs/mkdocs/元数据侧边栏.md)：侧边栏的写法、各类条目的字段、GFW 状态。

## 存档与 Zotero

每个来源都存进本地 Zotero，并做网络存档。`scripts/archive.py` 依次做这些事：

1. 用 Internet Archive 的 API 存档。
2. 下载原网页和存档，比较正文，确认存到的不是验证页、登录页或空白页；拿不准时交给本机的 Qwen 服务判断。
3. Internet Archive 存不了或存不全时，在 agent-browser 的浏览器窗口里提交 archive.today。遇到人机验证会发通知，需要人在窗口里完成。
4. 在 Zotero 建文件夹和条目，加本地快照（网页或 PDF）和存档链接。
5. 打印脚注。

自动识别的作者、网站、日期会列在输出里，不对时加 `--author`、`--site`、`--date`、`--title` 重跑；已经建立的条目和链接不会重复建立。

### 网络存档

+   以 Internet Archive 为主；Archive Today 只在 Internet Archive 存不了或存不全时使用。
+   两种都存不了的网站，只存 Zotero，并记入 [`scripts/archive_unavailable.txt`](scripts/archive_unavailable.txt)，以后不再尝试。只有一种存不了时，也记下来，注明是哪一种（例如微信公众号文章只能存 Archive Today）。

### Zotero 文件夹

本地 Zotero 的 `ggame_mac` 文件夹对应 `docs/`，子文件夹与页面路径一致，脚本会自动建立：

| 页面                                              | Zotero 文件夹                          |
| ------------------------------------------------- | -------------------------------------- |
| `docs/game/Steam.md`                              | `ggame_mac/game/Steam`                 |
| `docs/game/index.md`                              | `ggame_mac/game/index`                 |
| `docs/punish/涉诈情况突出APP通报/2026年第四批.md` | `ggame_mac/punish/涉诈情况突出APP通报` |

普通条目各建一个文件夹；板块的 `index.md` 也建文件夹；同一系列里只有一两个页面的条目（例如各批次的通报），来源放在系列文件夹里，用 `--zotero-folder punish/涉诈情况突出APP通报` 指定。

每个来源一个 Zotero 条目：字段有标题、作者、日期、网站名或出版者、原网址、访问日期；附件是本地快照和存档链接（标题为 `Internet Archive`、`Archive Today`、`Archive Today（短链）`）。网页的附件（例如通报附带的 PDF）单独建条目，放在同一文件夹。推文、动态等没有标题的内容，条目类型用「论坛帖子」，脚注会用「」。

已经在 Zotero 里的条目，可以只生成脚注：

```sh
uv run scripts/footnote.py 条目KEY [--attach 附件条目KEY …] --page docs/路径/页面.md
```

### 本机设置

+   `.secrets/`（不进 git）：`ia-s3.env` 放 Internet Archive 的 S3 密钥；`archive.env` 放本机常驻 Qwen 服务的地址、模型名和密钥文件路径（可选；脚本只调用已在运行的服务，不自己加载模型）。
+   Zotero 需开启「允许此计算机上的其他应用程序与 Zotero 通信」，并用 `zotero-mcp authorize-local` 授权本地写入。
+   浏览器用 [agent-browser](https://github.com/vercel-labs/agent-browser)（`brew install agent-browser && agent-browser install`），资料目录在 `~/.agent-browser/profiles/ggame-archive`。
