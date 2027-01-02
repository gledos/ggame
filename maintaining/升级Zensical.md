# 升级 Zensical

升级前先看[网站技术史](网站技术史.md)里历次 Zensical 升级的记录，了解哪些问题已经由上游修复，哪些行为仍由本站处理。

1.  用旧版运行 `./build-preview.sh`，把 `site/` 复制到工作树外，留作对照。
2.  在 `requirements.in` 和 `scripts/link_icons.py` 的脚本依赖里同步修改 Zensical 版本。按 `requirements.txt` 顶部的命令重新生成锁文件，核对随之安装的 zensical-ui 版本和其他依赖的变化。
3.  对照新旧版的原始脚本和模板，按下文核对补丁。改完再构建新版、检查产物和预览。

## 先核对主题脚本补丁

`scripts/sitebuild/theme_vendor.py` 校验上游原始 bundle 的 SHA-256。脚本内容变化会中止构建。用新版 zensical-ui 包内的 `templates/assets/javascripts/bundle.*.min.js` 对照旧版，逐项确认后再用 `shasum -a 256` 计算原文件摘要，更新版本注释和摘要。不要用已经打过补丁的产物计算。

核对 `PATCHES` 里的每一项。每段原文都应只出现一次，构建报错会给出补丁名称和匹配次数。还要查注入代码引用的压缩函数名，逐个对照新旧定义。即使原文匹配成功，同一个短名也可能已经指向别的函数。

+   检查主题为普通表格生成的滚动容器。正文中各表合计达到 500 行（按 `<tr>` 计）时，`scripts/sitebuild/image_layout.py` 会为不带属性且未嵌套的表格预先生成同样的 `.md-typeset__scrollwrap > .md-typeset__table`，避免浏览器首次排版后再移动表格。主题脚本跳过已包装的表格。若上游已经跳过它们，移除对应选择器补丁。若结构变化，同步更新构建脚本。
+   图片只应启动本站查看器。若上游已不再初始化 GLightbox，删除对应替换，保留正文图片标记。
+   刷新长文时，`overrides/partials/refresh-init.html` 用 `data-gg-restored` 标记已恢复滚动位置的左栏。核对主题的居中代码，确保只跳过首次居中。按[刷新时的首屏状态](页面加载和导航.md#刷新时的首屏状态)检查刷新和再次换页。
+   正文的标题提示和脚注预览在第一次悬停、聚焦或触摸时才初始化。核对 `scripts/sitebuild/theme_vendor.py` 的 `ggTooltips`（标题用 mergeMap）、`ggFootnotes`（脚注用 switchMap）和主题挂载函数。若主题已按需初始化，先确认切换、淡出和关闭行为也一致，再删除对应补丁。

## 对照模板和搜索样式

用新版的同名文件对比 `overrides/partials/` 下的 `header.html`、`tags.html`、`nav-item.html`、`path.html`，把新版的改动合进来，保留标了「gg：」或注释说明的改动。`nav-data.html` 输出的数据结构要和 `nav-item.html` 的遍历方式一致（编号 `__nav_3_2_5` 按 `loop.index`，包括文件夹首页）。

本站用 Pagefind 搜索，`docs/css/search-dialog.css` 保留了能区分「减少动态效果」偏好的旧版主题样式。只有决定同步外观时才按文件头说明重新提取，保留末尾本站加的 MD3 样式，并核对 `docs/js/search.js` 使用的短类名。

## 再核对构建输出

在仓库根目录依次运行以下命令。

```sh
./build-preview.sh
uv run scripts/check_site.py
tests/run.sh unit
tests/run.sh site
python3 scripts/serve-preview.py --auto
tests/run.sh browser
```

对比新旧两份 `site/`。分别核对资源版本号、订阅生成时间和[阅读黑幕](构建流水线.md#阅读黑幕)每次构建都会变化的密文。正文如有差异，逐项查明原因。

+   站点地图里的 `~` 应与正文链接一致。检查 `site/sitemap.xml` 里没有 `%7E`。
+   订阅里的页内锚点要保持 `#…`，在阅读器里才会跳到本条内。Zensical 0.1.7 起会把它们补成完整网址，由 `scripts/sitebuild/feed_fulltext.py` 改回。若上游保留了页内锚点，只移除还原锚点的分支。相对地址、注释和禁止抓取的页面仍需处理。

## 预览回归

在桌面 Chrome 中打开预览。检查即时导航时用普通预览地址，Firefox、Android 版 Chrome 和存档回放模式已[关闭即时导航](页面加载和导航.md#换页和转场)。`tests/run.sh browser` 包含[即时导航](../tests/browser/test_instant_navigation.py)和[阅读黑幕](../tests/browser/test_reading_curtain.py)等自动测试。以下列出需要复查的交互和外观。

1.  **长表链接**　从游戏审批结果的目录点进 2017 年 10 月，再后退、前进，确认全程没有整页重载。检查普通页和长表页之间来回换页、窄屏横向滚动、折叠、页内查找、表头朗读及打印，确保没有双层滚动容器。
2.  **搜索**　打开搜索框（`/`），输入关键词，用上下键和回车跳转，按标签筛选。亮色和暗色都看一下，分别检查系统开启和关闭「减少动态效果」时的表现。
3.  **换页**　点几个站内链接，确认没有整页重载（页面不闪白、侧栏不跳）；浏览器前进、后退；点搜索结果。主题提供的 `window.document$`、`window.location$` 如果改名或去掉，`transition.js`、`nav-lazy.js` 等脚本会静默失效。
4.  **慢网和转场**　限速后直接打开带锚点的网址，应定位到目标小节。再按[慢网回归测试](页面加载和导航.md#换页和转场)检查换页和后退。启用动效时，旧正文应留在原位，逐行盖上黑条（暗色下为浅灰），新正文到达后淡入。
5.  **侧栏**　`check_site.py` 先会逐页核对模板和目录数据。在浏览器里打开一篇大文件夹里的条目（如 `game/防沉迷系统.html`），侧栏应列出整个文件夹，当前项在侧栏中间；点一个收起的文件夹（如「公司」），应就地展开而不跳转，再点它的箭头能收起；在手机宽度下打开菜单重复一遍。侧栏图标要显示出来（`css/nav-icons.css` 照搬了主题 `.md-nav__link svg` 的尺寸和透明度，主题改了要跟着改）。
6.  **标签页**　看一下瀑布流的块有没有叠在一起、间距是否均匀。`scripts/sitebuild/tags_page.py` 认的是主题标签列表的 HTML（带 `id` 的标题、里面一个 `span.md-tag`，后面跟一个链接列表）。结构变了它会让构建失败，按报错调整脚本里的正则。之后打开 `tags.html`，点几个标签筛选、切换排序、展开「其余 N 篇」。
7.  **其它脚本**　板块首页条目清单的排序、标签筛选、显示更多和后退恢复，侧栏旁提示框的排版（`sidebar-wrap.js`）、JPEG XL 图片和 AV1 视频的回退、Mermaid 图，换页之后都要正常。
8.  **改了外观的主题部件**　`md3.css` 按主题的类名改了回到顶部（`.md-top`）、窄窗口右下角的目录按钮（`.md-sidebar--secondary .md-sidebar-button`）、页脚（`.md-footer`、`.md-footer-meta__inner`、`.md-social__link`）、提示框、脚注、表格、灯箱；`footnotes.css` 改了脚注的悬浮预览（`.md-tooltip2[role="dialog"]`，开关是 `content.footnote.tooltips`）。类名变了，这些部件会悄悄变回主题原样（不会报错）。主题选择器的优先级变高也会盖掉这里的样式，目录按钮就是因为主题写的是 `.md-sidebar--secondary .md-sidebar-button` 才跟着写成两级。亮色、暗色下各看一次页脚和窄窗口的目录按钮。
9.  **侧边栏和目录**　反复跨过桌面和移动端断点，改变阅读宽度，展开和折叠提示框，检查侧边栏旁的文字绕排和下方标题。

    页头的菜单按钮由主题把 `label` 换成 `button`。主题负责左栏的 `inert`，`docs/js/a11y.js` 负责打开时把焦点移进抽屉、停用背后的内容。在窄屏打开网页，拉宽再换页，确认左栏仍可点击。缩回窄屏，打开抽屉，用 Esc 关闭抽屉，检查焦点回到按钮。

    主题在换页时解绑旧目录的点击监听器。点目录外部时，主题直接取消勾选，不触发 `change`。`docs/js/toc.js` 在事件冒泡到 document 时同步 `aria-expanded`。空格键由 `docs/js/a11y.js` 统一处理，回车键由主题处理。换页后分别用空格和回车打开目录。点外部关闭后检查展开状态，用 Esc 关闭后检查焦点是否回到按钮。
10. **音频**　直接打开音频页，再从普通页即时导航进入，检查时间链接、键盘快进、倍速菜单和换页暂停。模拟脚本下载失败，确认能使用原生控件，重新进入时能重试。
11. **[阅读黑幕](条目组件.md#阅读黑幕)**　检查未解锁时源码没有正文和章节标题，信息框、脚注编号仍可见。解锁后点目录、图片、脚注和返回箭头，再刷新确认重新遮住。若目录结构或 `window.document$` 有变化，核对 `reading_curtain.py` 的 `extract_toc` 和 `reading-curtain.js` 的 `mountContent`。
12. **脚注预览**　脚注切换时立即移除旧预览，普通移出保留淡出。用《Sony》第 4 条脚注的首次引用慢慢移入预览，检查 `footnotes.css` 里的 `.gg-footnote-gap` 与主题的上下偏移一致（16px）。淡出开始后，移回预览区域不应重新打开。用《Sony》测试连续悬停、按住编号拖出再松开、Esc、点击空白和滚出视口，确保预览不重叠、不残留。换页进入《灰度色调日》，检查首次悬停、键盘聚焦、移入预览内的链接和离开页面时的清理。触屏长按正文脚注编号时，`same-anchor.js` 通过聚焦打开预览。轻点仍跳转，预览打开时再次长按编号应显示原生菜单。
13. **换页后的内存占用**　在 Chrome 中循环切换游戏目录、《国际桥牌社》和《长津湖》60 次，分段强制垃圾回收，确认旧文章和事件监听器数量不随换页持续增长。

最后运行 `./build-preview.sh --drafts` 构建[排版测试页](条目组件.md#排版测试页)。在预览地址后加上 `mkdocs/测试/环绕.html` 等路径，直接打开或刷新各页，让页内检查脚本运行。宽窄屏、明暗主题下，右下角的自动检查都应通过。检查完再运行 `./build-preview.sh` 恢复不含草稿的预览。
