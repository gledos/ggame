# 贡献指南

欢迎来到 ggame 的世界！提供线索、补充条目、修正错误都很欢迎。参与前请阅读 [行为准则](docs/CODE_OF_CONDUCT.md)。

有两种参与方式：

+   **告诉 Lia**：在 GitHub 仓库的 [issues](https://github.com/gledos/ggame/issues)、邮件或 Telegram 里说明内容，附上来源链接。联系方式见 [README 的「参与」](README.md#参与)。不用写 Markdown，也不用构建网站。
+   **提交 GitHub PR**：直接修改条目，按下面的要求做。

## 提交 PR

[写作规范](docs/mkdocs/写作规范.md) 是 Lia 给自己定的规范，**提交 PR 不必遵守**；合并时 Lia 可能会稍微调整格式，让它和其它条目一致。只有下面几条是必须的，大多由 CI 检查。

### 放在哪里

条目放在 `docs/` 下对应板块的文件夹里，例如游戏放 `docs/game/`，法规放 `docs/rule/`。板块列表见 [`docs/.nav.yml`](docs/.nav.yml)，拿不准时参考同类的已有条目。文件名用条目名称，空格换成 `_`。新文件放进已有文件夹后会自动出现在左侧导航里。

文件名以 `_` 开头的页面是草稿，不会发布到网站上。

**先搜一下有没有已有条目**：在 `docs/` 里搜条目名称（例如 `grep -rl 黑神话 docs`），注意简繁、空格和标点的不同写法。已经有条目时，在原页面里补充一节，不要另建一页。

### 页面开头的字段

每页开头写 YAML front matter：

```yaml
---
title: "战地4"
description: "DICE 开发、EA 发行的第一人称射击游戏。《中国国防报》刊文指其抹黑中国，文化部随后将其定性为违法游戏。"
date: "2026-12-17T17:30:00"
dateCreated: "2026-12-17T17:30:00"
---
```

+   `title`：条目名称。网站会用它生成页面标题，正文里不要再写一级标题（`# 标题`）。
+   `description`：一两句中文摘要，先说这是什么，再说本页记录了什么。不写 Markdown，**全站不能和别的页面重复**。它会显示在搜索结果、分享卡片和「最近更新」里。
+   `date`：最后更新时间；`dateCreated`：创建时间。格式为 `"YYYY-MM-DDTHH:MM:SS"`，用北京时间。修改已有条目时，只在补充或修正内容时更新 `date`，不改 `dateCreated`；补充的内容重要时，顺便在 `description` 里提一句。其余可选字段见 [写作规范](docs/mkdocs/写作规范.md#页面开头的字段)。

### 正文和来源

按时间顺序写清楚发生了什么、什么时候、谁说的。每个说法都附来源，用 Markdown 脚注写来源的标题和网址就行：

```markdown
2013年12月，《中国国防报》刊文批评该游戏。[^1]

[^1]: [《战地4》抹黑中国](https://example.com/…)
```

+   脚注标签用页面里不重复的名字就行（例如 `[^1]`、`[^approval]`），脚注定义放在页面末尾。
+   来源没写清楚的（例如具体日期），就写「具体日期不明」或者不写，不要推测。
+   页面里的「〔待续〕」等占位可以直接换成新内容。
+   **图片、视频、PDF 等文件不要放进仓库**。在 PR 说明里附上文件或下载地址，写明要放在页面哪里；Lia 会转换格式、上传到 media.gledos.science，再把链接写进页面。

来源的网络存档、Zotero 整理和统一的脚注格式由 Lia 合并时处理，不用自己做。不要运行 `scripts/archive/` 里的脚本：它们要用 Lia 本机的 Zotero 和密钥。

### 检查

在仓库根目录运行（需要 [uv](https://docs.astral.sh/uv/)）：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py
```

前两条命令（构建和检查）都通过后，用第三条启动预览，打开 <http://127.0.0.1:8765/> 看看页面。PR 的 CI 会运行同样的检查。

### PR 说明

照 PR 模板填写改了什么、检查结果和署名。正文脚注里已有的来源无需在 PR 说明中重复列出，尚未放入条目的素材或补充资料可以按需要附链接。
PR 合并后，你的 GitHub 用户名会出现在仓库的 Contributors 区域。

## 参考

+   [写作规范](docs/mkdocs/写作规范.md)、[信息框](docs/mkdocs/元数据侧边栏.md)、[脚注格式](docs/mkdocs/脚注格式.md)、[图片和媒体](docs/mkdocs/图片和媒体.md)：Lia 写条目时用的规范，想写得和现有条目一致时可以参考。
+   [维护说明](MAINTAINING.md)：模板、构建脚本和发布的技术细节，修改网站本身时阅读。
+   [.github/LIA-WORKFLOW.md](.github/LIA-WORKFLOW.md)：Lia 本机的写作、存档和 Zotero 流程，其他人不用照做。
