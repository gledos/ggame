# 游戏和谐 Wiki 的协作说明

条目是 `docs/` 下的 Markdown 文件。第一次投稿可以从[贡献指南](CONTRIBUTING.md)开始。只提供线索、报告错误，无需安装工具或修改仓库。

## 先确定工作环境

在仓库内运行下面的命令。独立工作树的上级目录不一定是主签出。

```sh
G=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
git status -sb
```

+   主签出**没有** `$G/.secrets/` 时，走下方「外部贡献」流程。无需创建这个目录。
+   主签出**有** `$G/.secrets/` 且文件 `$G/.secrets/维护要求.md` 可读时，先亲自读完这份文件，再走「维护者」流程。日常开工只读这一个指定文件，不列目录，不读取或打印凭据。
+   有目录却缺少可读的维护要求时，按公开流程处理能独立完成的部分，向用户说明本机要求未加载。不要调用私人服务或发布。换机时由维护者按本机的《新机器配置》恢复。

检查现有改动、当前分支及任务范围。保留其他人的工作。推送、开 PR 或发布前确认用户已授权该项操作。

## 外部贡献

1.  读[贡献指南的「提交 PR」](CONTRIBUTING.md#提交-pr)。在 `docs/` 搜名称、别名、简繁写法，已有条目就在原页补充。先读旧稿，保留原有来源、引文和 `dateCreated`，不要顺手批量重排。
2.  新页填写 `title`、`description`、`date`、`dateCreated`，不另写一级标题。每个说法在相应句后加脚注，写来源标题和网址即可。参考[正文和来源](CONTRIBUTING.md#正文和来源)的示例。
3.  不运行 `scripts/archive/`，不需要维护者的交接资料、模型、Zotero、账号或密钥。图片、视频、PDF 在 PR 里说明出处和插入位置，不提交媒体文件。维护者的详细写作规范只供参考。
4.  完成下方公共检查，用[PR 模板](.github/pull_request_template.md)交代改动、检查和署名。协助用户时先交付本地结果，未经授权不要发送。

## 维护者

1.  读[维护者工作流程](.github/LIA-WORKFLOW.md)，按其中的[按任务读](.github/LIA-WORKFLOW.md#按任务读)决定还要读什么。写稿、交稿检查、存档和媒体都从那里进入。
2.  规则只有一个出处，见[规则写在哪里](.github/LIA-WORKFLOW.md#规则写在哪里)。Lia 提出新要求时，按[增改规则](.github/LIA-WORKFLOW.md#增改规则)写进出处，不要只存进自己的记忆或交接。
3.  识图、OCR、翻译和外部材料初筛，按 [eco 开关](.github/LIA-WORKFLOW.md#eco-开关)用本机 Qwen 或子 agent。规则、样稿、旧稿和关键原文亲自读，事实判断和写作由写稿者负责。

## 公共检查

在仓库根目录运行前两条命令，均通过后再预览。第三条会启动本地服务。

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py --auto
```

打开打印的网址，检查改过的页面、内链、脚注及返回链接。PR 的 CI 也会运行前两条命令。遇到问题见[检查](CONTRIBUTING.md#检查)。

## 修改网站本身

改模板、本地扩展、构建脚本、`mkdocs.yml`、CI 或托管配置之前，先读[维护说明](MAINTAINING.md)，再按开头的表读对应的那一份。只改网站时无需执行条目写稿流程。
