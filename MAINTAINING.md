# 维护说明

游戏和谐 Wiki 的构建、模板、SEO 和发布等技术细节。修改模板、本地扩展、构建脚本、`mkdocs.yml` 或 CI 时阅读。写条目的要求见 [贡献指南](CONTRIBUTING.md)。

## 构建和预览

正文位于 `docs/`。站点使用 Zensical Modern，继续从 `mkdocs.yml` 读取配置。Python 版本为 3.12。直接依赖写在 `requirements.in`，`requirements.txt` 锁定构建用到的版本。升级时按锁文件顶部的命令重新生成，并检查首页、中文锚点、标签页和搜索。在仓库根目录运行：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py
```

构建脚本使用 uv 创建隔离环境，并为本地 Markdown 扩展 `extensions/category_listing.py`、`extensions/inline_callouts.py` 设置导入路径。静态文件生成于 `site/`。预览地址是 <http://127.0.0.1:8765/>。用一个不存在的深层地址可以测试自定义 404；预览服务应返回 HTTP 404 并显示 `overrides/404.html` 的内容。修改源文件后重新构建，再刷新预览。

`mkdocs.yml` 末尾的「试过但没有采用的设置」注释记着以前试用过的插件和扩展，不参与构建。停用某个设置时，把它移到那里并写明原因，不要留在正文中间注释掉。

## 页面、搜索和导航

新页面开头必填的字段、草稿（文件名以 `_` 开头）的写法见写作规范的「页面开头的字段」。站点默认描述和作者署名在 `mkdocs.yml`，页面级字段优先。摘要也会出现在板块的「最近更新」卡片里；怎么写摘要见 [Lia 的工作流程](.github/LIA-WORKFLOW.md#搜索摘要)。

验证脚本逐条读取 sitemap，检查生成的 HTML、canonical 和摘要。站内搜索的收录设置与网页的 description 分开维护：超过 1000 字的 `rule` 提示框由 `extensions/inline_callouts.py` 自动排除，不必给整页写 `search: exclude`。新增文章宜保留既有的 `.html` 路径和中文标题锚点。板块页的最近更新列表由 `extensions/category_listing.py` 读取条目元数据生成，导航保留 `navigation.prune`。

左侧导航由 awesome-nav 根据 `docs/.nav.yml` 生成：文件夹显示为其 `index.md` 的 `title`，顶层顺序与首页「板块分类」的分组一致。新增顶层板块文件夹时要同时加入 `.nav.yml` 和首页的板块卡片。

## SEO 和元数据侧边栏

`overrides/main.html` 生成标题、Open Graph / Twitter Card 和 JSON-LD（首页 WebSite，其余页面 Article 与面包屑）。页面可在 front matter 写 `seo_title` 整句覆盖标题。Zensical 的模板引擎是 minijinja：没有 `page.is_homepage`、`page.is_index`，也不能调用字符串方法（`.split()`、`.count()`），判断页面类型用 `page.url` 和过滤器。分享封面是 `docs/og-cover.png`（1200×630），像素画源文件在 `art/og-cover.px.js`。构建后 `scripts/sitemap_lastmod.py` 按 `date` 给 sitemap 写入 `lastmod`，`scripts/homepage_canonical.py` 把首页的 canonical 和 sitemap 地址改为站点根目录。RSS 和 JSON Feed 输出全文（`mkdocs.yml` 的 `abstract_chars_count: -1`，不加 `utm_` 参数）；构建后 `scripts/feed_fulltext.py` 把条目正文里的站内相对地址改成完整网址，并删除 HTML 注释，`scripts/check_site.py` 会检查这两点。正文没有标题的页面由 `overrides/partials/content.html` 用 `title` 补出 h1，正文里不要再写一级标题。为 SEO 处理过的条目在 front matter 后留有 `<!-- 2026-12-07 SEO：… -->` 注释，说明改了什么、哪些正文待补充。

元数据侧边栏写作 `> [!summary inline end]+ 条目名称`（标题是条目的名字，不写「元数据」），字段和写法见 [元数据侧边栏](docs/mkdocs/元数据侧边栏.md)。本地扩展 `extensions/inline_callouts.py` 将它转换为 Modern 的右侧提示框；`+` 默认展开，`-` 默认收起，窄屏由主题排回正文，下方的提示框会绕开侧边栏排版（样式在 `docs/css/base.css`）。2026-12-17 已把旧页面的「元数据」框统一改成侧边栏（嵌套在其它提示框里的除外）。修改提示框渲染时，可用《永劫无间》《遊戲軟體分級管理辦法》检查标题、折叠、绕排、图片脚注和代码块。

## 图片、视频和 PDF

条目里的媒体文件放在 Cloudflare R2，地址为 `https://media.gledos.science/ggame/…`，仓库里不再有 `docs/src/`，新放进去的文件会被 `scripts/check_site.py` 报错。上传流程和压缩脚本见 [Lia 的工作流程](.github/LIA-WORKFLOW.md) 的「图片、视频等媒体」，每个文件压缩前后的哈希记在 `media/manifest.csv`。图片是 JPEG XL，视频是 AV1 + Opus 的 WebM（原片码率很低、AV1 压不过的保留 MP4）。`docs/js/media-polyfill.js` 在浏览器不支持时按需加载 jxl-rs-polyfill 和 ogv.js，两者按版本号放在 `media.gledos.science/lib/`；升级时上传新版本目录，再改脚本里的版本号。

正文链接旁的小图标（常见网站、文件类型、外链箭头）在 `docs/css/external_link_icon.css`，由 `scripts/link_icons.py` 生成：图标取自 Zensical 自带的图标库，要加网站或换图标，改脚本里的 `SITES`、`FILES` 再运行 `uv run scripts/link_icons.py`，不要直接改 CSS。它同时更新「外部链接符号」页里的演示表。

致谢页的「参与者」由 `scripts/contributors.py` 在构建最后写入：从 GitHub API 取仓库参与者，头像下载到 `site/assets/contributors/`，读者打开页面时不连接 GitHub。CI 给它传 `GITHUB_TOKEN`；取不到名单时保留页面里原有的链接卡片，构建不会失败。

## 合并进来的大型文档分站

2026-12-17 起，原分站 ggame-large-document（gld.gledos.science）的内容并入本站：`docs/punish/APP侵害用户权益专项整治行动/`（工信部侵害通报与下架通报）和 `docs/allowlist/游戏审批结果/`（国产网络游戏审批信息）。这些页面 front matter 后留有 `<!-- 2026-12-17 合并：… -->` 注释，记着原地址和改动。Zensical 的搜索索引对单个小节有约 128 KB 的上限，超出时构建直接失败：审批名单这类大表格要按小节拆开（2017年8、9月已每 250 项分一个 `###` 小节），不要整页排除搜索，否则搜不到游戏名。分站仓库只负责把旧链接跳到这里，新内容请写在本仓库。

## Markdown 阅读入口

构建时，Zensical 的 `llmstxt` 配置从已渲染的页面生成公开 Markdown。构建脚本将完整条目索引保存为 `llms-pages.txt`，再为 `llms.txt` 写入简短的板块入口。HTML 页头通过 `describedby` 和 `alternate` 提供索引和当前页 Markdown 的地址。`docs/robots.txt` 声明生产站点地图，注释中的索引地址供直接阅读。

## 正式发布

生产域名为 `ggame.gledos.science`。首次切换到 Zensical 时，用有 gledos 仓库管理权限的账号，在 GitHub 仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**，核对自定义域名。切换前的发布来源是 `gh-pages` 分支根目录。只做本地预览时无需更改远端设置。

`.github/workflows/ci.yml` 对发往 `master` 的 PR 执行构建和产物检查。在 `master` 上推送或手动运行工作流会构建、检查、上传 `site/`，再由 `github-pages` 环境部署同一份产物。发布后检查自定义域名的首页、普通条目、旧链接重定向、搜索和真实 404。发现回归时可在 `master` 撤销问题变更并重新部署。如需退回迁移前的静态版本，可将 Pages 来源切回保留的 `gh-pages` 分支根目录。
