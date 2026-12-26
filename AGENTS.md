# 给 agent 的说明

这是 [游戏和谐 Wiki](https://ggame.gledos.science/) 的源文件仓库：条目是 `docs/` 里的 Markdown，用 Zensical 生成静态网站，由 Cloudflare 托管（见维护说明）。

## 先确认你在谁的电脑上

看仓库根目录里有没有 `.secrets/` 文件夹。如果当前目录是 git 工作树，看的是主签出：运行 `git rev-parse --path-format=absolute --git-common-dir`，它的上一级文件夹就是主签出。

+   **有**：你在维护者 Lia 的电脑上。先按本机指引读取主签出的 `.secrets/维护要求.md`（如有，只读这个文件，不遍历目录），再读 [.github/LIA-WORKFLOW.md](.github/LIA-WORKFLOW.md)。维护者按该流程写稿、验收和存档。下文的免存档要求适用于外部贡献者。
+   **没有**：你在帮其他人贡献。按本文和 [贡献指南](CONTRIBUTING.md) 做，**不要**照 .github/LIA-WORKFLOW.md 做：那是 Lia 本机的流程，要用她的密钥、Zotero 和浏览器会话。

## 构建和检查

需要 [uv](https://docs.astral.sh/uv/)。在仓库根目录运行：

```sh
./build-preview.sh            # 生成 site/
uv run scripts/check_site.py  # 检查摘要、canonical、站点地图
python3 scripts/serve-preview.py      # 预览 http://127.0.0.1:8765/
```

PR 的 CI 运行同样的构建和检查。前两条命令都通过，再交给用户提交；第三条只用于在浏览器里预览。

## 写条目

先读 [贡献指南](CONTRIBUTING.md) 的「提交 PR」，它列出了所有硬性要求。最重要的几条：

+   动手前先在 `docs/` 里搜一下条目名称，已有条目就在原页面里补充，不要另建一页。

+   每页开头的 front matter 写 `title`、`description`、`date`、`dateCreated`。`description` 是一两句中文摘要，全站不能重复，检查脚本会核对。
+   每个说法附来源：用 Markdown 脚注写来源的标题和网址即可，不用存档。
+   正文不写一级标题（`# 标题`），网站用 `title` 自动生成。

不要做的事：

+   不要运行 `scripts/archive/` 里的脚本（存档、脚注、Zotero）。它们要用 Lia 本机的 Zotero 和密钥，也会往公共存档服务提交网页。`scripts/` 下其它脚本是构建和检查用的。
+   不要按 [写作规范](docs/mkdocs/写作规范.md) 批量改写已有条目。写作规范是 Lia 给自己定的，合并时她会调整格式。
+   不要改已有条目的 `dateCreated`；只在补充或修正内容时更新 `date`。
+   推送、开 PR 之前，先征得你的用户同意。

## 修改网站本身

改模板（`overrides/`）、本地扩展（`extensions/category_listing.py`、`extensions/inline_callouts.py`）、构建脚本、`mkdocs.yml` 或 CI 之前，先读 [维护说明](MAINTAINING.md)。
