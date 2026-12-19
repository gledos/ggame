# 维护说明

游戏和谐 Wiki 的构建、模板、SEO 和发布等技术细节。修改模板、本地扩展、构建脚本、`mkdocs.yml` 或 CI 时阅读。写条目的要求见 [贡献指南](CONTRIBUTING.md)。

## 构建和预览

正文位于 `docs/`。站点使用 Zensical Modern，继续从 `mkdocs.yml` 读取配置。Python 版本为 3.12。直接依赖写在 `requirements.in`，`requirements.txt` 锁定构建用到的版本。升级时按锁文件顶部的命令重新生成，再按下面「升级 Zensical」一节逐项检查。在仓库根目录运行：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py
```

构建脚本使用 uv 创建隔离环境，并为本地 Markdown 扩展 `extensions/category_listing.py`、`extensions/inline_callouts.py` 设置导入路径。静态文件生成于 `site/`。预览地址是 <http://127.0.0.1:8765/>。用一个不存在的深层地址可以测试自定义 404；预览服务应返回 HTTP 404 并显示 `overrides/404.html` 的内容。修改源文件后重新构建，再刷新预览。

`mkdocs.yml` 末尾的「试过但没有采用的设置」注释记着以前试用过的插件和扩展，不参与构建。停用某个设置时，把它移到那里并写明原因，不要留在正文中间注释掉。

## 页面、搜索和导航

新页面开头必填的字段、草稿（文件名以 `_` 开头）的写法见写作规范的「页面开头的字段」。站点默认描述和作者署名在 `mkdocs.yml`，页面级字段优先。摘要也会出现在板块的「最近更新」卡片里；怎么写摘要见 [Lia 的工作流程](.github/LIA-WORKFLOW.md#搜索摘要)。

验证脚本逐条读取 sitemap，检查生成的 HTML、canonical 和摘要。新增文章宜保留既有的 `.html` 路径和中文标题锚点。板块页的最近更新列表由 `extensions/category_listing.py` 读取条目元数据生成，导航保留 `navigation.prune`。

左侧导航由 awesome-nav 根据 `docs/.nav.yml` 生成：文件夹显示为其 `index.md` 的 `title`，顶层顺序与首页「板块分类」的分组一致。新增顶层板块文件夹时要同时加入 `.nav.yml` 和首页的板块卡片。

### 站内搜索

站内搜索用 [Pagefind](https://pagefind.app/)，Zensical 自带的搜索在 `mkdocs.yml` 里关掉了（`search: enabled: false`）。原生搜索每个页面都要先下载 8 MB 的 `search.json`；Pagefind 把索引切成小块，一次搜索只下载几十到一两百 KB。构建脚本在 Zensical 之后依次运行：

1.  `scripts/mark_pagefind_body.py` 给每页的 `<article>` 加 `data-pagefind-body`，Pagefind 只索引正文。重定向页和 404 没有这个标记，不进索引。不在模板里包一层 div，是因为包裹层会让主题里 `.md-content__inner>pre` 这类直接子元素样式失效。
2.  Pagefind 按 `pagefind.yml` 生成 `site/pagefind/`（约 16 MB，由 GitHub Pages 一起发布），约 2 秒。Pagefind 是 Rust 写的预编译程序，用 uv 从 PyPI 装固定版本（`pagefind[extended]`，extended 版带中文分词），不需要 Node；升级时改 `build-preview.sh` 里的版本号。正文全部收录，只排除标签、日期、标题旁的 `#` 这类界面元素。旧的 `data-search-exclude` 标记（长法规提示框、`{data-search-exclude}` 小节）是原生搜索用的，Pagefind 不理会。审批名单页在 `overrides/partials/content.html` 里降权到 0.1，免得名单里的游戏名把条目页挤到后面。
3.  `scripts/pagefind_titles.py` 生成 `pagefind/titles.json`（结果 id → 页面标题）。Pagefind 按词频排序，标题命中加分偏弱，搜索框用这张表把标题命中的结果排到前面。

搜索框在 `docs/js/search.js`，外观仿照原生：DOM 结构和类名照搬，样式 `docs/css/search-dialog.css` 是原生那份的副本，放在 Shadow DOM 里，颜色取自主题变量，跟着亮色、暗色切换。页头按钮在 `overrides/partials/header.html`（复制自 Zensical，只改了搜索按钮），样式在 `docs/css/search.css`。筛选栏的标签来自 `overrides/partials/tags.html` 的 `data-pagefind-filter="tag"`，结果下面的路径来自 `overrides/partials/path.html` 的 `data-pagefind-meta="path"`。快捷键：Ctrl/⌘+K、`/`、`s`、`f`。升级 Zensical 后对照新版的 `partials/header.html`、`partials/tags.html` 同步这两个副本。

### 换页和转场

`mkdocs.yml` 开了 `navigation.instant`：点站内链接时只下载新页面的 HTML，替换正文、侧栏和页头标题，CSS、JS 和搜索都不重新加载。只有 `sitemap.xml` 里的地址走这条路（主题在访客打开第一页时下载它；构建后 `scripts/split_sitemap.py` 把完整版移到 `sitemap-full.xml` 给搜索引擎，`robots.txt` 指向它，`sitemap.xml` 只留地址，gzip 后从 30 KB 减到 20 KB），其它链接（重定向页、`/index.html` 这种写法）照常整页加载。`navigation.instant.prefetch` 在鼠标移到链接上时预先下载，`navigation.instant.progress` 在加载慢时显示页顶的细进度条。

自定义脚本只在整页加载时运行一次，换页后要重新处理新正文的，都订阅主题的 `document$`（每次换页后触发，首次加载也触发一次）：`category-listing.js`、`sidebar-wrap.js`、`media-polyfill.js`、`nav-lazy.js`。新写的脚本也要这样做。搜索结果在 Shadow DOM 里，主题认不出来，`search.js` 代为点一个页面里的链接，让它也走局部更新。

转场在 `docs/js/transition.js` 和 `docs/css/transition.css`：点下链接后 0.15 秒新页面还没到，就在当前页面屏幕里随机挑一部分词和图片视频，用黑条从左到右涂掉（暗色主题涂成浅灰），从上往下扫过去；新页面到了，涂黑的旧正文被换掉，新正文淡入。挑词用浏览器的 `Intl.Segmenter` 分词，中日英都按整词涂，不会只涂半个词；不支持的旧浏览器按英文单词、中文每两字一段。每个词有 `START_CHANCE`（20%）的机会开始涂，涂了以后下一个词有 `GO_ON_CHANCE`（55%）的机会接着涂，遇到标点停；图片视频按 `MEDIA_CHANCE`（50%）整块涂，三个比例都在脚本开头。新页面来得更快（网速快、或鼠标悬停时已经预先下载）就直接换上，没有动画。黑条的位置是脚本量出来的，只量屏幕里的部分，最多 800 条。正在涂黑的旧正文带 `gg-redacting`，淡入的样式不能套到它身上，否则旧正文会先透明再淡入，看起来闪一下。系统开了「减弱动态效果」时黑条直接出现、不淡入。

未解决：有人在 Chrome 慢速 4G 下点分类页「最近更新」里的卡片（例如 `video/index.html#条目清单`），看到页面先回到顶部再涂黑，本地没能复现。线上再遇到时，记下网址和操作再查。

### 侧栏导航按需加载

侧栏导航原本占每页 HTML 的大半，现在由三部分组成：

1.  **精简的 HTML**：`overrides/partials/nav-item.html`（复制自 Zensical，改动处标了「gg：」）。当前所在的大文件夹（有首页、超过 30 项）只输出当前页前后各 10 项，两头放「前面/后面还有 N 项」链接到文件夹首页；收起的文件夹带 `data-gg-path`（如 `__nav_7`，和主题的编号一致）。图标不再内嵌 SVG，改用 `css/nav-icons.css` 的遮罩图，这一项就让每页 gzip 后小了约 4 KB。
2.  **目录数据**：`overrides/partials/nav-data.html` 在构建时把整站目录写进主页，`scripts/nav_data.py` 再拆成 `site/nav/<序号>.json`（每个第一层条目一份），从主页删掉，同时生成 `site/css/nav-icons.css`（`docs/css/nav-icons.css` 只是占位）。
3.  **脚本**：`docs/js/nav-lazy.js` 打开页面后把截断的条目补回来，点收起的文件夹时就地展开，不再跳到文件夹首页。生成的 HTML 照搬 `nav-item.html`，展开、收起仍由主题的 CSS 处理。数据和页面对不上时会强制重新下载一次，仍对不上就退回原来的链接跳转。

没有 JS 的访客和爬虫看到的是精简导航，链接都能用；文件夹首页的条目清单列着全部条目，爬虫另有 `sitemap.xml`。截断阈值和半径在 `nav-item.html` 里（`GG_LIMIT`、`GG_RADIUS`）。

`scripts/check_site.py` 逐页核对侧栏里收起的文件夹（标题、链接）和截断的列表（条目和顺序）是否和 `site/nav/*.json` 一致，两边对不上时 CI 会失败，并指出是哪一页、哪个编号。

## 升级 Zensical

改了 `requirements.txt` 里 Zensical 或 zensical-ui 的版本后，先跑 `./build-preview.sh` 和 `uv run scripts/check_site.py`，再在预览里逐项检查。下面这些都依赖主题的内部结构，升级可能悄悄弄坏它们：

1.  **复制过来的模板**：用新版的同名文件对比 `overrides/partials/` 下的 `header.html`、`tags.html`、`nav-item.html`，把新版的改动合进来，保留标了「gg：」或注释说明的改动。`nav-data.html` 输出的数据结构要和 `nav-item.html` 的遍历方式一致（编号 `__nav_3_2_5` 按 `loop.index`，包括文件夹首页）。
2.  **搜索**：`docs/css/search-dialog.css` 是从主题脚本里提取的原生搜索样式，按文件头的说明重新提取。打开搜索框（⌘K）、输入、用上下键和回车跳转、按标签筛选，亮色和暗色都看一下。
3.  **换页**：点几个站内链接，确认没有整页重载（页面不闪白、侧栏不跳）；浏览器前进、后退；点搜索结果。主题提供的 `window.document$`、`window.location$` 如果改名或去掉，`transition.js`、`nav-lazy.js` 等脚本会静默失效。
4.  **转场**：在浏览器开发者工具里把网速调慢（Network → Slow 3G），点链接，应看到当前页面被黑条逐行涂掉，新页面到了再淡入；亮色、暗色都看一下。
5.  **侧栏**：`check_site.py` 先会逐页核对模板和目录数据。然后在浏览器里：打开一篇大文件夹里的条目（如 `game/防沉迷系统.html`），侧栏应列出整个文件夹，当前项在侧栏中间；点一个收起的文件夹（如「公司」），应就地展开而不跳转，再点它的箭头能收起；在手机宽度下打开菜单重复一遍。侧栏图标要显示出来（`css/nav-icons.css` 照搬了主题 `.md-nav__link svg` 的尺寸和透明度，主题改了要跟着改）。
6.  **其它脚本**：分类列表的分页、侧栏旁提示框的排版（`sidebar-wrap.js`）、JPEG XL 图片和 AV1 视频的回退、Mermaid 图，换页之后都要正常。

## SEO 和元数据侧边栏

`overrides/main.html` 生成标题、Open Graph / Twitter Card 和 JSON-LD（首页 WebSite，其余页面 Article 与面包屑）。页面可在 front matter 写 `seo_title` 整句覆盖标题。Zensical 的模板引擎是 minijinja：没有 `page.is_homepage`、`page.is_index`，也不能调用字符串方法（`.split()`、`.count()`），判断页面类型用 `page.url` 和过滤器。分享封面是 `docs/og-cover.png`（1200×630），像素画源文件在 `art/og-cover.px.js`。构建后 `scripts/sitemap_lastmod.py` 按 `date` 给 sitemap 写入 `lastmod`，`scripts/homepage_canonical.py` 把首页的 canonical 和 sitemap 地址改为站点根目录。RSS 和 JSON Feed 输出全文（`mkdocs.yml` 的 `abstract_chars_count: -1`，不加 `utm_` 参数）；构建后 `scripts/feed_fulltext.py` 把条目正文里的站内相对地址改成完整网址，并删除 HTML 注释，`scripts/check_site.py` 会检查这两点。正文没有标题的页面由 `overrides/partials/content.html` 用 `title` 补出 h1，正文里不要再写一级标题。为 SEO 处理过的条目在 front matter 后留有 `<!-- 2026-12-07 SEO：… -->` 注释，说明改了什么、哪些正文待补充。

元数据侧边栏写作 `> [!summary inline end]+ 条目名称`（标题是条目的名字，不写「元数据」），字段和写法见 [元数据侧边栏](docs/mkdocs/元数据侧边栏.md)。本地扩展 `extensions/inline_callouts.py` 将它转换为 Modern 的右侧提示框；`+` 默认展开，`-` 默认收起，窄屏由主题排回正文，下方的提示框会绕开侧边栏排版（样式在 `docs/css/base.css`）。2026-12-17 已把旧页面的「元数据」框统一改成侧边栏（嵌套在其它提示框里的除外）。修改提示框渲染时，可用《永劫无间》《遊戲軟體分級管理辦法》检查标题、折叠、绕排、图片脚注和代码块。

## 图片、视频和 PDF

条目里的媒体文件放在 Cloudflare R2，地址为 `https://media.gledos.science/ggame/…`，仓库里不再有 `docs/src/`，新放进去的文件会被 `scripts/check_site.py` 报错。上传流程和压缩脚本见 [Lia 的工作流程](.github/LIA-WORKFLOW.md) 的「图片、视频等媒体」，每个文件压缩前后的哈希记在 `media/manifest.csv`。图片是 JPEG XL，视频是 AV1 + Opus 的 WebM（原片码率很低、AV1 压不过的保留 MP4）。`docs/js/media-polyfill.js` 在浏览器不支持时按需加载 jxl-rs-polyfill 和 ogv.js，两者按版本号放在 `media.gledos.science/lib/`；升级时上传新版本目录，再改脚本里的版本号。

正文图片在构建时由 `scripts/image_attrs.py` 加上 `loading="lazy"`，并按 `media/image-sizes.csv` 补上宽高，让浏览器在图片下载前就按比例留出位置、页面不跳动；有 JS 时 `media-polyfill.js` 在图片离屏幕还有两屏时就让它开始下载。上传新图片后运行 `uv run scripts/update_image_sizes.py`，它从同级的 `ggame-media/files/` 读原件量尺寸（要用 `jxlinfo`、`magick`、`ffprobe`），把 CSV 的改动一起提交；没有记录的图片照样显示，只是加载时页面会动一下。目前有 5 张图在 `ggame-media/files/` 里找不到原件，所以没有尺寸：`catch_the_wind_妈见打手办_OnPRxcFH8zo.jpg`、闪耀暖暖的 3 个 `.new.gif`、`photo/Pindoo_RSS/message.jpg`。正文用到媒体域名的页面，`overrides/main.html` 会在页头加 `preconnect`，提前建立连接。

正文链接旁的小图标（常见网站、文件类型、外链箭头）在 `docs/css/external_link_icon.css`，由 `scripts/link_icons.py` 生成：图标取自 Zensical 自带的图标库，要加网站或换图标，改脚本里的 `SITES`、`FILES` 再运行 `uv run scripts/link_icons.py`，不要直接改 CSS。它同时更新「外部链接符号」页里的演示表。

致谢页的「参与者」由 `scripts/contributors.py` 在构建最后写入：从 GitHub API 取仓库参与者，头像下载到 `site/assets/contributors/`，读者打开页面时不连接 GitHub。CI 给它传 `GITHUB_TOKEN`；取不到名单时保留页面里原有的链接卡片，构建不会失败。

## 合并进来的大型文档分站

2026-12-17 起，原分站 ggame-large-document（gld.gledos.science）的内容并入本站：`docs/punish/APP侵害用户权益专项整治行动/`（工信部侵害通报与下架通报）和 `docs/allowlist/游戏审批结果/`（国产网络游戏审批信息）。这些页面 front matter 后留有 `<!-- 2026-12-17 合并：… -->` 注释，记着原地址和改动。审批名单 2017年8、9月每 250 项分了一个 `###` 小节，当时是为了绕开 Zensical 原生搜索对单个小节约 128 KB 的上限；换成 Pagefind 后已经没有这个限制。分站仓库只负责把旧链接跳到这里，新内容请写在本仓库。

## Markdown 阅读入口

构建时，Zensical 的 `llmstxt` 配置从已渲染的页面生成公开 Markdown。构建脚本将完整条目索引保存为 `llms-pages.txt`，再为 `llms.txt` 写入简短的板块入口。HTML 页头通过 `describedby` 和 `alternate` 提供索引和当前页 Markdown 的地址。`docs/robots.txt` 声明生产站点地图，注释中的索引地址供直接阅读。

## 正式发布

生产域名为 `ggame.gledos.science`。首次切换到 Zensical 时，用有 gledos 仓库管理权限的账号，在 GitHub 仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**，核对自定义域名。切换前的发布来源是 `gh-pages` 分支根目录。只做本地预览时无需更改远端设置。

`.github/workflows/ci.yml` 对发往 `master` 的 PR 执行构建和产物检查。在 `master` 上推送或手动运行工作流会构建、检查、上传 `site/`，再由 `github-pages` 环境部署同一份产物。发布后检查自定义域名的首页、普通条目、旧链接重定向、搜索和真实 404。发现回归时可在 `master` 撤销问题变更并重新部署。如需退回迁移前的静态版本，可将 Pages 来源切回保留的 `gh-pages` 分支根目录。

### Cloudflare（Workers 静态资源）

网站由 Cloudflare Workers 静态资源提供（2026-12-19 从 GitHub Pages 切换过来）。好处主要是缓存能按文件类型设：带哈希的主题文件和 Pagefind 分片缓存一年，`css/`、`js/` 一小时，HTML 每次向 Cloudflare 确认（没改过只回 304）。压缩算法由区域的压缩规则指定（Cloudflare 后台 → gledos.science → 规则 → 压缩规则，只匹配 ggame.gledos.science）：JS、CSS、JSON 和 `/sitemap*` 用 gzip，其余（HTML、RSS、SVG）用 brotli。免费版默认给支持 zstd 的浏览器发 zstd，但 Cloudflare 实时压缩的档位低，zstd 每种都最大；brotli 对 HTML 比 gzip 小 3–5%，对已压缩过的 JS、CSS 反而大 2–5%。访客到 Cloudflare 这一段自动用后量子混合密钥交换（X25519MLKEM768），不用设置。配置在 `wrangler.jsonc`，缓存头和重定向由构建最后的 `scripts/cloudflare_files.py` 写进 `site/_headers`、`site/_redirects`，不要手改 `site/` 里的这两个文件。

- `html_handling` 设为 `none`：Cloudflare 默认会把 `/xxx.html` 重定向到 `/xxx`，和本站的链接、canonical、站点地图都对不上。代价是首页 `/` 和文件夹地址（`/game/`、`/game`）要靠 `_redirects` 补：首页内部改指 `index.html`，文件夹 301 到 `…/index.html`。新增文件夹时脚本会自动加上。
- 找不到的地址返回 `404.html`，状态码 404。
- 只有静态文件、没有 Worker 脚本，请求免费且不限量。免费版每个版本最多 20,000 个文件、单个文件 25 MiB；现在约 4,000 个文件，最大的不到 20 MB。
- CI 的 `deploy-cloudflare` 任务在 `master` 构建、检查通过后运行 `npx wrangler@4 deploy`。令牌存在 GitHub 仓库的 `cloudflare` 环境里（Settings → Environments），环境设成只有 `master` 分支能用：PR 的构建（包括 fork 来的）读不到令牌，合并之后才部署。所以在手机上的 GitHub 里合并 PR 也会自动部署，不需要电脑。账户 ID 写在 `wrangler.jsonc` 里，它不是机密。用 GitHub Actions 构建、只把结果上传给 Cloudflare，不占 Cloudflare 的构建次数（Workers Builds 免费版每月 3,000 分钟），构建环境也和 PR 检查完全一样。
- 本地模拟 Cloudflare：构建后运行 `npx --yes wrangler@4 dev --port 8787`，用 curl 看状态码、重定向和缓存头。

现在的设置（换令牌、换域名时照着核对）：

- 令牌：账户令牌，权限只有「Workers 脚本：编辑」，存在 GitHub 仓库 `cloudflare` 环境的 secret `CLOUDFLARE_API_TOKEN` 里，环境只允许 `master`。换令牌：打开 [预填好的令牌页面](https://dash.cloudflare.com/?to=/:account/api-tokens&permissionGroupKeys=%5B%7B%22key%22%3A%22workers_scripts%22%2C%22type%22%3A%22edit%22%7D%5D&name=ggame%20GitHub%20deploy) 建新令牌，再运行 `gh secret set CLOUDFLARE_API_TOKEN --env cloudflare --repo gledos/ggame` 粘贴进去。
- 域名：`ggame.gledos.science` 在 Cloudflare 后台挂在 Worker `ggame` 上（Workers → ggame → 设置 → 域名和路由），DNS 记录由 Cloudflare 自动管理。不写进 `wrangler.jsonc`，所以令牌不需要区域权限。
- `workers.dev` 测试地址和预览地址都关掉了（`wrangler.jsonc` 的 `workers_dev`、`preview_urls`），地址里有账户子域；CI 日志里也会把 workers.dev 地址遮掉。
- 区域 gledos.science 开了「始终使用 HTTPS」、最低 TLS 1.2 和 0-RTT（老访客重连少等一个来回；Cloudflare 只让不改数据的请求走 0-RTT，静态网站不怕重放），对整个区域生效，包括 media.gledos.science。压缩规则见上。没开 HSTS：网站不传账号密码，http 已经会跳到 https，HSTS 开了以后很难撤回，收益不抵风险。
- GitHub Pages 的构建和部署还留在 `ci.yml` 里，作为备用。要退回：在 Cloudflare 后台删掉 Worker 的自定义域名，再加回 `ggame` → `gledos.github.io` 的 CNAME（仅 DNS）。观察一段时间没问题后，删掉 `ci.yml` 里 GitHub Pages 的上传和部署，关掉仓库的 Pages。
