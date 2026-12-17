# 贡献指南

欢迎来到 ggame 的世界！本文档作为基本指南来为您指引如何向 ggame 进行贡献。如果您发现文档中有错误或缺失的内容，请向 ggame 首页的联系方式进行联系。

确保同意遵守 [行为准则](https://github.com/gledos/ggame/blob/master/docs/CODE_OF_CONDUCT.md) 就好。

构建、预览和发布等技术细节见 [维护说明](AGENTS.md)。

## 写一篇条目的流程

1. 写正文，遵循下面的「写作规范」。
2. 每引用一个来源，运行一次存档脚本。它会存档、把来源存进 Zotero，并打印出一行写好的脚注：

    ```sh
    uv run scripts/archive.py 原网址 --page docs/路径/页面.md
    ```

3. 把打印出的脚注贴到页面底部，在正文引用处写上脚注标签，例如 `……共 26 款。[^cad24]`。
4. 构建并预览，检查页面和脚注的显示。

**脚注不用手写。** 下文「脚注格式」是脚本遵循的规则，用来读懂、检查脚本的输出，或者在脚本用不了时手写。

## 写作规范

正文遵循 [通用写作律法](https://github.com/saveweb/general-writing-laws)（下称《律法》）的以下模块：

| 模块      | 内容                                             |
| --------- | ------------------------------------------------ |
| GWLM 2-1  | 书写系统空间核心规则：标点符号跟随所在语言       |
| GWLM 2-2  | 词间距修补：中文与英文、数字之间加空格           |
| GWLM 2-3  | 作品名修补：作品名按原语言的书名写法             |
| GWLM 2-6  | 外来语修补                                       |
| GWLM 2-8  | 专有名词修补：照官方写法，例如「QQ音乐」不加空格 |
| GWLM 3-1  | 简体中文标点符号以 GB/T 15834 为准               |
| GWLM 16-9 | Markdown Attribute List                          |
| GWLM 18-1 | 单层书名号：作品名里再出现作品名时，里层用〈〉   |
| GWLM 18-2 | 弯引号“”‘’换成直角引号「」『』                   |
| GWLM 18-3 | 半角斜杠 / 换成全角斜杠 ／                       |

日期写作 ISO 8601：`2026-12-17`。只知道年月时写 `2026-12`，只知道年份时写 `2026`。

正文结构、图片、元数据侧边栏等规范还在整理中。

## 脚注格式

脚注由 `scripts/archive.py`（或只读 Zotero 的 `scripts/footnote.py`）生成，一般不需要手写。生成的脚注长这样：

```markdown
[^cad24]: 工业和信息化部网络安全管理局, 《[关于涉诈情况突出APP的通报（2026年第四批）](https://www.miit.gov.cn/…/art_f708e39a0e964c158be79091ee1cad24.html)》, 工业和信息化部, 2026-12-16.（参照 2026-12-17, [Internet Archive](https://web.archive.org/web/20261217052849/https://www.miit.gov.cn/…)）
```

读法：作者, 《标题》（链接到原网址）, 网站, 发布日期.（参照日期, 存档链接）。以下是格式细则。

### 各部分

```markdown
[^标签]: 作者, 《[标题](原网址)》, 网站／栏目, 发布日期.（参照 参照日期, [Internet Archive](存档地址), [Archive Today](完整存档地址 "短存档地址")）
```

| 部分          | 写法                                                                                                                                       |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| 标签          | 见下方「标签」一节。                                                                                                                       |
| 作者          | 个人、机构或账号的名称。没有作者时，连同后面的逗号一起省略。                                                                               |
| 标题          | 有标题的文章、作品用《》；推文、动态等没有标题的内容用「」摘录开头，过长时以「……」截断。标题里的书名号改为〈〉。标题保持原文，不翻译。 |
| 原网址        | 标题链接到原网址，不链接存档。                                                                                                             |
| 网站／栏目    | 网站对外显示的名称，不写域名。需要写平台和账号或栏目时，用全角 ／ 隔开，例如「微信公众号／新华社」。                                       |
| 发布日期      | 见「写作规范」的日期写法。                                                                                                                 |
| 括号          | 全角括号，括号前后不加空格，括号后不加句号。括号内以「参照 日期」开头，接着是存档链接（通常只有 Internet Archive），以半角逗号分隔。       |
| 参照日期      | 阅读或存档的日期。                                                                                                                         |
| Archive Today | 链接写完整地址（`https://archive.today/时间戳/原网址`），短地址（`https://archive.today/短码`）写在链接标题里，两者都保留。               |

只存到一种网络存档时，只写那一种。两种都存不了时，括号里只写参照日期，并在后面加附言：

```markdown
[^xxxxx]: 作者, 「[微博正文开头……](https://weibo.com/…)」, 新浪微博, 2026-12-17.（参照 2026-12-17）附言：无法保存到 Internet Archive 或 Archive Today。
```

附言统一以「附言：」开头，写在括号后面。不需要注明 PDF 等文件格式，站点会按链接给出文件类型图标。

### 附件

网页带有附件（一般 1～3 个）时，附件并入网页的脚注，不另起一条。附件是网页的一部分，按 GWLM 18-1 用〈〉，写在括号后面，以「附件：」开头，附件的括号里只写存档链接。生成时用 `--attach 附件网址 --attach-title 附件标题`。

只有一个附件时直接接在后面：

```markdown
…（参照 2026-12-17, [Internet Archive](…)）附件：〈[涉诈情况突出的APP名单（2026年第四批）、已处置的APP名单](….pdf)〉（[Internet Archive](…)）
```

有多个附件时，每个附件前加 `<br>`，显示时各占一行，源码仍保持一行：

```markdown
…（参照 2026-12-17, [Internet Archive](…)）附件：<br>〈[附件一](….pdf)〉（[Internet Archive](…)）<br>〈[附件二](….pdf)〉（[Internet Archive](…)）
```

### 标签

1. 取原网址的最后一段（去掉 `.html` 等扩展名），只保留字母和数字，取最后 5 个字符，例如 `art_f708e39a0e964c158be79091ee1cad24.html` 得 `[^cad24]`。
2. 同一页已有同名标签、而来源不同时，延长到 6 个字符，仍重复就继续延长。
3. 同一来源在同一页已有脚注时，沿用原来的标签，不新建脚注。

脚本会自动完成这三步。

### 旧脚注

上面的格式从 2026-12-17 起用于新内容。之前的脚注有多种写法（存档链接放在标题上、括号是半角等），暂不批量修改。

## 存档与 Zotero

每个来源都存进本地 Zotero，并做网络存档。`scripts/archive.py` 依次做这些事：

1. 用 Internet Archive 的 API 存档。
2. 下载原网页和存档，比较正文，确认存到的不是验证页、登录页或空白页；拿不准时交给本机的 Qwen 服务判断。
3. Internet Archive 存不了或存不全时，在 agent-browser 的浏览器窗口里提交 archive.today。遇到人机验证会发通知，需要人在窗口里完成。
4. 在 Zotero 建文件夹和条目，加本地快照（网页或 PDF）和存档链接。
5. 打印脚注。

自动识别的作者、网站、日期会列在输出里，不对时加 `--author`、`--site`、`--date`、`--title` 重跑；已经建立的条目和链接不会重复建立。

### 网络存档

-   以 Internet Archive 为主；Archive Today 只在 Internet Archive 存不了或存不全时使用。
-   两种都存不了的网站，只存 Zotero，并记入 [`scripts/archive_unavailable.txt`](scripts/archive_unavailable.txt)，以后不再尝试。只有一种存不了时，也记下来，注明是哪一种（例如微信公众号文章只能存 Archive Today）。

### Zotero 文件夹

本地 Zotero 的 `ggame_mac` 文件夹对应 `docs/`，子文件夹与页面路径一致，脚本会自动建立：

| 页面                                             | Zotero 文件夹                          |
| ------------------------------------------------ | -------------------------------------- |
| `docs/game/Steam.md`                             | `ggame_mac/game/Steam`                 |
| `docs/game/index.md`                             | `ggame_mac/game/index`                 |
| `docs/punish/涉诈情况突出APP通报/2026年第四批.md` | `ggame_mac/punish/涉诈情况突出APP通报` |

普通条目各建一个文件夹；板块的 `index.md` 也建文件夹；同一系列里只有一两个页面的条目（例如各批次的通报），来源放在系列文件夹里，用 `--zotero-folder punish/涉诈情况突出APP通报` 指定。

每个来源一个 Zotero 条目：字段有标题、作者、日期、网站名或出版者、原网址、访问日期；附件是本地快照和存档链接（标题为 `Internet Archive`、`Archive Today`、`Archive Today（短链）`）。网页的附件（例如通报附带的 PDF）单独建条目，放在同一文件夹。推文、动态等没有标题的内容，条目类型用「论坛帖子」，脚注会用「」。

已经在 Zotero 里的条目，可以只生成脚注：

```sh
uv run scripts/footnote.py 条目KEY [--attach 附件条目KEY …] --page docs/路径/页面.md
```

### 本机设置

-   `.secrets/`（不进 git）：`ia-s3.env` 放 Internet Archive 的 S3 密钥；`archive.env` 放本机常驻 Qwen 服务的地址、模型名和密钥文件路径（可选；脚本只调用已在运行的服务，不自己加载模型）。
-   Zotero 需开启「允许此计算机上的其他应用程序与 Zotero 通信」，并用 `zotero-mcp authorize-local` 授权本地写入。
-   浏览器用 [agent-browser](https://github.com/vercel-labs/agent-browser)（`brew install agent-browser && agent-browser install`），资料目录在 `~/.agent-browser/profiles/ggame-archive`。
