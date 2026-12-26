# 维护说明

游戏和谐 Wiki 的构建、模板、SEO 和发布等技术细节。修改模板、本地扩展、构建脚本、`mkdocs.yml` 或 CI 时阅读。写条目的要求见 [贡献指南](CONTRIBUTING.md)。

## 构建和预览

正文位于 `docs/`。站点使用 Zensical Modern，继续从 `mkdocs.yml` 读取配置。Python 版本为 3.12。直接依赖写在 `requirements.in`，`requirements.txt` 锁定构建用到的版本。升级时按锁文件顶部的命令重新生成，再按下面「升级 Zensical」一节逐项检查。在仓库根目录运行：

```sh
./build-preview.sh
uv run scripts/check_site.py
python3 scripts/serve-preview.py
```

构建脚本使用 uv 创建隔离环境，并为本地 Markdown 扩展 `extensions/category_listing.py`、`extensions/inline_callouts.py` 设置导入路径。静态文件生成于 `site/`。预览地址是 <http://127.0.0.1:8765/>，要换端口就写在命令后面，例如 `python3 scripts/serve-preview.py 8766`。预览默认不弹 Cookie 提示，不加载统计和广告，也没有首页的游客计数器，免得挡住自动化测试、计入访问量；要看和线上一样的页面，加 `--live`。几个工作树同时预览时用 `--auto`：在后台启动，从 8900～8999 自动找空端口，打印网址就返回，重复运行给出同一个网址，两小时没人访问或工作树被删掉时自己退出；`--here` 查这个工作树的网址，`--stop` 关掉它，`--list` 列出全部。这些只在预览服务器发出网页时处理，`site/` 里的文件不变。用一个不存在的深层地址可以测试自定义 404；预览服务应返回 HTTP 404 并显示 `overrides/404.html` 的内容。修改源文件后重新构建，再刷新预览。

`mkdocs.yml` 末尾的「试过但没有采用的设置」注释记着以前试用过的插件和扩展，不参与构建。停用某个设置时，把它移到那里并写明原因，不要留在正文中间注释掉。

## 页面、搜索和导航

条目排版优先在 `docs/` 里查同类页面，复用提示框、表格、选项卡等已有组件。
例如给白底截图加画框，直接用[截图提示框](docs/mkdocs/图片和媒体.md#截图)。现有组件解决不了时再考虑新增样式。

新页面开头必填的字段、草稿（文件名以 `_` 开头）的写法见写作规范的「页面开头的字段」。站点默认描述和作者署名在 `mkdocs.yml`，页面级字段优先。摘要也会出现在板块的「最近更新」卡片里；怎么写摘要见 [写作规范](docs/mkdocs/写作规范.md#摘要)。

2026-12-19 起站内搜索改用 Pagefind，正文全部收录。条目里已有的 `{data-search-exclude}` 不再起作用，不用删，也不必再加。

验证脚本逐条读取 sitemap，检查生成的 HTML、canonical 和摘要。新增文章宜保留既有的 `.html` 路径和中文标题锚点。板块页的最近更新列表由 `extensions/category_listing.py` 读取条目元数据生成，导航保留 `navigation.prune`。

### 刷新时的样式加载

Zensical 的即时导航初始化时会把相对地址改为绝对地址。Chrome 禁用缓存时，改写已加载的样式表 `href` 会暂时撤掉样式，页眉的 SVG 就会撑满屏幕。`scripts/stable_styles.py` 在生成 MD3 对比页后，把站内样式表链接原位换成 `<style>` 里的 `@import`。路径从域名根目录算起，保留各份 CSS 的顺序和缓存。若将来部署到域名子目录，需要同步调整路径。

升级主题后，在 Chrome 开发者工具里禁用缓存，选快速 4G，刷新首页并检查 Performance 的屏幕截图。再从首页点进板块和条目，确认换页时不会重新请求整组 CSS。

### 刷新时的首屏状态

侧栏的高度和滚动位置、右侧目录的当前项、页头里的条目标题，都由主题脚本在页尾算出来，在页面中间刷新时会先画出初始样子再跳过去。`overrides/partials/refresh-init.html` 在离开页面时把它们记进 `sessionStorage`，刷新时在主题启动前原样放回（网址、窗口大小都没变才放），主题随后照常接管。读者自己滚动之前，`<html>` 带 `gg-untouched`，`base.css` 据此关掉这几处的过渡，并藏住回顶按钮：浏览器校正滚动位置时，主题会误当成读者往上滑。

放回的脚本要留在页尾（`main.html` 的 `config` block）。放到侧栏后面的话，浏览器会停下来，先画出还没有正文的页面。主题改了类名时，这里只是失效，变回会跳动的样子。升级主题后，在条目中间刷新，看侧栏、目录和标题有没有跳动。

### 外观（MD3）

全站外观仿照 Material Design 3，但不改主题模板，只靠样式表覆盖：

+   给读者看的说明在 `docs/mkdocs/MD3.md`（Material Design 3 视觉）：原则、设计变量、各组件。改了外观要同步更新它。条目里 Zensical 原本就有的组件，旁边的 `<iframe class="gg-compare__native">` 载入 `mkdocs/MD3-native.html?demo=<示例 id>`（不要用 `#<示例 id>`：同源 iframe 跳到锚点时会把外面的页面也滚过去，进入 MD3 页时会被连着滚好几次）；这个文件由构建时的 `scripts/md3_native.py` 生成：复制 `MD3.html`，去掉本站全部 `css/*.css`，只显示地址指向的那个示例，并去掉 Pagefind 标记、加 noindex（不进站点地图、不进搜索）。新增对比时，示例外面包一层带 `id` 的 `<div markdown>`，小窗口的高度写在 `style` 里（按桌面宽度下原生样式示例的实际高度），加载时才不会跳动；窗口窄、文字换行时，副本里的脚本会把小窗口调到正好装下示例。副本本身不能滚动，触控板和滚轮的滑动都交给外面的页面。
+   设计变量（`docs/css/md3.css` 开头）：全站同类的东西共用同一组变量，新写样式时先用它们，不要再写死数值。
    +   字号只用四档字阶：`--gg-font-label-s`（11px）、`--gg-font-label-m`（12px）、`--gg-font-body-m`（14px）、`--gg-font-body-l`（16px）。首页大标题这类展示字号除外。字重两档：标题用 `--gg-weight-title`，标签、按钮、徽章、数字用 `--gg-weight-label`。
    +   悬停一律用状态层：背景透明的元素设 `background-color: var(--gg-state-hover)`，有底色的元素把底色写进元素自己的 `--gg-fill`（`background-color: var(--gg-fill)`），悬停时设 `background-color: color-mix(in srgb, currentcolor 8%, var(--gg-fill))`。不要用内阴影（`box-shadow: inset 0 0 0 100vmax …`）画：颜色里有 `currentcolor` 时浏览器不会渐变，过渡到一半才突然变色。它取元素自身文字颜色的 8%，所以蓝字按钮是蓝色的一层，亮暗模式都对，不用另写暗色。
    +   键盘焦点框是 `--gg-focus-ring`，已经对正文里所有链接、按钮、`<summary>`、输入框生效；出现时播放 `--gg-focus-anim`（外扩再缩回，照 Material Web）。
    +   阴影只用 `--gg-elevation-1/3/4` 三级（照 MD3）：按钮悬停 1 级，回到顶部和灯箱卡片 3 级、悬停 4 级。
    +   按钮两档高度：`--gg-btn-s`（一般按钮、文字按钮、图标按钮、分页）和 `--gg-btn-m`（首页大按钮、灯箱按钮、按钮组、搜索栏，都是 56px）。文字按钮是 `.gg-text-btn`，标签页的「清除筛选」「展开其余 N 篇」也用它。
    +   列表：主页目录、主页最近更新、板块条目清单、标签页、致谢页、相关链接都用 `--gg-list-*`（面板内边距、行间距、行的圆角、图标底板的大小、行末箭头的位置）。行的圆角是面板圆角减去面板内边距，内外圆弧同心。
    +   圆角分级：大面板（列表、脚注、筛选区、首页横幅）用 `--gg-radius-xl`；正文里的内容块（提示框、元数据侧边栏、代码块、表格、图片）用 `--gg-radius-block`；未选中的标签这类小元件用 `--gg-radius-s`；胶囊形的东西圆角取高度的一半（如 `calc(var(--gg-chip-h) / 2)`）。标签、面包屑导航的高度是 `--gg-chip-h`。
    +   动效两档：颜色、底色、状态层的过渡用 `--gg-motion-fast`；圆角等形状变化用 `--gg-motion-shape`（带回弹的缓动）。
    +   面板之间、面板和正文之间的上下间距用 `--gg-space-section`。
    +   图标一律用实心版本（Material Design Icons 不带 `-outline` 的那个）；板块的图标以板块首页 front matter 的 `icon` 为准，主页目录里要写同一个。
+   `docs/css/md3.css`：色彩（`--gg-*`，亮色、暗色各一套，覆盖主题的 `--md-*` 变量）、圆角、按钮（`.gg-btn`、`.gg-text-btn`、`.gg-icon-btn`）、搜索栏 `.gg-searchbar`（首页和标签页共用）、连接按钮组 `.gg-button-group`（选中的变圆）、标签 `.gg-tag-chip`（全站唯一的标签样式：条目标题下、标签页的筛选标签、板块清单每一行里都用它，前面一个浅色的 #；板块清单里用紧凑尺寸 `.gg-tag-chip--dense`）、筛选标签 `.gg-filter-chip`（在 `.gg-tag-chip` 之上加选中状态：换底色、变成胶囊形，不加勾）、提示框、表格、内容选项卡、目录和侧栏选中项、脚注、页头搜索按钮、回到顶部按钮、窄窗口右下角的目录按钮（MD3 小号悬浮按钮）、页脚（内容放进圆角面板，社交链接是图标按钮；外层保留页面底色并排在上层，挡住滚到底的左侧导航栏）。搜索对话框的 MD3 外观写在 `docs/css/search-dialog.css` 末尾，在复制来的原生样式之后。
+   条目页（也在 `md3.css`）：提示框按类型归到几个色系（蓝、绿、琥珀、红、规则的玫红、引用的中性灰），`docs/css/custom_admonitions.css` 只给 rule、email、calendar、context 换图标；只有标题和一个列表的摘要框（「相关链接」）显示成分段列表：整条只有一个链接的条目由 `extensions/related_links.py` 标上 `gg-link-only`，显示成整条可点的一行（CSS 的 `:only-child` 不看文字，分不出「链接, 网站, 日期.」这种带说明的写法，所以在构建时判断），带说明文字的条目照常显示成文字加链接；整条可点的那种，外链的行末是斜箭头、站内链接是 ›（按网址判断，因为主题加载后会把站内链接改写成完整网址，要排除本站域名和本机预览地址）；脚注字号比正文小，每条一块、编号放在圆标里；存档链接（Internet Archive、Archive Today）和其它脚注链接一样，不另加样式；回到正文的箭头一直显示（主题把它设成透明时仍占位置，会挤出空行），被引用多次的脚注在箭头后标 a、b、c，每个都能跳回对应的引用处。脚注的箭头和页底日期用脚注文字的浅色（`--md-default-fg-color--light`），页脚的版权说明用 `--gg-on-surface-variant`，鼠标移到某条脚注上时它的箭头才变深。构建时 `scripts/theme_vendor.py` 从主题脚本中移除 GLightbox 的注册步骤，保留 `a.glightbox` 供图片排版和本站查看器使用。升级 Zensical 后，在宽窄窗口下分别打开带说明的图片，确认首次加载、即时换页均不请求 GLightbox 的 JS 和 CSS。元数据侧边栏的样式在 `docs/css/base.css`：不画分隔线（像维基百科的信息框），很长的网址、仓库名可以在任意位置折行。
+   条目的标签在标题下面（`overrides/partials/content.html`，主题原本放在标题上方），`overrides/partials/tags.html` 给它们加了 `gg-tag-chip`；间距像标题下的一段文字，主题为标题上方准备的外边距、内边距在 `md3.css` 里清掉了。面包屑导航（`overrides/partials/path.html`）每一级前面是该板块在侧栏里的图标，样式在 `md3.css` 的「面包屑导航」。
+   页底的创建、更新时间写在 `overrides/partials/content.html` 末尾本站自己加的那段（`.gg-dates`），图标是 Material 的 calendar-plus 和 calendar-edit，样式在 `md3.css`：不能点，所以只是浅色的图标加文字，不画边框。「更新时间是手动更新的」那句说明只在更新时间早于 2026 年的页面上显示。板块分组的颜色用 `data-group="works|actors|control|sources|other"` 或 `.wiki-group-*` 取。
+   主页板块目录、最近更新和标签页复用 `docs/css/md3.css` 的板块图标规则。分组决定底色、图标色和轮廓，SVG 遮罩在 `docs/css/shapes/`。面包屑的图标颜色由 `scripts/nav_data.py` 读取首页分组生成，侧栏不使用这些底板。主页最近更新在截取条数前排除 `mkdocs/`。
+   首页：`docs/index.md` 用 HTML 写了开头的大块、搜索按钮（`data-gg-search-open`，打开站内搜索）和「随便看一篇」（`data-gg-random`，`docs/js/random.js` 点击时才读 `sitemap.xml` 挑一篇，跳过板块首页和 `mkdocs/`）；首页用 `:has(.gg-hero)` 藏起页头的搜索框。样式在 `docs/css/home.css`。
+   条目数和标签数：Markdown 里写 `{{ entry_count }}`、`{{ tag_count }}`，由 `extensions/category_listing.py` 构建时算好（条目不含顶层板块首页、草稿和 `mkdocs/`）。
+   标签页：`docs/tags.md` 里的 `{{ section_map }}` 输出各板块的标题、图标和分组；构建后 `scripts/tags_page.py` 把 Zensical 生成的标签列表改写成筛选标签加分组列表，每个标签先显示 5 篇，其余放进 `<details>`。内容都在 HTML 里，页面打开时不会跳动；`docs/js/tags.js` 只在点击、输入时排序和筛选；网址带 `#标签` 时给那一块和对应的筛选标签换底色（`:target` 在即时换页后退、前进时不更新，只在没有脚本时用）。筛选是分面筛选（取交集）：算法在 `docs/js/tag-facets.js`（和板块首页共用）：选中标签后，和已选标签有共同条目的标签照常显示，数字换成「再选它还剩几篇」，没有共同条目的加上 `gg-filter-chip--dim` 变暗；点亮着的标签是加进筛选，点变暗的标签是改成只选它，点已选的标签是取消；选一个标签时显示它自己的列表，两个以上时脚本在列表最前面生成一个合并列表 `.gg-tag--result`。每个标签有哪些条目，是第一次点击时从页面里的链接读出来的，不另存数据。样式在 `docs/css/tags.css`。放得下两栏时是瀑布流：网格切成 .1rem 的细行，每块占的行数按条目数算，改了标题、行高或间距要照那里的注释重新算。
+   时间线筛选（`docs/js/timeline-filter.js`，样式在 `md3.css` 的「时间线筛选」，目前用在 `docs/technology/WAPI.md`）：时间线的每一段写 `{: .tl .专题 .专题 }`（没有专题的只写 `.tl`，只在「全部」里显示）；只在选中某个专题时才显示的说明写 `{: .tl-note .专题 }`。筛选栏是一段 HTML：`[data-gg-timeline]` 里一个连接按钮组 `button[data-gg-tl-group]`（`all` 是全部），每组一串专题标签 `ul[data-gg-tl-group] > li > button[data-gg-tl-topic]`（`.gg-tag-chip .gg-filter-chip .gg-filter-chip--plain`，没有 #）。选一组显示这一组任一专题的段落，再选一个专题只显示它，再点一次回到整组。照抄 WAPI.md 的那段 HTML 改专题名即可，脚本对所有页面生效。
+   「全部展开 / 全部收起」（`docs/js/details-toggle.js`，样式在 `md3.css`，目前用在 `docs/censorship/游戏审查要求笔记/网络游戏出版合规讲座.md`）：照抄那一页的 `<p class="gg-details-toggle">…</p>` 即可。按钮只开合它所在那一节（前一个二级、三级标题到下一个之间）的可折叠提示框；一节里可以放几个，它们一起变，手动开合提示框时字也跟着变。
+   搜索、侧栏和随机条目共用主题的 `__md_scope` 作为站点根地址。404 页的根路径已经是 `/`，再拼一个斜杠会让浏览器把它当成缺少主机名的网址。
+   阅读设置由 `overrides/partials/settings-init.html` 在首屏恢复，`settings.html` 提供对话框，`docs/js/settings.js` 用 `__md_set("gg-settings", ...)` 保存偏好。主题色、字体、字号、行距、宽度、阅读模式和设置弹窗动效在 `docs/css/settings.css`。自选色用相对 OKLCH 配色，明暗切换时暂时停用独立过渡。改变文字排版后触发 `gg-layout-change`，让资料框重新计算环绕。外链开关用 `--gg-external-display` 控制 `scripts/link_icons.py` 生成的外链样式，文件类型图标独立保留。水波纹挂在选项的 `label` 上，文字样式只选中 `input + span`，避免影响波纹。搜索弹窗和换页动效也要遵守减少动效的偏好。
+   背景说明（`> [!context]-`，写法见写作规范的「背景说明」）：正文只有一份，框里的内容始终在 HTML 里，写成收起的 `<details class="context">`，没有脚本时照常能点开。新加一个类型，是因为脚本要能认出它，`note`、`info` 已经有别的用途，不能按语言开合。
    +   宽屏（45em 起，和信息框同一个断点）浮在正文右侧，宽 38%，收起时宽度随标题；窄屏占满整行。样式在 `custom_admonitions.css`。没有用 `inline end`：那套写法会带上信息框的底色遮边和 `sidebar-wrap.js` 的测量，说明框用不着。
    +   旁边的内容怎么让开，由 `extensions/inline_callouts.py` 的 `ContextNotes` 在构建时标好：相邻的说明框包进一个 `<div class="gg-context">` 一起浮动；段落和列表环绕它；后面的提示框（`data-context-beside`）整块让出它的宽度，说明收起时改为排到标签下面，恢复整行宽；表格始终排到它下面；下一个标题（`data-context-clear`）清除浮动，说明不会伸进下一节。标记用属性，不用类名：主题的表格样式只认没有类名的表格。
    +   旁边有信息框时不躲到信息框下面。有没有信息框要看实际高度，由 `settings-init.html` 的 `ggPlaceContext()` 判断：在说明框前面临时放一个零高度的元素，量出它在正文里的位置，还没到信息框底边就算挨着。只量前面的内容，和说明框自己怎么排无关，所以结果不会来回变。挨着时给 `.gg-context` 加 `data-beside`：`float` 是小标签浮在信息框左边，`fill` 是占满正文栏（展开时；或者标签会压到后面的提示框、表格、图片时），并把后面两种标记改成 `off`，标题和提示框照信息框原来的规则排。
    +   判断由 `ResizeObserver` 触发，它在排版之后、画出来之前运行，所以首次加载、图片加载、展开收起、改窗口和文字大小都不会先画错一帧。不要改成 `resize`、`toggle` 事件或定时器。它和 `sidebar-wrap.js` 会互相影响位置，所以每次都接着调用 `ggFitSidebars()`，排到不再变为止。没有脚本时，前面有信息框的说明框（`data-near`）一律按 `fill` 排。
    +   改动后看测试页 `docs/mkdocs/测试/背景说明.md`，展开、收起、宽窄窗口各看一遍。
    +   默认状态在 `settings-init.html` 决定：`gg-settings` 里存了 `context` 就照它，没有就看 `navigator.language`，大陆简体收起，其他语言展开。结果写在 `<html>` 的 `data-gg-context`，按语言得出的默认值写在 `data-gg-context-auto`。
    +   要展开时，用 `MutationObserver` 在解析到 `<summary>` 时就加上 `open`，赶在页面画出来之前，不会跳动。不要改成等 `DOMContentLoaded`。
    +   `docs/js/context-notes.js` 管换页后的展开、设置开关和提示。读者改别的设置时 `context` 仍是 `undefined`，不会存下来；「恢复默认」会把它清掉。手动开合单个框不保存。
    +   第一次按语言展开时，本页第一个说明框的开头写一句「已展开背景说明，可在设置里关闭」和「打开设置」按钮。没有用主题的提示条（`.md-dialog`）：它几秒后消失，会盖住手机上的正文，说明框也常在首屏以外。提示滚进屏幕才算看过，记在 `gg-context-hinted`，换页或刷新后不再出现。存档回放时不提示。
    +   站内搜索、订阅和 Markdown 导出都收录说明的文字，不论收起还是展开。打印时和屏幕上一样，收起的只印标题，提示不印。
+   按住水波纹（`docs/js/ripple.js`，样式在 `docs/css/ripple.css`）：照 Material Web 的 md-ripple 写，只在按下时运行。要给新组件加水波纹，把选择器加进脚本里的 `HOSTS`。搜索弹窗的 Shadow DOM 单独引入同一份样式，脚本通过 `composedPath()` 找到实际按下的按钮。左侧导航、右侧目录、顶栏按钮（菜单、LOGO、阅读设置、窄窗口的搜索、GitHub 仓库）也在里面，悬停叠 8% 状态层。
+   黑幕（`docs/js/heimu.js`，样式在 `transition.css` 的「黑幕」一节，和换页涂黑共用墨色、缓动）：写法 `**文字**{: .heimu }` 或 `<span class="heimu">`。盖着时是小圆角墨块，悬停变浅、按下有水波纹；点一下（或 Tab 选中后按回车、空格）墨色从左往右擦掉，再点一下涂回去。盖上时文字要等墨色涂满再隐藏，不然像在给空白涂黑。旧的黑幕样式原来在 `overrides/main.html`，2026-12 移走。测试页 `docs/mkdocs/测试/黑幕.md`。
+   正文图片的排版：`scripts/image_layout.py` 在构建时给图片和表格加类名、写好宽和宽高比，样式在 `docs/css/images.css`，加载时页面不跳动，条目不用改写法。
    +   对照表：同一行有两格以上、每格恰好一张图、表头各不相同，就排成并排的面板；表头末尾括号里的字（「吉安娜（修改前）」）变成小标签。
    +   单张图限宽限高，独占一段的居中，很高的长截图只限宽。提示框、信息框里的图大小照旧，只提前占位；普通表格里的图照旧。
    +   信息框旁边：对照表、一到三列的普通表格、视频都带 `gg-beside`（表格是外面套一层，视频加在自己的容器上），和 `gg-solo` 一样用 `flow-root` 在信息框左边收窄，不再整块掉到信息框下面留出空白。对照表收窄后仍然并排，和手机上一样，想看大图就点开。四列以上的表格、表格里的视频缩了看不清，仍排到信息框下面。
    +   信息框只剩约两行高时才开始的 `gg-beside`，收窄不划算：`settings-init.html` 的 `placeBeside()` 加 `data-below`，排到信息框下面、铺满整行。它和背景说明框的判断在同一个 `ResizeObserver` 里，画出来之前就排好；没有脚本时只是照样收窄。
    +   宽高取自 `scripts/image_attrs.py` 补的 `width`、`height`，所以新图要先登记到 `media/image-sizes.csv`，没有宽高的图不处理。这一步放在 Pagefind 和订阅之后，搜索摘要和 RSS 里的表头仍带括号。
+   图片查看器（`docs/js/image-viewer.js`，样式也在 `images.css`）：点正文图片打开，取代主题的 GLightbox。有图页直接加载查看器。无图页由 `scripts/image_layout.py` 将脚本路径放入 `image-compare.js` 所在标签的 `data-viewer`，即时换到有图页后只加载一次。升级主题时检查嵌套目录换页、慢速加载期间的首次点击和加载失败时的原图链接。查看器未接手的图片保留原图链接；`<dialog>` 不支持或存档回放时查看器不运行。保留原生 `showModal()` 管理焦点和隔离背景。鼠标移入或键盘聚焦图片时，空闲检测 WebGL。触屏直接打开时，等图片飞入后再按需检测，检测完成前增强按钮不可见、不可聚焦。给远离视口的图表、脚注、无图段落和非浮动折叠框按实测高度占位，让浏览器在切换模态时跳过这些内容。关闭后短暂保留占位供再次打开，调整窗口、打印、换页时立即清除。宽屏右栏宽度由 `--ggv-side-rem` 指定，脚本据此比较两种排版，不用切换网格试排。鼠标移入或键盘聚焦时只为当前组已经载入的图片提前解码两份动画替身，切换目标或释放占位时清除。打开、关闭时图片从原位飞出、飞回：灯箱盖在整页上面，所以越过顶栏下沿的部分要裁掉，顶栏下面另放一份同步飞行的副本（`.ggv-under`），给顶栏的毛玻璃模糊，否则毛玻璃会最后才突然有内容；关闭时先显示原图再撤替身，否则 Firefox 会空一帧。
    +   对照表的一行是一组，有滑块、并排、切换三种看法，默认滑块；比例差得不多（1.4 倍以内）的先对齐，对得上才有滑块，只显示共同的部分；构图不同、对不上的只能并排或切换。滑块用 `image-compare.js` 的 `ggLoadCompare()` 加载，和条目里的滑块共用一份库。
    +   滑块的引导（`guide()`）：`image-align.js` 的 `ggDiff()` 在后台线程里找出对齐后差得最多的一到三块，贴边的水印、字幕排在后面；最大的那块圈住半张图以上的不提示。进入一组时圈出位置，滑块在变化最多的那块扫两次后停在中间；之后分隔线停在看不到差异的地方 2.5 秒再圈出来，一动就消失。「减少动效」时不扫，直接停在那里。用到滑块库的 `slide()` 和 `value`，升级库时要复查。
    +   两张图位置、大小略有出入时自动对齐，并裁掉多出的边：`docs/js/image-align.js` 在后台线程里比较边缘，鼠标移上去就开始算。像素画（`style="image-rendering: pixelated"`）不对齐，按整数倍放大。
    +   「AI 增强」用 `@websr/webgl` 0.1.0 和它的 `websr/cnn-s` 模型（都是 MIT，共约 100 KB，放在 `docs/js/vendor/`），点了才下载，在读者自己的显卡上算，图片不会上传。单张图切成横条、滚到附近才算，对照图整张算。不支持 WebGL2 浮点画布的设备、放大不到 1.25 倍的图、矢量图、像素画和读不了像素的外站图片都不显示这个按钮。库的作者说明它很新、不建议用于正式环境，升级后在手机和电脑上都试一遍。
    +   透明、边缘又暗得和黑幕混在一起的图垫浅色底板（`plate()`），边缘亮的和不透明的不垫。条目用 `data-logo-bg` 或亮暗两版标志（`#only-light`、`.only-light`）指定过的，按指定的来。
    +   打开、关闭时图片从原位置飞过去（MD3 的容器变换），开启减少动效时不飞。「AI 增强」按钮里的加载动画和换页的是同一个（`transition.js` 的 `ggBtnLoading()`，视频、音频的播放按钮也用它）。
    +   键盘：←→ 换组，↑↓ 在切换模式里换前后，Esc 关闭，Tab 只在查看器里转，关闭后焦点回到原图。
    +   改动后至少看炉石传说（对照图多）、Dota 2（两张比例不同）、元气骑士（像素画、透明图）、赛马娘（长截图），桌面和手机宽度、Chrome、Safari、Firefox 都要看。
+   灯箱来源脚注：图片加 `{data-footnote="标签"}`，标签与本页的 `[^标签]` 对应。如果正文中没有引用这条脚注，给第一张引用它的图片加 `id="fnref:标签"` 供脚注回跳。`docs/js/lightbox-footnotes.js` 每次换页后按脚注列表给说明加上编号，写进 `data-title`，供本站查看器读取；点编号时先关闭再跳到脚注。升级后检查图片的 `data-title` 和脚注的 `fn:` 锚点。
+   图片圆角：可点开放大的正文图片有圆角，带透明通道的（标志、图标）不切：SVG 按扩展名判断，位图看 `media/image-sizes.csv` 的 `alpha` 一列（短边不超过 64 像素的小图也不切），构建时由 `scripts/image_attrs.py` 写进网页，刷新时不会先圆后方。没登记的图才由 `docs/js/image-alpha.js` 加载后抽查像素，结果记在 localStorage（`gg-image-alpha`）。图床要保持 `Access-Control-Allow-Origin: *`，否则读不了像素，图片保持圆角。
+   提示框套提示框：里面一层底色淡一级（同色系 3%），再往里一层回到原来的深浅，一层层交替（`md3.css`「提示框」一节）。
+   回顶滚动由 `docs/js/back-top.js` 接管，时长 320 毫秒。主题继续管理按钮显隐。开启减少动效时直接回顶。
+   代码字体在 `docs/css/md3.css` 中声明。四款西文子集及其许可随仓库放在 `docs/fonts/`，取自 Fontsource 的 `files/*-latin-400-normal.woff2`。默认用 `@fontsource/m-plus-1-code@5.3.2`。另三款 `@fontsource/ubuntu-mono`、`@fontsource/kosugi-maru` 和 `@fontsource/inconsolata` 均为 5.3.1。仅在代码块中使用选中的字库。更新后检查[等宽字体](docs/mkdocs/等宽字体.md)的示例、「漫展」的旗帜末列和「环绕」测试页。ASCII 字宽须为 0.5em，代码块不能继承正文的负字距及 `font-feature-settings` 中的 `kern` 和 `liga`。日文用全角、半角片假名和浊点分别检查。
+   `docs/js/code-emoji.js` 用 `Intl.Segmenter` 按字素簇处理 `pre`、`code` 和 `samp` 中的 Emoji。外层占 1em，内层按需缩小。没有分词支持的浏览器保留原始文本。
+   窄窗口和桌面阅读模式的目录按钮由 `docs/js/toc.js` 补上键盘操作和展开状态。宽屏时覆盖主题写入的侧栏位置与高度，保留同一个目录节点。目录文字不能选中，否则连点按钮会选中旁边的目录。目录卡片：MD3 菜单，浅色容器底，卡片圆角 = 当前项胶囊圆角 + 内边距，内外同心（`md3.css`「目录按钮」一节）。
+   只给个别条目用的组件：在条目的 front matter 写 `page_assets: [名称]`，只有这一页加载 `docs/css/名称.css` 和 `docs/js/名称.js`（两个文件都要有），不要登记到 `mkdocs.yml`。样式由 `overrides/main.html` 写进 `<head>`，离开页面时主题会移除；脚本由 `overrides/partials/content.html` 放在正文后面，每次进入页面都会重新运行，所以不要订阅 `document$`，也不要在 `document` 上重复加监听。
+   Minecraft 成书（`docs/js/mc-book.js`、`docs/css/mc-book.css`）：`<div class="gg-mc-book" data-src="….json">` 换成能翻页的书，元素里原有的内容在没有脚本或取不到 JSON 时显示。书离屏幕还有 800 像素时才取 JSON，贴图和字体随后才下载。JSON 是 `[{ name, year, pages }]`，换行照存档原样，U+E000 表示本站遮盖的字。书本和箭头是 Mojang 的贴图（1.21.4），字体由游戏的位图字形转成，只有英文和常用标点，都在 `docs/css/mc-book/`。
+   图像比较滑块（`docs/js/image-compare.js`，样式在 `md3.css`）：页面里有 `<img-comparison-slider>` 时才加载 img-comparison-slider，条目里不再写 `<script>` 和 `<link>`。库放在 `media.gledos.science/lib/img-comparison-slider@8.0.7/`（和 media-polyfill.js 的库一样按版本分目录，升级时上传新目录再改脚本里的地址）。库自带的 styles.css 只有「渲染好之前先隐藏」几行，已抄进 `md3.css`。脚本加载库之前给每个滑块塞一个 `slot="handle"` 的竖条把手。写法见 `docs/mkdocs/图像比较滑块.md`。
+   播放按钮 `.gg-play`（`docs/css/media.css`）：图标沿用 `external_link_icon.css` 按网址设的 `--icon`，要加平台就改 `scripts/link_icons.py` 的 `SITES`。`media.css` 须排在 `external_link_icon.css` 后面。
+   点击后加载的视频 `.gg-video`（`scripts/video_embeds.py`、`docs/js/video.js`、`docs/css/media.css`）：条目里只是带封面的链接，构建时排成卡片，并把 `youtube-nocookie.com` 的播放器地址写进 `data-embed`，点击时才建 `<iframe>`。没有脚本、订阅、Markdown 导出和存档回放里都是普通链接。没有独占一段，或认不出 YouTube 视频时，构建会失败并写明页面。改动时注意：
    +   `<iframe>` 要带 `referrerpolicy="strict-origin-when-cross-origin"`，不带来源网址时 YouTube 报错 153。
    +   不看 `load` 事件：连不上时浏览器也会触发它，播放器里有一张图卡住时又迟迟不来。改为点击后每半秒发一次 YouTube IFrame API 的 `listening` 消息，有回音才露出播放器。10 秒没有回音，就在视频框里提示可能被 GFW 屏蔽，并继续等，收到回音再撤掉提示。连上但不让播的视频也有回音，不会误报。YouTube 若改了消息格式，所有视频都会误报，先查这里。提示链接的条目写在 `video_embeds.py` 的 `GFW`，条目改名时构建会失败。
    +   即时换页会连正文一起撤掉播放器，整页跳转和往返缓存由 `pagehide` 处理。
    +   用自动化浏览器测试时，YouTube 只给前 60 秒左右的画面，从 65 秒开始会一直黑屏（2026-12）。测播放用从头开始的视频，或用普通浏览器。
+   音频播放器 `.gg-audio`（`scripts/audio_embeds.py`、`docs/js/audio.js`、`docs/css/media.css`）：播客和音乐共用。有播放器的页面直接加载脚本，其余页面由 `scripts/asset_versions.py` 把带版本的地址写到 video.js 的 `data-audio`，首次即时导航到音频页时再加载。条目里是一个只有普通链接的 `<div class="gg-audio" markdown>`（写法见 [图片和媒体](docs/mkdocs/图片和媒体.md) 的「音频」），构建时排成播放器，订阅和 Markdown 导出里仍是原来的链接。遍历页面和报错的代码与视频共用（`video_embeds.py` 的 `embed_pages()`），进度条和音量是 `md3.css` 的 `.gg-slider`。改动时注意：
    +   用真正的 `<audio>`，不用 `<video>` 加字幕：Chrome 不给纯音频显示字幕，手机锁屏后视频多半会停。转录稿由 `audio.js` 自己显示。
    +   章节没有单独的数据，构建时从节目介绍里认：列表项开头的 `[时间]`。介绍收起时用 `hidden="until-found"`，不能给它写 `display: none`，否则页内查找找不到。查找命中时浏览器会先发 `beforematch`，按钮状态靠它同步。
    +   点播放之前不下载音频，那之前选的位置记在脚本里，`loadedmetadata` 时再跳过去。转录稿一直露出一句，所以播放器快进入屏幕时就下载。
    +   播放器的状态写成 `data-playing`、`data-moving`、`data-peek`、`data-leaving` 等属性，不要改成类名（主题的 `table:not([class])` 让任何类名变化都波及里面的所有元素）：稿子有上千行，它的祖先一换类名，浏览器要给每一行重算样式，展开、播放、暂停都会卡 50 毫秒以上。稿子的各行趁空闲分批放进页面。
    +   页面打开的头几帧是「没有脚本」的样子，所以卡片在加上 `data-ready` 之前没有过渡动画，否则每次刷新都看得到下载按钮折叠。初始状态（音量、第一章的名字）由构建脚本写好，不要留给脚本补。平时的那一句是另外一个元素 `.gg-audio__one`，盖在完整的稿子上，也是为了不改动各行的样式；给各行加 `content-visibility: auto` 试过，慢手机上每一帧反而更慢。
    +   倍速菜单是 `md3.css` 的 `.gg-menu`，用浏览器自带的 `popover`，开关、点外面关闭、按 Esc 都不用自己写；`audio.js` 的 `menu()` 只管位置、方向键和焦点。监听窗口滚动只在打开期间，关闭和即时换页时去掉。不支持 `popover` 的旧浏览器点一下换成下一档。
    +   从页面里拿掉的 `<audio>` 还会接着响。即时换页后要停止播放、去掉 `<source>` 再 `load()`，才会断开下载。
    +   `<source>` 加载失败的 `error` 事件不冒泡，而且每个 `<source>` 各触发一次，只有最后一个失败才算没连上。这时 `paused` 仍是 `false`，要自己调用 `pause()`。
    +   没有脚本、存档回放时显示浏览器自带的播放器。`audio.js` 没能运行时，由播放器里的一行小脚本在 4 秒后换过去。
    +   iPhone 锁屏上，设了上一首、下一首就不显示快退、快进，所以不用它们切换章节（2026-12 没有在实机上核对）。
    +   `.vtt`、`.lrc` 由 `_headers` 按纯文本加 UTF-8 发送，点开能直接看。
    +   测试页是 `docs/mkdocs/测试/音频.md`。
+   条目里少量专用样式也收进了 `md3.css`，不要再在条目里写 `<style>`：讲座幻灯片转写 `.gg-slide`（第一段是页眉），法规来源的红色天平图标 `:material-scale-balance:{ .gg-law }`（颜色是 `--gg-error`，和危险类提示框同色），透明图垫底色 `.off-glb`（在 `base.css`）。
+   致谢页（`docs/mkdocs/致谢.md`）的列表样式在 `docs/css/credits.css`：每节一块面板，图标放在该节颜色的圆形里。
+   最近更新和板块列表的样式在 `docs/css/category-listing.css`，板块图标沿用 `css/nav-icons.css` 的 `.gg-nav-icon`。板块首页在 `## 条目清单` 下面直接写 `{{ blog_content 文件夹名 }}`，不再套提示框，构建时生成下面这些：
    +   第一屏：标题前的板块图标（`overrides/partials/content.html`），介绍（`index.md` 里第一个 `##` 之前的段落），只搜本板块的搜索栏 `.gg-section-top`；「条目清单」标题右边是跳到后面各个 `##` 小节的按钮，例如「简易内容 ↓」。搜索栏和按钮自动生成，不用写进 Markdown。板块首页 front matter 的标签不显示在标题下（只对应里面个别小节），但标签页和搜索的标签筛选仍会用到。
    +   清单：按更新时间或创建时间排序（再点一次倒过来）、标签筛选、「显示更多」，逻辑在 `docs/js/category-listing.js`。全部条目都在 HTML 里，第 20 篇之后由 CSS 藏起来，打开页面时脚本什么都不改；改篇数时，脚本、CSS 的 `nth-child` 和 `category_listing.py` 的 `LISTING_SHOWN` 三处一起改。从条目后退时恢复排序、筛选、篇数和滚动位置（`sessionStorage`）。旧的分页网址 `#blog-pN` 仍能滚到对应的条目。
    +   标签筛选只在至少有两个标签各用在两篇以上时出现。算法在 `docs/js/tag-facets.js`，和标签页共用。
    +   没有脚本或在存档里时显示全部条目、藏起按钮。这类样式不要写成 `<noscript><style>`：主题换页时用 DOMParser 解析新页面，里面的样式会真的生效。用 `@media (scripting: none)`。

不要在页面加载后用脚本改动版面：能在构建时生成的就在构建时生成。

左侧导航由 awesome-nav 根据 `docs/.nav.yml` 生成：文件夹显示为其 `index.md` 的 `title`，顶层顺序与首页「板块分类」的分组一致。新增顶层板块文件夹时要同时加入 `.nav.yml` 和首页的板块卡片，板块的 `index.md` 按写作规范的「页面结构」在介绍后面写 `## 条目清单` 和 `{{ blog_content 文件夹名 }}`。

### 站标彩蛋

在条目开头的 YAML 里写 `site_logo: material/microsoft-xbox-controller-off`、`site_logo: custom/playstation-off` 或 `site_logo: custom/switch-off`。只影响这一页，删掉字段就恢复默认站标。板块的 `icon` 字段仍控制侧栏与面包屑。只改站标不必更新条目日期。

主题自带图标可以直接写路径，如 `site_logo: material/gamepad`。自制图标放到 `overrides/.icons/custom/`，如 `arcade.svg` 对应 `site_logo: custom/arcade`。SVG 使用 `viewBox="0 0 24 24"` 和 `fill="currentColor"`，不写固定宽高。无需登记。

构建时，`overrides/partials/content.html` 按名字取图标，未指定时使用 `theme.icon.logo`，把图形定义放进正文的 `#gg-controller`。页眉、手机抽屉和首页横幅都用 SVG 的 `xlink:href` 引用这一份图形，即时换页时图形随正文替换。不要改成普通 `href`，主题的即时导航会尝试给只读的 SVG 链接赋值。验证时从 Xbox 切到 Bing，再后退，确认站标随页面变化。

浏览器标签页统一用 `docs/favicon-ggame.svg`，浅蓝底和深色手柄一起绘制。修改时同步更新 `docs/favicon.png`（192×192）和 `docs/favicon.ico`（16、32、48）。Google 搜索支持的图标格式里没有 SVG，并建议图标大于 48×48，所以 `mkdocs.yml` 的 `theme.favicon` 指向 PNG，SVG 由 `overrides/partials/favicons.html` 另外声明，浏览器优先用它。Safari 从 26 起支持 SVG 图标，更早的版本用 PNG。iPhone、iPad 添加到主屏幕时用 `docs/apple-touch-icon.png`（180×180，不能透明，圆角由系统裁）；Chrome 和 Firefox 用 `docs/icon-512.png` 和 `docs/icon-maskable-512.png`（安卓会裁成圆形等形状，图案要留在中间直径 80% 的圆内）。改图标时一起更新。

把首页添加到主屏幕时，名称是 ggame：iPhone、iPad 读 `overrides/main.html` 里的 `apple-mobile-web-app-title`，Chrome、Firefox 读 `docs/manifest.webmanifest` 的 `short_name`。两处都只写在首页，添加条目时仍用条目标题。清单里的 `display` 是 `browser`，从主屏幕打开时仍用普通浏览器标签页。

图标地址不要常改。换图标后 Google 要几天到几周才会重新抓取，可以在 Search Console 对首页「请求编入索引」。

### 站内搜索

站内搜索用 [Pagefind](https://pagefind.app/)，Zensical 自带的搜索在 `mkdocs.yml` 里关掉了（`search: enabled: false`）。原生搜索每个页面都要先下载 8 MB 的 `search.json`；Pagefind 把索引切成小块，一次搜索只下载几十到一两百 KB。构建脚本在 Zensical 之后依次运行：

1.  `scripts/mark_pagefind_body.py` 给每页的 `<article>` 加 `data-pagefind-body`，Pagefind 只索引正文。重定向页、404、条目索引页和标签页没有这个标记，不进索引。同时写入筛选项 `section`（第一层文件夹名），给板块内搜索用。不在模板里包一层 div，是因为包裹层会让主题里 `.md-content__inner>pre` 这类直接子元素样式失效。
2.  Pagefind 按 `pagefind.yml` 生成 `site/pagefind/`（约 16 MB，随网站一起发布），约 2 秒。Pagefind 是 Rust 写的预编译程序，用 uv 从 PyPI 装固定版本（`pagefind[extended]`，extended 版带中文分词），不需要 Node；升级时改 `build-preview.sh` 里的版本号。正文全部收录，只排除标签、页底日期、标题旁的 `#`、首页的搜索栏、按钮和板块分类、时间线筛选按钮这类界面元素，以及最近更新和条目清单（`.category-listing`，内容都是别的条目的标题和摘要）。模板改了类名时要同步改 `pagefind.yml`：日期的类名改过一次，排除规则失效，每页的「创建」「更新」日期都进了索引（2026-12 修正）。旧的 `data-search-exclude` 标记（长法规提示框、`{data-search-exclude}` 小节）是原生搜索用的，Pagefind 不理会。审批名单页在 `overrides/partials/content.html` 里降权到 0.1，免得名单里的游戏名把条目页挤到后面。
3.  `scripts/pagefind_titles.py` 生成 `pagefind/titles.json`（结果 id → 页面标题、别名和标签，以及同义词组和可以直达的小标题）。Pagefind 按词频排序，标题命中加分偏弱，搜索框用这张表把标题命中的结果排到前面。别名写在 front matter 的 `search_aliases`，例如 WAPI 写了 `[Wi-Fi]`：搜索词和别名相同时，这一页排在最前（标题完全相同的页面仍在它前面）。比较时忽略大小写、空格和连字符。正文里没有这个词，也能靠别名找到这一页。条目有外文名、译名、简称、俗称时都可以写进去，例如 `search_aliases: [外文名, 简称]`；标题里已有的写法不用重复。
4.  同义词写在 `scripts/search-synonyms.txt`，一行一组，例如 `WiFi, Wi-Fi`。搜其中一个，会找出含有任何一种写法的页面。构建时直接在正文里核对，所以搜 Wi-Fi 不会再混进分别含有 wi 和 fi 的页面。只属于一个条目的叫法写 `search_aliases`，很多条目都会用到的不同写法才写进这个文件。
5.  搜索词和板块首页（第一层文件夹的 `index.md`）里的小标题相同时，这一节排在第一条，按回车直接到那里；标题或别名相同的独立条目仍排在它前面。多个板块首页都有的小标题（条目清单、简易内容）不参与。小标题的别名写成 `### 神楽七奈 {: data-search-aliases="Kagura Nana, 另一个别名" }`，用半角逗号隔开，锚点和显示的文字不变，正文里没有这个别名也能找到。普通条目里的小标题只有写了别名才能这样直达。板块首页不要写 `search_aliases`，那样只会到页面顶部。
6.  板块内搜索：入口链接带 `data-gg-search-section`（文件夹名）和 `data-gg-search-name`（显示的板块名）时，搜索框里出现「人物 ×」，只搜这个板块；点掉、或在空输入框里按退格，就改搜全站。
7.  加载反馈：150 毫秒内有结果就直接显示；更慢时输入框下面出现进度条，知道数量后先显示数量和最多三行骨架；加载下一批时进度条在列表底部。显示示例和搜索技巧时，「正在加载搜索索引…」放在「试试搜索」那一行的右边，不另占一行，否则示例会先被往下挤、加载完再弹回来。网络出错时保留搜索词，给出「重试」和条目索引链接。Pagefind 下载索引分片失败时不报错，只当作没有结果，所以没有结果时脚本会先请求一次 `pagefind-entry.json` 确认网络是通的，再搜一次。浏览器会记住加载失败的模块，重试时给 `pagefind.js` 换一个 `?retry=N`。

搜索框在 `docs/js/search.js`，外观仿照原生：DOM 结构和类名照搬，样式 `docs/css/search-dialog.css` 是原生那份的副本，放在 Shadow DOM 里，颜色取自主题变量，跟着亮色、暗色切换。页头按钮在 `overrides/partials/header.html`（复制自 Zensical，只改了搜索按钮），样式在 `docs/css/search.css`。筛选栏的标签来自 `overrides/partials/tags.html` 的 `data-pagefind-filter="tag"`，结果下面的路径来自 `overrides/partials/path.html` 的 `data-pagefind-meta="path"`。快捷键：Ctrl/⌘+K、`/`、`s`、`f`；界面上只提示 `/`，各系统都一样。升级 Zensical 后对照新版的 `partials/header.html`、`partials/tags.html` 同步这两个副本。

搜索写法由 `search.js` 的 `parse()` 拆开、`find()` 搜索：`"词"` 精确匹配（中文引号也行），`#标签` 按标签筛选，`-词`、`-"词"`、`-#标签` 排除，可以混着用。Pagefind 只认整句加引号，没有排除，所以分开搜索再取交集或去掉。不认识的 `#词` 当普通的词搜。没输入时显示的示例词和写法提示在 `build()` 的 `.examples` 里，点了就搜；示例里的标签要确实存在。底部的按键说明（`.keys`）只在用鼠标的宽屏显示。

彩蛋写在 `search.js` 的 `EGGS`：搜索词去掉首尾空格后，SHA-256 的前 6 位和键相同时，不查索引，结果区中央只显示对应的一句话，可以带站内链接。再加一条就多写一行，键用 `printf %s 词 | shasum -a 256 | cut -c1-6` 算。

单键 s、f、/ 只在对话框关闭且未编辑文字时打开搜索。外层监听器拿到的目标可能是 Shadow DOM 宿主，要用 `composedPath()` 判断编辑状态。升级后逐字输入 `Steam`、`Minecraft` 和 `s/f`，再检查输入法选字、Esc、方向键和回车。

### 浏览器自动翻译

浏览器翻译会把正文的文字节点换成 `<font>`，也会改掉标题和按钮上的字。脚本不要靠页面上的文字判断状态或核对数据，用 `data-*` 属性、链接或 `aria-*`。`nav-lazy.js` 就是按链接核对侧栏的。按钮和标签的宽度要能随译文变长，放不下时换行。字体名这类不该翻译的文字加 `translate="no"` 和 `class="notranslate"`。Google 翻译自己会跳过 `code` 和 `pre`。搜索对话框在 Shadow DOM 里，用 Google 翻译组件测试时没有被翻译。

检查时可以在本地页面载入 Google 翻译组件，在 360px 宽下看有没有横向滚动，再试侧栏展开、换页、标签筛选和时间线筛选。

### 键盘和读屏软件

+   `scripts/a11y_markup.py` 在构建后补标记：图标加 `aria-hidden`，标题旁的 `#` 不进 Tab 顺序，脚注编号念作「脚注 3」，「跳到正文」和进度条改成清楚的中文。
+   `docs/js/a11y.js` 管运行时的部分：窄屏抽屉的焦点和 `inert`，把 `label` 当按钮用时的空格键和展开状态，灯箱的名称、Tab 顺序和关闭后的焦点，以及换页播报。其它脚本要播报时调用 `window.ggAnnounce?.(文字)`，不要另建播报区。
+   升级 Zensical 后，只用键盘走一遍：抽屉、侧栏展开、设置、搜索、灯箱、黑幕、标签筛选、条目清单翻页。
+   2026-12 只用 Chromium 的无障碍树和键盘操作检查过，没有用真实的读屏软件测试。
+   黑幕只是视觉上的遮挡：读屏软件一直能直接念出里面的文字，附带说明「黑幕」，不要求先揭开。

### 网页存档与无脚本阅读

本地预览时打开 <http://127.0.0.1:8765/?archive=1>。这个参数只在本机回环地址生效，`docs/js/nav-lazy.js` 会在本地预览的站内页面链接中保留它。另开不带参数的首页检查正常搜索、拒绝 Cookie 和从页脚重新打开设置。再禁用 JavaScript，检查搜索入口、板块清单和对比图。

+   `overrides/partials/archive-init.html` 在主题统计代码前检查回放域名和 Wayback 注入的对象。识别到回放时，读取 `__consent` 返回空对象，既不改偏好，也不启用统计、广告或 GitHub 计数。保留主题的同意组件，移除它可能让主题跳过同意检查。原站的 `docs/js/consent.js` 等读者首次操作才显示提示，减少静态快照遮挡。
+   `overrides/main.html` 在主题启动前关闭即时导航。侧栏保留构建好的板块链接，板块首页展示完整清单。搜索入口始终有指向 `catalog.html` 的普通链接。标题和链接由 `extensions/category_listing.py` 写入索引，筛选脚本只用本页数据。原站的全文搜索加载失败时，搜索框也会提供索引链接。存档时建议另存索引页及所需板块首页，保存单篇文章不会连带保存它们。
+   需要联网的计数器和推文脚本放在 `<template data-gg-live>` 内，由 `docs/js/consent.js` 在普通访问时插入。推文文字、图片链接等可直接阅读的内容放在模板外。回放时图片对比滑块改为左右排列，灯箱图片保留原图链接。

条目索引使用 `noindex, follow`，不参与 Pagefind 全文搜索。`scripts/split_sitemap.py` 只在主题导航使用的 `sitemap.xml` 中保留它，搜索引擎使用的 `sitemap-full.xml` 省略此页。`scripts/check_site.py` 会核对这一差异。

### 换页和转场

`mkdocs.yml` 开了 `navigation.instant`：点站内链接时只下载新页面的 HTML，替换正文、侧栏和页头标题，CSS、JS 和搜索都不重新加载。只有 `sitemap.xml` 里的地址走这条路（主题在访客打开第一页时下载它；构建后 `scripts/split_sitemap.py` 把完整版移到 `sitemap-full.xml` 给搜索引擎，`robots.txt` 指向它，`sitemap.xml` 只留地址，gzip 后从 30 KB 减到 20 KB），其它链接（重定向页、`/index.html` 这种写法）照常整页加载。`navigation.instant.prefetch` 在鼠标移到链接上时预先下载，`navigation.instant.progress` 在加载慢时显示页顶的细进度条。

安卓版 Chrome（和同内核的浏览器）不用即时导航，每次都整页加载：`history.pushState` 换页后，第一次上滑时地址栏不收起，页面和手指的位置可能对不上。用不带主题的最小网页也能重现，是浏览器的问题；iOS 没有。`main.html` 的 `config` block 按 User-Agent 从主题配置里去掉 `navigation.instant`，和存档快照用同一段代码。以后想重试即时导航，删掉那个 User-Agent 条件，在实机上测：换页后等 5 秒再上滑，看地址栏收不收（任何网页刚加载完的头几秒，Chrome 都会固定住地址栏，不算）；不要接远程调试，接上后现象会变多。

Firefox（包括安卓上的 Fennec）也不用即时导航，用的是同一个条件。即时导航用 `DOMParser` 解析新页面，里面的 `<style>@import` 不会加载，Firefox 却把这张空样式表按文字内容缓存下来；之后只要整页加载一次（链接到 `/index.html`、刷新），全站样式就都是空的，页头图标撑满屏幕。在 Firefox 162 用两个只有一行 `@import` 的网页就能重现。要重试时，从条目清单点进条目，再点到首页，看样式还在不在。

自定义脚本只在整页加载时运行一次，换页后要重新处理新正文的，都订阅主题的 `document$`（每次换页后触发，首次加载也触发一次）：`category-listing.js`、`sidebar-wrap.js`、`media-polyfill.js`、`nav-lazy.js`、`heimu.js`、`link-icons.js`、`image-alpha.js`、`video.js`、`audio.js`、`context-notes.js`。网址里已经是同一个 #锚点时，主题不再滚动；直接打开带 #锚点 的网址、加载稍慢时，主题会停在页首。两处都由 `same-anchor.js` 补上。新写的脚本也要这样做。搜索结果在 Shadow DOM 里，主题认不出来，`search.js` 代为点一个页面里的链接，让它也走局部更新。

转场在 `docs/js/transition.js` 和 `docs/css/transition.css`：点下链接后 80 毫秒新页面还没到，就在当前页面屏幕里随机挑一部分词和图片视频，用黑条从左到右涂掉（暗色主题涂成浅灰），从上往下扫过去；新页面到了，涂黑的旧正文被换掉，新正文淡入。挑词用浏览器的 `Intl.Segmenter` 分词，中日英都按整词涂，不会只涂半个词；不支持的旧浏览器按英文单词、中文每两字一段。每个词有 `START_CHANCE`（20%）的机会开始涂，涂了以后下一个词有 `GO_ON_CHANCE`（55%）的机会接着涂，遇到标点停；图片视频按 `MEDIA_CHANCE`（50%）整块涂，三个比例都在脚本开头。新页面来得更快（网速快、或鼠标悬停时已经预先下载）就直接换上，没有动画。黑条的位置是脚本量出来的，只量屏幕里的部分，最多 800 条。开始涂黑 1.5 秒后（`LOADING_DELAY`）新页面还没到，旧正文连同黑条淡出，正文中间出现 MD3 Expressive 的加载动画：一个图形边转边变，七种形状、四种颜色（和板块分组同色相，更鲜亮）。形状是极坐标曲线 `r(θ) = a + b·cos(nθ) + c·cos(2nθ)`，系数在 `transition.js` 的 `SHAPES` 里，第一次用到时由浏览器算出关键帧；速度、大小、颜色在 `transition.css`「加载动画」一节。代码随页面一开始就加载好，网络慢时不用再下载东西。正在涂黑的旧正文带 `gg-redacting`（出现加载动画后再加 `gg-waiting`），淡入的样式不能套到它身上，否则旧正文会先透明再淡入，看起来闪一下。系统或阅读设置开启「减少动效」时跳过涂黑和淡入。

慢网回归测试：在 Chrome 里禁用缓存，选慢速 4G，打开 `/people/index.html#条目清单`，点进条目，后退，再从清单点进条目。第二次换页时，主题可能在地址片段改变和正文替换时各滚动一次。脚本在下一帧绘制前检查旧正文是否还在，若还在就恢复原来的滚动位置。检查涂黑是否从当前视口开始、新条目是否从顶部显示、后退是否回到清单。

站点地图尚未加载时，普通站内跳转也会在等待期间涂黑。整页跳转由浏览器处理，新页面不做淡入。按 Esc 取消、离开页面或等待超过 15 秒会清除黑条和加载动画，恢复旧正文。

### 侧栏导航按需加载

侧栏导航原本占每页 HTML 的大半，现在由三部分组成：

1.  **精简的 HTML**：`overrides/partials/nav-item.html`（复制自 Zensical，改动处标了「gg：」）。当前所在的大文件夹（有首页、超过 30 项）只输出当前页前后各 10 项，两头放「前面/后面还有 N 项」链接到文件夹首页；收起的文件夹带 `data-gg-path`（如 `__nav_7`，和主题的编号一致）。图标不再内嵌 SVG，改用 `css/nav-icons.css` 的遮罩图，这一项就让每页 gzip 后小了约 4 KB。
2.  **目录数据**：`overrides/partials/nav-data.html` 在构建时把整站目录写进主页，`scripts/nav_data.py` 再拆成 `site/nav/<序号>.json`（每个第一层条目一份），从主页删掉，同时生成 `site/css/nav-icons.css`（`docs/css/nav-icons.css` 只是占位）。
3.  **脚本**：`docs/js/nav-lazy.js` 打开页面后把截断的条目补回来，点收起的文件夹时就地展开，不再跳到文件夹首页。生成的 HTML 照搬 `nav-item.html`，展开、收起仍由主题的 CSS 处理。数据和页面对不上时会强制重新下载一次，仍对不上就退回原来的链接跳转。

没有 JS 的访客和爬虫看到的是精简导航，链接都能用；文件夹首页的条目清单列着全部条目，爬虫按 `robots.txt` 中的指引读取 `sitemap-full.xml`。截断阈值和半径在 `nav-item.html` 里（`GG_LIMIT`、`GG_RADIUS`）。

`scripts/check_site.py` 逐页核对侧栏里收起的文件夹（标题、链接）和截断的列表（条目和顺序）是否和 `site/nav/*.json` 一致，两边对不上时 CI 会失败，并指出是哪一页、哪个编号。

## 升级 Zensical

改了 `requirements.txt` 里 Zensical 或 zensical-ui 的版本后，先跑 `./build-preview.sh` 和 `uv run scripts/check_site.py`，再在预览里逐项检查。下面这些都依赖主题的内部结构，升级可能悄悄弄坏它们：

### 先核对主题脚本补丁

`scripts/theme_vendor.py` 校验上游原始 bundle 的 SHA-256。脚本内容变化会中止构建。用新版 zensical-ui 包内的 `templates/assets/javascripts/bundle.*.min.js` 对照旧版，逐项确认后再用 `shasum -a 256` 计算原文件摘要，更新版本注释和摘要。不要用已经打过补丁的产物计算。

+   检查主题为普通表格生成的滚动容器。正文中各表合计达到 500 行（按 `<tr>` 计）时，`scripts/image_layout.py` 会为不带属性且未嵌套的表格预先生成同样的 `.md-typeset__scrollwrap > .md-typeset__table`，避免浏览器首次排版后再移动表格。主题脚本跳过已包装的表格。若上游已经跳过它们，移除对应选择器补丁。若结构变化，同步更新构建脚本。检查普通页和长表页之间来回换页、窄屏横向滚动、折叠、页内查找、表头朗读及打印，确保没有双层滚动容器。
+   图片只应启动本站查看器。若上游已不再初始化 GLightbox，删除对应替换，保留正文图片标记。
+   媒体查询的 change 监听器应随订阅结束而解绑。上游已处理时删除 MEDIA 替换。反复跨过桌面和移动端断点，确认侧栏和目录正常切换。
+   检查目录的正文点击监听器。若上游已随页面销毁解绑，撤掉 TOC 替换和 `docs/js/toc.js` 中配套的委托逻辑，确认点外部后 aria-expanded 仍同步。保留键盘操作和焦点恢复。
+   在 Chrome 中循环切换游戏目录、《国际桥牌社》和《长津湖》60 次，分段强制垃圾回收，确认旧文章和事件监听器数量不随换页持续增长。

### 预览回归

+   连续拖动窗口、改变阅读宽度、展开和折叠提示框，检查侧边栏旁的文字绕排和下方标题。用空格、回车打开窄屏目录，Esc 关闭后焦点应回到按钮。
+   直接打开音频页，再从普通页即时导航进入，检查时间链接、键盘快进、倍速菜单和换页暂停。模拟脚本下载失败，确认能使用原生控件，重新进入时能重试。

1.  **复制过来的模板**：用新版的同名文件对比 `overrides/partials/` 下的 `header.html`、`tags.html`、`nav-item.html`、`path.html`，把新版的改动合进来，保留标了「gg：」或注释说明的改动。`nav-data.html` 输出的数据结构要和 `nav-item.html` 的遍历方式一致（编号 `__nav_3_2_5` 按 `loop.index`，包括文件夹首页）。
2.  **搜索**：`docs/css/search-dialog.css` 是从主题脚本里提取的原生搜索样式，按文件头的说明重新提取，只替换复制来的那一行，保留末尾 ggame 自己加的 MD3 部分。打开搜索框（`/`）、输入、用上下键和回车跳转、按标签筛选，亮色和暗色都看一下。
3.  **换页**：点几个站内链接，确认没有整页重载（页面不闪白、侧栏不跳）；浏览器前进、后退；点搜索结果。主题提供的 `window.document$`、`window.location$` 如果改名或去掉，`transition.js`、`nav-lazy.js` 等脚本会静默失效。
4.  **转场**：在浏览器开发者工具里把网速调慢（Network → Slow 3G），点链接，应看到当前页面被黑条逐行涂掉，新页面到了再淡入；亮色、暗色都看一下。
5.  **侧栏**：`check_site.py` 先会逐页核对模板和目录数据。然后在浏览器里：打开一篇大文件夹里的条目（如 `game/防沉迷系统.html`），侧栏应列出整个文件夹，当前项在侧栏中间；点一个收起的文件夹（如「公司」），应就地展开而不跳转，再点它的箭头能收起；在手机宽度下打开菜单重复一遍。侧栏图标要显示出来（`css/nav-icons.css` 照搬了主题 `.md-nav__link svg` 的尺寸和透明度，主题改了要跟着改）。
6.  **标签页**：看一下瀑布流的块有没有叠在一起、间距是否均匀。`scripts/tags_page.py` 认的是主题标签列表的 HTML（带 `id` 的标题、里面一个 `span.md-tag`，后面跟一个链接列表）。结构变了它会让构建失败，按报错调整脚本里的正则。之后打开 `tags.html`，点几个标签筛选、切换排序、展开「其余 N 篇」。
7.  **其它脚本**：板块首页条目清单的排序、标签筛选、显示更多和后退恢复，侧栏旁提示框的排版（`sidebar-wrap.js`）、JPEG XL 图片和 AV1 视频的回退、Mermaid 图，换页之后都要正常。
8.  **改了外观的主题部件**：`md3.css` 按主题的类名改了回到顶部（`.md-top`）、窄窗口右下角的目录按钮（`.md-sidebar--secondary .md-sidebar-button`）、页脚（`.md-footer`、`.md-footer-meta__inner`、`.md-social__link`）、提示框、脚注、表格、灯箱；`footnotes.css` 改了脚注的悬浮预览（`.md-tooltip2[role="dialog"]`，开关是 `content.footnote.tooltips`）。类名变了，这些部件会悄悄变回主题原样（不会报错）。主题选择器的优先级变高也会盖掉这里的样式，目录按钮就是因为主题写的是 `.md-sidebar--secondary .md-sidebar-button` 才跟着写成两级。升级后用 `./build-preview.sh --drafts` 打开 `mkdocs/测试/` 的四个测试页，右下角的自动检查全部通过；再看一眼页脚和窄窗口的目录按钮，亮色、暗色各一次。

## SEO 和元数据侧边栏

`overrides/main.html` 生成标题、Open Graph / Twitter Card 和 JSON-LD（首页 WebSite，其余页面 Article 与面包屑）。页面可在 front matter 写 `seo_title` 整句覆盖标题。Zensical 的模板引擎是 minijinja：没有 `page.is_homepage`、`page.is_index`，也不能调用字符串方法（`.split()`、`.count()`），判断页面类型用 `page.url` 和过滤器。分享封面是 `docs/og-cover.png`（1200×630），像素画源文件在 `art/og-cover.px.js`。构建后 `scripts/sitemap_lastmod.py` 按 `date` 给 sitemap 写入 `lastmod`，`scripts/homepage_canonical.py` 把首页的 canonical 和 sitemap 地址改为站点根目录。RSS 和 JSON Feed 输出全文（`mkdocs.yml` 的 `abstract_chars_count: -1`，不加 `utm_` 参数）；构建后 `scripts/feed_fulltext.py` 把条目正文里的站内相对地址改成完整网址，并删除 HTML 注释，`scripts/check_site.py` 会检查这两点。正文没有标题的页面由 `overrides/partials/content.html` 用 `title` 补出 h1，正文里不要再写一级标题。为 SEO 处理过的条目在 front matter 后留有 `<!-- 2026-12-07 SEO：… -->` 注释，说明改了什么、哪些正文待补充。

元数据侧边栏写作 `> [!summary inline end]+ 条目名称`（标题是条目的名字，不写「元数据」），字段和写法见 [信息框](docs/mkdocs/元数据侧边栏.md)。里面的数字用正文字体的等宽数字（`base.css` 的 `tabular-nums`），上下几行日期能对齐，条目照常写日期。本地扩展 `extensions/inline_callouts.py` 将它转换为 Modern 的右侧提示框；`+` 默认展开，`-` 默认收起，窄屏由主题排回正文，下方的提示框会绕开侧边栏排版（样式在 `docs/css/base.css`）。间距由 `base.css` 开头的三个变量决定：`--gg-infobox-width`（侧边栏宽度）、`--gg-infobox-gap`（看得见的间隔）、`--gg-infobox-text`（绕排时文字离提示框右边缘的距离）；侧边栏的左外边距、下外边距是后两者之和，收窄的提示框（`sidebar-narrow`，由 `docs/js/sidebar-wrap.js` 判断）用右外边距空出「宽度 + 间隔」，折叠时改用内边距让标题行居中；侧边栏左上的圆角补块由同一个脚本移到第一个绕排提示框的顶边（`--gg-corner-top`）。这个脚本在 `<details>` 的 `open` 属性一变就重新判断（MutationObserver，画下一帧之前），不要改回 `toggle` 事件或延时，否则展开、收起时框的右边缘会闪一帧。表格的滚动容器按表格自然宽度排版（`md3.css` 表格一节），放不下时，一到三列的收窄（见上面「正文图片的排版」的 `gg-beside`），更宽的由浏览器排到侧边栏下方。表格下方去掉了主题留的文字基线空隙和下外边距，和段落之后的距离一样。普通引用块的样式要加 `[dir]` 前缀才盖得过主题，否则会多出一根主题自带的竖线。2026-12-17 已把旧页面的「元数据」框统一改成侧边栏；2026-12-20 又把嵌在提示框里的（漫展、涉台用语、电视剧内容制作通则）拆到正文里。只剩「其它人所记录的审查内容」的 50 本书仍嵌在每本书的提示框里：这种嵌在提示框里的侧边栏由提示框包住（`display: flow-root`，侧边栏不伸出卡片），左边、下边只留文字间隔；不能折叠的提示框里，`extensions/inline_callouts.py` 的 `SidebarBeforeTitle` 在构建时把侧边栏挪到标题前面，侧边栏贴着卡片顶部（上、右离卡片边缘一样远），标题自己绕开它、长了就换行。列表项里的侧边栏（漫展「夏日祭事件」）：自己带侧边栏的列表项排到前面的侧边栏下面（`clear: right`，和标题前的 `sidebar-clear` 同理），后面不带侧边栏的短列表项照常排在侧边栏旁边。不要改成在列表项末尾清除浮动：那样后面的列表项全被推到侧边栏下面，空出一大块。`sidebar-wrap.js` 找侧边栏旁边的提示框时越过普通标题（侧边栏可以越过下一个标题，下一节的提示框也在它旁边，否则会钻到侧边栏底下、右边被截掉），到下一个侧边栏或带 `sidebar-clear` 的标题为止；紧挨着的几个侧边栏（如 CSGO 条目的两代游戏）叠成一列，当成一组判断。这些情况都在测试页「环绕」的 16 到 19 节，检查脚本会报侧边栏被挤下去、提示框压到别处的侧边栏下面、嵌套的侧边栏伸出卡片、列表项被推到侧边栏下面。嵌在提示框里的侧边栏不画外面那圈页面底色和两处补角（提示框里没有要遮住的框，画了反而是一圈白框）。框从侧边栏底边下面不远处开始时（还在侧边栏的下外边距里），标题行会因为避开侧边栏而收窄、箭头跑到中间（主题给标题行设了 `overflow: hidden`），`sidebar-wrap.js` 给这种框加 `sidebar-below`，让标题行照常铺满。修改提示框渲染时，可用《永劫无间》《遊戲軟體分級管理辦法》检查标题、折叠、绕排、图片脚注和代码块。

测试页放在 `docs/mkdocs/测试/`（`mkdocs.yml` 的 `draft_docs` 把整个目录当草稿，不发布）。每页把一类容易改坏的排版各放一节，页面末尾的脚本自动量位置，把每节的结果列在右下角（✓ 通过、✗ 写明差了多少），也存进 `window.ggCheckProblems`；右下角的面板和量位置的小工具是同目录的 `检查.js`，各页只写自己的检查（`ggCheck.add(function (report, t) { … })`，规则写在各页脚本开头的注释里）。

+   `环绕.md`：元数据侧边栏旁边的各种情况（长短提示框、折叠、宽表格和小表格、代码块和图片、嵌套、连续两节都有侧边栏等），按 `base.css` 的变量量间距。
+   `提示框.md`：各种类型的色系、折叠、长标题、只有标题、以列表或代码块或表格结尾、嵌套、相关链接、普通引用块、内容选项卡、全部展开按钮、`!!!` 和 `???` 旧写法。
+   `脚注.md`：引用多次的 a、b、c，很长的网址，多段脚注，存档链接，在提示框、表格、列表里引用。
+   `表格.md`：小表、宽表、对齐、长网址、只有表头、只有一列、提示框和列表里的表格。

测试页平时不构建。板块清单和计数直接扫描源文件，因此改动 `draft_docs` 时也要同步更新 `extensions/category_listing.py` 的 `is_draft()`。草稿预览时，测试页也不进清单。预览时运行 `./build-preview.sh --drafts`（复制一份去掉 `draft_docs` 的配置来构建，CI 和部署不加这个参数），再整页打开 `/mkdocs/测试/环绕.html` 等（检查脚本写在正文里，站内换页过去不会运行）。改了侧边栏、提示框、脚注、表格的样式或 `sidebar-wrap.js` 后，宽窗口、窄窗口、暗色各看一遍，展开、收起几个提示框；发现新的问题情况，就在对应的页面里加一节。

## 图片、视频和 PDF

条目里的媒体文件放在 Cloudflare R2，地址为 `https://media.gledos.science/ggame/…`，仓库里不再有 `docs/src/`，新放进去的文件会被 `scripts/check_site.py` 报错。上传流程和压缩脚本见 [Lia 的工作流程](.github/LIA-WORKFLOW.md) 的「图片、视频等媒体」，每个文件压缩前后的哈希记在 `media/manifest.csv`。图片是 JPEG XL，视频是 AV1 + Opus 的 WebM（原片码率很低、AV1 压不过的保留 MP4）。`docs/js/media-polyfill.js` 在浏览器不支持时按需加载 jxl-rs-polyfill 和 ogv.js，两者按版本号放在 `media.gledos.science/lib/`；升级时上传新版本目录，再改脚本里的版本号。

正文图片在构建时由 `scripts/image_attrs.py` 加上 `loading="lazy"`，并按 `media/image-sizes.csv` 补上宽高（条目里只写了 `width="600"` 的，按比例补高；百分比宽度保留原值，未指定高度或内联样式时用 `aspect-ratio: auto 宽/高` 提前占位，载入后以图片自身比例为准），让浏览器在图片下载前就按比例留出位置、页面不跳动；有 JS 时 `media-polyfill.js` 在图片离屏幕还有两屏时就让它开始下载。内容选项卡里没选中的图片是 `display: none`，要切过去才开始加载，会空一下，所以同一个脚本在选项卡快进入屏幕、或碰到标签时提前加载它们。上传新图片后运行 `uv run scripts/update_image_sizes.py`，它从同级的 `ggame-media/files/` 读原件量尺寸（要用 `jxlinfo`、`magick`、`ffprobe`），把 CSV 的改动一起提交；没有记录的图片照样显示，只是加载时页面会动一下。目前有 5 张图在 `ggame-media/files/` 里找不到原件，所以没有尺寸：`catch_the_wind_妈见打手办_OnPRxcFH8zo.jpg`、闪耀暖暖的 3 个 `.new.gif`、`photo/Pindoo_RSS/message.jpg`。正文用到媒体域名的页面，`overrides/main.html` 会在页头加 `preconnect`，提前建立连接。

正文链接旁的小图标（常见网站、文件类型、外链箭头）在 `docs/css/external_link_icon.css`，由 `scripts/link_icons.py` 生成：图标取自 Zensical 自带的图标库，要加网站或换图标，改脚本里的 `SITES`、`FILES` 再运行 `uv run scripts/link_icons.py`，不要直接改 CSS。样式不比对网址，只认 class：构建时 `scripts/link_marks.py` 用同一张表（`link_icons.py` 的 `marks()`）判断每个正文链接，写上 `gg-site gg-s-bilibili` 之类的 class。原来是几百个 `[href*=…]` 选择器逐个试，链接多的页面载入时样式计算要多花两倍时间（2026-12，CPU 降速 4 倍：《哔哩哔哩弹幕网》1040 → 326 毫秒），不要改回去；HTML 平均每页多 53 字节（gzip）。改了表没重新生成样式时，构建会报错。脚本往正文里新加站外链接时，要自己写上 class（目前没有）。每个图标存成一个文件 `docs/css/icons/*.svg`（也是脚本生成的），浏览器只下载页面里用到的；外链箭头、两种存档图标和最常用的 4 个网站图标直接嵌在 CSS 里（脚本里的 `INLINE`），新加的网站不用管，默认就是单独文件。图标 60 毫秒内没下载完时，`docs/js/link-icons.js` 先在原位显示一个模糊的圆点，下载完再用 0.2 秒变清晰；圆点和动画的样式也在 `link_icons.py` 里。它同时更新「外部链接符号」页里的演示表。选择器里除了正文，还有脚注的悬浮预览（`IN`）。SVG 原样嵌入，不要缩短路径坐标：试过保留 2 位小数，小红书、维基文库等图标显示不全（2026-12）。本站自制的网站图标放在 `overrides/.icons/custom/site-*.svg`（24×24，单色）：有清晰矢量的取原轮廓，只有位图的对照大图重画（2026-12 起）：几何图形按原图逐行量出的边缘坐标手写圆、直线、圆角矩形（不同心的圆各自拟合圆心），曲线图形用少量三次贝塞尔曲线最小二乘贴合原图边缘，画完把 SVG 半透明叠在原图上、再算重合度核对；App 图标只取里面的图形。银杏叶（中国青年网）、搜狐、环球网、澎湃、观察者网还是旧的自动描边版本，待重画。标志是单个汉字的用系统字体的字形，方块里镂空一个字的图标用 SVG 的 `<mask>`；生成时坐标就只保留 1 位小数（这和事后缩短现成 SVG 不同，不会出错）。不要拿 16、32 像素的 favicon 描，描出来不清楚。存档链接（Internet Archive、archive.today）的网址里嵌着原网址、而原网站也在 `SITES` 里时，存档图标后面再加原网站的图标：`gg-o-*` 按嵌着的原网址设 `--icon2`，存档网站的规则用两层遮罩把两个图标并排画在同一个 `::before` 里，所以规则数是网站数加存档网站数，不是两者相乘。网站的顺序有讲究：同一个网址匹配几条时后写的生效，所以子域名单独有图标的写在后面（QQ 在微信公众号前，Apple 在 App Store 前，Google 在 Google Play 前）。

致谢页的「参与者」由 `scripts/contributors.py` 在构建最后写入：从 GitHub API 取仓库参与者，头像下载到 `site/assets/contributors/`，读者打开页面时不连接 GitHub。CI 给它传 `GITHUB_TOKEN`；取不到名单时保留页面里原有的链接卡片，构建不会失败。

## 合并进来的大型文档分站

2026-12-17 起，原分站 ggame-large-document（gld.gledos.science）的内容并入本站：`docs/punish/APP侵害用户权益专项整治行动/`（工信部侵害通报与下架通报）和 `docs/allowlist/游戏审批结果/`（国产网络游戏审批信息）。这些页面 front matter 后留有 `<!-- 2026-12-17 合并：… -->` 注释，记着原地址和改动。审批名单 2017年8、9月每 250 项分了一个 `###` 小节，当时是为了绕开 Zensical 原生搜索对单个小节约 128 KB 的上限；换成 Pagefind 后已经没有这个限制。分站仓库只负责把旧链接跳到这里，新内容请写在本仓库。

## Markdown 阅读入口

构建时，Zensical 的 `llmstxt` 配置从已渲染的页面生成公开 Markdown。构建脚本将完整条目索引保存为 `llms-pages.txt`，再为 `llms.txt` 写入简短的板块入口。HTML 页头通过 `describedby` 和 `alternate` 提供索引和当前页 Markdown 的地址。`docs/robots.txt` 声明生产站点地图，注释中的索引地址供直接阅读。

## 正式发布

生产域名为 `ggame.gledos.science`。首次切换到 Zensical 时，用有 gledos 仓库管理权限的账号，在 GitHub 仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**，核对自定义域名。切换前的发布来源是 `gh-pages` 分支根目录。只做本地预览时无需更改远端设置。

`.github/workflows/ci.yml` 对发往 `master` 的 PR 执行构建和产物检查。在 `master` 上推送或手动运行工作流会构建、检查、上传 `site/`，再由 `github-pages` 环境部署同一份产物。发布后检查自定义域名的首页、普通条目、旧链接重定向、搜索和真实 404。发现回归时可在 `master` 撤销问题变更并重新部署。如需退回迁移前的静态版本，可将 Pages 来源切回保留的 `gh-pages` 分支根目录。

### Cloudflare（Workers 静态资源）

改托管、部署流程或区域设置时，同步更新本节，写明生效范围、验证方法和回滚办法。

网站由 Cloudflare Workers 静态资源提供（2026-12-19 从 GitHub Pages 切换过来）。好处主要是缓存能按文件类型设：带哈希的主题文件、Pagefind 分片和本站的 `css/`、`js/` 缓存一年，HTML 每次向 Cloudflare 确认（没改过只回 304）。发布前 `scripts/strip_comments.py` 去掉 `site/css/`、`site/js/` 里的注释和多余空白（少下载约四成），`docs/` 里的源文件不变，注释照常写；第三方代码的来源和许可要写成 `/*! … */`，才会留在发布的文件里。本站的 `css/`、`js/` 文件名不带哈希，构建时由 `scripts/asset_versions.py` 在引用处加上 `?v=内容哈希`（HTML 里的 `<link>`、`<script>` 和 `@import`，CSS 里引用的 `css/shapes/*.svg`，`search.js` 往 Shadow DOM 里加的样式），内容一变网址就变，上线后浏览器不会把新 HTML 和旧 CSS、JS 混用。漏改的引用会让构建失败。新加的脚本要在页面里另外加载 `css/`、`js/` 的文件时，地址写成字符串常量，相对站点根目录（照 `search.js` 的 `asset("css/…")`），这样构建能找到并改写；`fonts/` 不在其中，换字体时改文件名。压缩算法由区域的压缩规则指定（Cloudflare 后台 → gledos.science → 规则 → 压缩规则，只匹配 ggame.gledos.science）：JS、CSS、JSON 和 `/sitemap*` 用 gzip，其余（HTML、RSS、SVG）用 brotli。免费版默认给支持 zstd 的浏览器发 zstd，但 Cloudflare 实时压缩的档位低，zstd 每种都最大；brotli 对 HTML 比 gzip 小 3–5%，对已压缩过的 JS、CSS 反而大 2–5%。访客到 Cloudflare 这一段自动用后量子混合密钥交换（X25519MLKEM768），不用设置。配置在 `wrangler.jsonc`，缓存头和重定向由构建最后的 `scripts/cloudflare_files.py` 写进 `site/_headers`、`site/_redirects`，不要手改 `site/` 里的这两个文件。Cloudflare 按扩展名给 `.md`（每页的 Markdown 原文）和 `.txt`（`llms.txt` 等）发 `text/markdown`、`text/plain`，不带编码，浏览器会猜错、把中文显示成乱码，所以 `_headers` 给这两类文件写明 `charset=utf-8`；本机预览的 `scripts/serve-preview.py` 也照样设置。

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
- media.gledos.science 的响应头规则（后台 → gledos.science → 规则 → 转换规则 → 修改响应头）：全部加 `X-Content-Type-Options: nosniff`；`/ggame/` 下的地址带 `?download`（问号后面只有这个词）时加 `Content-Disposition: attachment`，让浏览器保存文件而不是在标签页里打开（2026-12-24），音频播放器的下载按钮用它。
- GitHub Pages 的备用部署在 2026-12-23 删掉了，现在只发布到 Cloudflare。上线后发现问题：在 GitHub 上 revert 那个 PR，合并后会重新部署；或者在 Cloudflare 后台把 Worker 回滚到上一个版本（Workers → ggame → 部署）。`docs/CNAME` 是 Pages 时期的文件，留着给 `scripts/check_site.py` 核对域名，不会上传到 Cloudflare。
