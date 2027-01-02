# 维护说明

游戏和谐 Wiki 的构建、模板、SEO 和发布等技术细节。修改模板、本地扩展、构建脚本、`mkdocs.yml` 或 CI 时阅读。写条目的要求见 [贡献指南](CONTRIBUTING.md)。

想了解网站过去遇到过什么问题、为什么改变做法，见[网站技术史](maintaining/网站技术史.md)。

## 改什么，读哪份

做跨浏览器性能、视觉或图片回归时，先按[浏览器测试](maintaining/浏览器测试.md)选版本并确认解码方式。其余只读要改的那一份。改了组件的行为，同时更新那一份里的说明；没有合适的文件时再新建，并登记到这里。

| 要改的 | 说明 |
| --- | --- |
| 跨浏览器性能、视觉、图片回归及报告模板 | [浏览器测试](maintaining/浏览器测试.md) |
| 配色、字号、圆角、按钮、[数值滑块](maintaining/外观.md#数值滑块)、目录、阅读设置、代码字体、链接图标、站标和网站图标 | [外观](maintaining/外观.md) |
| 首页、最近更新、板块条目清单、标签页 | [首页和列表](maintaining/首页和列表.md) |
| 信息框、背景说明、时间线筛选、黑幕、[阅读黑幕与构建时加密](maintaining/条目组件.md#阅读黑幕)、单页专用组件、排版测试页 | [条目组件](maintaining/条目组件.md) |
| 图片排版、图片查看器、对比滑块、视频和音频播放器 | [图片和媒体](maintaining/图片和媒体.md) |
| 横幅、分享卡的设计和制作 | [横幅和分享卡](maintaining/横幅.md) |
| 搜索框、索引、同义词 | [搜索](maintaining/搜索.md) |
| 刷新和换页、转场、侧栏、翻译、读屏、存档回放 | [页面加载和导航](maintaining/页面加载和导航.md) |
| Zensical 或 zensical-ui 的版本 | [升级 Zensical](maintaining/升级Zensical.md) |
| 构建步骤、`scripts/sitebuild/`、测试 | [构建流水线](maintaining/构建流水线.md) |
| 搜索资料、读网页和存档的脚本：为什么这样设计，试过什么 | [资料检索和存档](maintaining/资料检索和存档.md) |
| 规则写在哪里、怎么增改，处理外部 PR | [规则和协作](maintaining/规则和协作.md) |
| CI、部署、Cloudflare 设置、缓存和重定向 | [发布](maintaining/发布.md) |

## 构建和预览

正文位于 `docs/`。站点使用 Zensical Modern，继续从 `mkdocs.yml` 读取配置。Python 版本为 3.12。直接依赖写在 `requirements.in`，`requirements.txt` 锁定构建用到的版本。升级时按锁文件顶部的命令重新生成，再按[升级 Zensical](maintaining/升级Zensical.md)逐项检查。分享图使用系统中文字体，macOS 和 Windows 用自带字体，Ubuntu 请安装 `fonts-noto-cjk`。在仓库根目录运行：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py
```

构建脚本使用 uv 创建隔离环境，并为 `extensions/` 里的本地 Markdown 扩展和 `scripts/sitebuild/` 的[构建步骤](maintaining/构建流水线.md)设置导入路径。静态文件生成于 `site/`。预览地址是 <http://127.0.0.1:8765/>，要换端口就写在命令后面，例如 `python3 scripts/serve-preview.py 8766`。预览默认隐藏首页游客计数器，加 `--live` 可保留。两种模式都只显示仓库链接，测试 Star 和 Fork 计数用 [Wrangler](maintaining/发布.md)。几个工作树同时预览时用 `--auto`：在后台启动，从 8900～8999 自动找空端口，打印网址就返回，重复运行给出同一个网址，两小时没人访问或工作树被删掉时自己退出；`--here` 查这个工作树的网址，`--stop` 关掉它，`--list` 列出全部。这些只在预览服务器发出网页时处理，`site/` 里的文件不变。用一个不存在的深层地址可以测试自定义 404；预览服务应返回 HTTP 404 并显示 `overrides/404.html` 的内容。修改源文件后重新构建，再刷新预览。

`mkdocs.yml` 末尾的「试过但没有采用的设置」注释记着以前试用过的插件和扩展，不参与构建。停用某个设置时，把它移到那里并写明原因，不要留在正文中间注释掉。

在浏览器里直接打开的网址漏了 `.html` 时，预览会自动补上；从页面里点到的错链接照样是 404，和线上一致。

默认预览发 `Cache-Control: no-store`。测加载速度和即时换页时用 `python3 scripts/serve-preview.py --auto --cache`，按 `site/_headers` 的目录规则缓存静态文件，HTML 等其余文件用 ETag 重新验证，内容没变就回 304。它只模拟浏览器缓存，游客计数器仍由 `--live` 控制。两种缓存模式可同时启动，用 `--here --cache` 查缓存版地址，`--stop` 会关掉当前工作树的全部自动预览。手动指定端口时给缓存版单独用一个端口，避免浏览器沿用长缓存。构建后运行 `tests/run.sh site` 检查缓存头和模式切换。

## 页面和导航

条目排版优先在 `docs/` 里查同类页面，复用提示框、表格、选项卡等已有组件。
例如给白底截图加画框，直接用[截图提示框](docs/mkdocs/图片和媒体.md#截图)。现有组件解决不了时再考虑新增样式。

新页面开头必填的字段、草稿（文件名以 `_` 开头）的写法见 [新建页面](docs/mkdocs/新建页面.md)。站点默认描述和作者署名在 `mkdocs.yml`，页面级字段优先。摘要也会出现在板块的「最近更新」卡片里；怎么写摘要见 [写作规范](docs/mkdocs/写作规范.md#摘要)。

2026-12-19 起站内搜索改用 Pagefind，默认收录全文，[禁止抓取的页面](maintaining/发布.md#单页禁止抓取)除外。条目里已有的 `{data-search-exclude}` 不再起作用，不用删，也不必再加。

验证脚本逐条读取 sitemap，检查生成的 HTML、canonical 和摘要。新增文章宜保留既有的 `.html` 路径和中文标题锚点。板块页的最近更新列表由 `extensions/category_listing.py` 读取条目元数据生成，导航保留 `navigation.prune`。

左侧导航由 awesome-nav 根据 `docs/.nav.yml` 生成：文件夹显示为其 `index.md` 的 `title`，顶层顺序与首页「板块分类」的分组一致。新增顶层板块文件夹时要同时加入 `.nav.yml` 和首页的板块卡片，板块的 `index.md` 按 [新建页面](docs/mkdocs/新建页面.md#分类首页) 在介绍后面写 `## 条目清单` 和 `{{ blog_content 文件夹名 }}`。

## SEO

`overrides/main.html` 生成标题、Open Graph / Twitter Card 和 JSON-LD（首页 WebSite，其余页面 Article 与面包屑）。页面可在 front matter 写 `seo_title` 整句覆盖标题。Zensical 的模板引擎是 minijinja：没有 `page.is_homepage`、`page.is_index`，也不能调用字符串方法（`.split()`、`.count()`），判断页面类型用 `page.url` 和过滤器。未配置横幅时，分享封面是 `docs/og-cover.png`（1200×630），像素画源文件在 `art/og-cover.px.js`。构建后 `scripts/sitebuild/sitemap.py` 按 `date` 给 sitemap 写入 `lastmod`，并把首页的 canonical 和 sitemap 地址改为站点根目录。RSS 和 JSON Feed 输出全文（`mkdocs.yml` 的 `abstract_chars_count: -1`，不加 `utm_` 参数）；构建后 `scripts/sitebuild/feed_fulltext.py` 把条目正文里的站内相对地址改成完整网址，并删除 HTML 注释，`scripts/check_site.py` 会检查这两点。正文没有标题的页面由 `overrides/partials/content.html` 用 `title` 补出 h1，正文里不要再写一级标题。为 SEO 处理过的条目在 front matter 后留有 `<!-- 2026-12-07 SEO：… -->` 注释，说明改了什么、哪些正文待补充。

构建后可以查看[正文入链报告](maintaining/构建流水线.md#正文入链)。页面改名或移动时，按[旧链接](maintaining/发布.md#旧链接)维护跳转。

### 批量找横幅素材

在仓库根目录运行以下命令，按板块和条目列出信息框标志、封面和宽图的线索。已有横幅的条目排在最后。

```sh
mkdir -p social-preview
PYTHONPATH=extensions uv run --python 3.12 --with-requirements requirements.txt python scripts/banner_candidates.py > social-preview/全站横幅.csv
```

脚本只读条目和 `media/image-sizes.csv`。表里的路径相对于本站媒体库根目录。宽图可能是截图，标志也可能带底色，选用前先看原图。
制作步骤和分享图见[横幅和分享卡](maintaining/横幅.md)。

## 合并进来的大型文档分站

2026-12-17 起，原分站 ggame-large-document（gld.gledos.science）的内容并入本站：`docs/punish/APP侵害用户权益专项整治行动/`（工信部侵害通报与下架通报）和 `docs/allowlist/游戏审批结果/`（国产网络游戏审批信息）。这些页面 front matter 后留有 `<!-- 2026-12-17 合并：… -->` 注释，记着原地址和改动。审批名单 2017年8、9月每 250 项分了一个 `###` 小节，当时是为了绕开 Zensical 原生搜索对单个小节约 128 KB 的上限；换成 Pagefind 后已经没有这个限制。旧域名由 Cloudflare 代理，按[旧分站的跳转规则](maintaining/发布.md#旧分站)把旧链接转到这里。新内容写在本仓库。

## Markdown 阅读入口

构建时，Zensical 的 `llmstxt` 配置从已渲染的页面生成公开 Markdown。构建脚本会移除[禁止抓取的页面](maintaining/发布.md#单页禁止抓取)对应的副本和索引项。构建脚本将完整条目索引保存为 `llms-pages.txt`，再为 `llms.txt` 写入简短的板块入口。HTML 页头通过 `describedby` 和 `alternate` 提供索引和当前页 Markdown 的地址。`docs/robots.txt` 声明生产站点地图，注释中的索引地址供直接阅读。
