# 游戏和谐 Wiki

记录游戏的和谐与修改，也收录相关的规则、处罚、网站和新闻。

网站：<https://ggame.gledos.science/>

## 收录范围

+   **作品**：游戏、书刊、音乐、影视、网络迷因遭到的删改、下架和审批。
+   **平台与对象**：公司、网站、软件、运营商、技术、人物和相关活动。
+   **审查与规则**：法规和规范性文件、处罚通报、游戏审批名单、禁止名单、翻墙工具。
+   **资料与线索**：新闻存档、研究报告、专题，以及还没查清的传闻。

每个条目都在文末用脚注列出来源，来源大多附有 Internet Archive 或 archive.today 的存档链接。

## 阅读

+   在网站上浏览或搜索；首页按板块分类，每个板块列出最近更新的条目。
+   RSS 订阅：<https://ggame.gledos.science/feed_rss_updated.xml>
+   每个条目都有同名的 Markdown 文件（把网址末尾的 `.html` 换成 `.md`），全站索引见 [llms.txt](https://ggame.gledos.science/llms.txt)。

## 参与

欢迎提供线索、补充条目和修正错误。不必自己写 Markdown，也不必在本地构建网站，用下面任何一种方式告诉我就行：

+   GitHub 仓库的 [issues](https://github.com/gledos/ggame/issues)
+   邮箱：<gledos.lia@gmail.com>
+   Telegram：[@gledos_green](https://t.me/gledos_green)

附上来源链接（新闻、公告、截图等）会让整理快很多。

想直接修改条目，可以提交 GitHub PR。只要遵守 [行为准则](docs/CODE_OF_CONDUCT.md)，写清楚内容、附上来源链接就行。

[写作规范](docs/mkdocs/写作规范.md) 是 Lia 给自己定的规范，**提交 PR 不必遵守**。合并时 Lia 可能会稍微调整格式，让它和其它条目一致。PR 的具体要求见 [贡献指南](CONTRIBUTING.md)。

### 署名

通过 GitHub PR 贡献时，提交记录会带上你的 GitHub 用户名，显示在仓库的 Contributors 区域，这是最好的署名方式。

通过 issues、邮件或 Telegram 贡献时，请说明是否需要署名，以及用什么名字或链接。这些署名会写在本文末尾。

## 本地构建

需要 [uv](https://docs.astral.sh/uv/)（会自动准备 Python 3.12）。在仓库根目录运行：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py
```

然后打开 <http://127.0.0.1:8765/>。构建、发布和仓库结构的细节见 [维护说明](MAINTAINING.md)。

## 仓库结构

| 路径                                        | 内容                                               |
| ------------------------------------------- | -------------------------------------------------- |
| `docs/`                                     | 条目正文、图片和附件                               |
| `mkdocs.yml`                                | 站点配置（Zensical 读取）                          |
| `overrides/`                                | 页面模板（SEO、404 页）                            |
| `extensions/`                               | 本地 Markdown 扩展：板块最近更新列表、元数据侧边栏 |
| `scripts/`                                  | 构建后处理和站点检查                               |
| `scripts/archive/`                          | Lia 本机用的来源存档、Zotero 和脚注生成            |
| `maintaining/`                              | 各组件和发布的维护说明，从 `MAINTAINING.md` 查 |
| `.github/workflows/ci.yml`                  | 构建、检查并发布到 Cloudflare                    |

## 许可

由 gledos Lia green 创作的内容，如果没有另外声明，均为 [CC0](LICENSE) 许可协议。
