# 游戏和谐 Wiki

记录游戏的和谐与修改，也收录相关的规则、处罚、网站和新闻。

网站：<https://ggame.gledos.science/>

## 收录什么

-   **作品**：游戏、书刊、音乐、影视、网络迷因遭到的删改、下架和审批。
-   **平台与对象**：公司、网站、软件、运营商、技术、人物和相关活动。
-   **审查与规则**：法规和规范性文件、处罚通报、游戏审批名单、禁止名单、翻墙工具。
-   **资料与线索**：新闻存档、研究报告、专题，以及还没查清的传闻。

每个条目都在文末用脚注列出来源，来源大多附有 Internet Archive 或 archive.today 的存档链接。

## 阅读

-   在网站上浏览或搜索；首页按板块分类，每个板块列出最近更新的条目。
-   RSS 订阅：<https://ggame.gledos.science/feed_rss_updated.xml>
-   每个条目都有同名的 Markdown 文件（把网址末尾的 `.html` 换成 `.md`），全站索引见 [llms.txt](https://ggame.gledos.science/llms.txt)。

## 参与

欢迎补充条目和修正错误。写条目的流程、脚注和存档方法见 [贡献指南](CONTRIBUTING.md)，写作规范见 [docs/mkdocs/写作规范.md](docs/mkdocs/写作规范.md)。参与前请阅读 [行为准则](docs/CODE_OF_CONDUCT.md)。

## 本地构建

需要 [uv](https://docs.astral.sh/uv/)（会自动准备 Python 3.12）。在仓库根目录运行：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 serve-preview.py
```

然后打开 <http://127.0.0.1:8765/>。构建、发布和仓库结构的细节见 [维护说明](AGENTS.md)。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `docs/` | 条目正文、图片和附件 |
| `mkdocs.yml` | 站点配置（Zensical 读取） |
| `overrides/` | 页面模板（SEO、404 页） |
| `category_listing.py`、`inline_callouts.py` | 本地 Markdown 扩展：板块最近更新列表、元数据侧边栏 |
| `scripts/` | 构建后处理、站点检查、来源存档和脚注生成 |
| `.github/workflows/ci.yml` | 构建、检查并发布到 GitHub Pages |

## 许可

由 gledos Lia green 创作的内容，如果没有另外声明，均为 [CC0](LICENSE) 许可协议。
