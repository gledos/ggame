# 升级 Zensical

改了 `requirements.txt` 里 Zensical 或 zensical-ui 的版本后，先跑 `./build-preview.sh` 和 `uv run scripts/check_site.py`，再在预览里按「预览回归」逐项检查。下面这些都依赖主题的内部结构，升级可能悄悄弄坏它们：

## 先核对主题脚本补丁

`scripts/sitebuild/theme_vendor.py` 校验上游原始 bundle 的 SHA-256。脚本内容变化会中止构建。用新版 zensical-ui 包内的 `templates/assets/javascripts/bundle.*.min.js` 对照旧版，逐项确认后再用 `shasum -a 256` 计算原文件摘要，更新版本注释和摘要。不要用已经打过补丁的产物计算。

核对 `PATCHES` 里的每一项。每段原文都应只出现一次，构建报错会给出补丁名称和匹配次数。还要查注入代码引用的压缩函数名，逐个对照新旧定义。即使原文匹配成功，同一个短名也可能已经指向别的函数。

+   检查主题为普通表格生成的滚动容器。正文中各表合计达到 500 行（按 `<tr>` 计）时，`scripts/sitebuild/image_layout.py` 会为不带属性且未嵌套的表格预先生成同样的 `.md-typeset__scrollwrap > .md-typeset__table`，避免浏览器首次排版后再移动表格。主题脚本跳过已包装的表格。若上游已经跳过它们，移除对应选择器补丁。若结构变化，同步更新构建脚本。检查普通页和长表页之间来回换页、窄屏横向滚动、折叠、页内查找、表头朗读及打印，确保没有双层滚动容器。
+   图片只应启动本站查看器。若上游已不再初始化 GLightbox，删除对应替换，保留正文图片标记。
+   从游戏审批结果的目录点进 2017 年 10 月，再后退，确认两次都没有整页加载。[Zensical 0.1.9](https://github.com/zensical/zensical/pull/1283) 起站点地图保留 `~`。检查 `site/sitemap.xml` 里没有 `%7E`。
+   正文的标题提示和脚注预览在第一次悬停、聚焦或触摸时才初始化。核对 `scripts/sitebuild/theme_vendor.py` 的 `ggTooltips`（标题用 mergeMap）、`ggFootnotes`（脚注用 switchMap）和主题挂载函数。脚注切换时立即移除旧预览，普通移出保留淡出。用《Sony》第 4 条脚注慢慢移入预览，检查 `footnotes.css` 里的 `.gg-footnote-gap` 与主题的上下偏移一致（16px）。淡出开始后，移回预览区域不应重新打开。用《Sony》测试连续悬停、按住编号拖出再松开、Esc、点击空白和滚出视口，确保预览不重叠、不残留。换页进入《灰度色调日》，检查首次悬停、键盘聚焦、移入预览内的链接和离开页面时的清理。触屏长按正文脚注编号时，`same-anchor.js` 通过聚焦打开预览。轻点仍跳转，预览打开时再次长按编号应显示原生菜单。若主题已按需初始化，删去对应补丁。构建后运行 `uv run --with playwright python tests/browser/test_instant_navigation.py`，用本机 Chrome 检查长表链接、这两类预览和窄屏抽屉。
+   zensical-ui 0.0.48 起，媒体查询在[每次订阅时读取当前状态](https://github.com/zensical/ui/pull/365)，[退订时移除监听器](https://github.com/zensical/ui/pull/364)。反复跨过桌面和移动端断点，确认侧栏和目录正常切换。
+   主题在换页时解绑旧目录的点击监听器。点目录外部时，主题直接取消勾选，不触发 `change`。`docs/js/toc.js` 在事件冒泡到 document 时同步 `aria-expanded`。空格键由 `docs/js/a11y.js` 统一处理，回车键由主题处理。检查换页后点击外部、键盘操作和焦点恢复。
+   在 Chrome 中循环切换游戏目录、《国际桥牌社》和《长津湖》60 次，分段强制垃圾回收，确认旧文章和事件监听器数量不随换页持续增长。

## 再核对构建输出

升级前后各构建一份，对比 `site/`。页面正文应当一致，有差别的逐项弄清原因。

+   订阅：页内锚点要保持 `#…`，在阅读器里才会跳到本条内。Zensical 0.1.7 起会把它们补成完整网址，由 `scripts/sitebuild/feed_fulltext.py` 改回。上游不再补全时可以删去这一步。
+   页头的菜单按钮由主题把 `label` 换成 `button`。主题负责左栏的 `inert`，`docs/js/a11y.js` 负责打开时把焦点移进抽屉、停用背后的内容。在窄屏打开网页，拉宽再换页，确认左栏仍可点击。缩回窄屏，用 Esc 关闭抽屉，检查焦点回到按钮。
+   zensical-ui 0.0.48 修复了[换页提前滚到页首](https://github.com/zensical/ui/issues/370)和[慢加载时首次打开锚点失效](https://github.com/zensical/ui/issues/372)。限速后直接打开带锚点的网址，再按[慢网回归测试](页面加载和导航.md#换页和转场)检查换页和后退。

## 预览回归

1.  **复制过来的模板**：用新版的同名文件对比 `overrides/partials/` 下的 `header.html`、`tags.html`、`nav-item.html`、`path.html`，把新版的改动合进来，保留标了「gg：」或注释说明的改动。`nav-data.html` 输出的数据结构要和 `nav-item.html` 的遍历方式一致（编号 `__nav_3_2_5` 按 `loop.index`，包括文件夹首页）。
2.  **搜索**：`docs/css/search-dialog.css` 是从主题脚本里提取的原生搜索样式，按文件头的说明重新提取，只替换复制来的那一行，保留末尾 ggame 自己加的 MD3 部分。打开搜索框（`/`）、输入、用上下键和回车跳转、按标签筛选，亮色和暗色都看一下。
3.  **换页**：点几个站内链接，确认没有整页重载（页面不闪白、侧栏不跳）；浏览器前进、后退；点搜索结果。主题提供的 `window.document$`、`window.location$` 如果改名或去掉，`transition.js`、`nav-lazy.js` 等脚本会静默失效。
4.  **转场**：在浏览器开发者工具里把网速调慢（Network → Slow 3G），点链接，应看到当前页面被黑条逐行涂掉，新页面到了再淡入；亮色、暗色都看一下。
5.  **侧栏**：`check_site.py` 先会逐页核对模板和目录数据。然后在浏览器里：打开一篇大文件夹里的条目（如 `game/防沉迷系统.html`），侧栏应列出整个文件夹，当前项在侧栏中间；点一个收起的文件夹（如「公司」），应就地展开而不跳转，再点它的箭头能收起；在手机宽度下打开菜单重复一遍。侧栏图标要显示出来（`css/nav-icons.css` 照搬了主题 `.md-nav__link svg` 的尺寸和透明度，主题改了要跟着改）。
6.  **标签页**：看一下瀑布流的块有没有叠在一起、间距是否均匀。`scripts/sitebuild/tags_page.py` 认的是主题标签列表的 HTML（带 `id` 的标题、里面一个 `span.md-tag`，后面跟一个链接列表）。结构变了它会让构建失败，按报错调整脚本里的正则。之后打开 `tags.html`，点几个标签筛选、切换排序、展开「其余 N 篇」。
7.  **其它脚本**：板块首页条目清单的排序、标签筛选、显示更多和后退恢复，侧栏旁提示框的排版（`sidebar-wrap.js`）、JPEG XL 图片和 AV1 视频的回退、Mermaid 图，换页之后都要正常。
8.  **改了外观的主题部件**：`md3.css` 按主题的类名改了回到顶部（`.md-top`）、窄窗口右下角的目录按钮（`.md-sidebar--secondary .md-sidebar-button`）、页脚（`.md-footer`、`.md-footer-meta__inner`、`.md-social__link`）、提示框、脚注、表格、灯箱；`footnotes.css` 改了脚注的悬浮预览（`.md-tooltip2[role="dialog"]`，开关是 `content.footnote.tooltips`）。类名变了，这些部件会悄悄变回主题原样（不会报错）。主题选择器的优先级变高也会盖掉这里的样式，目录按钮就是因为主题写的是 `.md-sidebar--secondary .md-sidebar-button` 才跟着写成两级。升级后用 `./build-preview.sh --drafts` 打开 `mkdocs/测试/` 下带自动检查的测试页，右下角的自动检查全部通过；再看一眼页脚和窄窗口的目录按钮，亮色、暗色各一次。
9.  **侧边栏和目录**：连续拖动窗口、改变阅读宽度、展开和折叠提示框，检查侧边栏旁的文字绕排和下方标题。用空格、回车打开窄屏目录，Esc 关闭后焦点应回到按钮。
10. **音频**：直接打开音频页，再从普通页即时导航进入，检查时间链接、键盘快进、倍速菜单和换页暂停。模拟脚本下载失败，确认能使用原生控件，重新进入时能重试。
11. **[阅读黑幕](条目组件.md#阅读黑幕)**：构建后运行 `tests/run.sh site` 和 `uv run --with playwright --with pyyaml python tests/browser/test_reading_curtain.py`。检查未解锁时源码没有正文和章节标题，信息框、脚注编号仍可见。解锁后点目录、图片、脚注和返回箭头，再刷新确认重新遮住。若目录结构或 `window.document$` 有变化，核对 `reading_curtain.py` 的 `extract_toc` 和 `reading-curtain.js` 的 `mountContent`。
