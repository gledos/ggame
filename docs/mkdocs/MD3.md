---
title: Material Design 3 视觉
description: "游戏和谐 Wiki 按 Material Design 3 重做的外观：设计原则，颜色、圆角、字阶、状态层、动效、间距等设计变量，按钮、标签、列表、提示框、脚注等组件的用法，并把每个组件和 Zensical 原生样式并排渲染对比。"
date: "2026-12-31T21:56:23"
page_assets: [slider]
dateCreated: "2026-12-19T21:27:09"
---

## 简介

2026年12月，游戏和谐 Wiki 的外观按 Google 的 Material Design 3（下称 MD3）[^m3] 重做了一遍：主页、标签页、各板块首页、条目页、致谢页，以及搜索框和图片灯箱。网站仍由 Zensical 生成，改动只覆盖它的 CSS 变量和类名，模板尽量不动。

本页记录这套外观：遵守的原则、设计变量和各个组件。凡是 Zensical 原本就有的组件，都在旁边放了一个小窗口，渲染同一段 HTML 在 Zensical 原生样式下的样子，可以直接对比。小窗口载入的是构建时生成的本页副本，副本去掉了本站所有样式表。

样式写在 `docs/css/md3.css`，其余页面各有自己的文件；维护时要注意的地方见仓库里的 [维护说明](https://github.com/gledos/ggame/blob/master/MAINTAINING.md)。

## 阅读设置

手机上的字号、字体、行距和宽度选项与标题并排。小屏放不下所有选项时，只需在卡片中间滚动，顶部和底部的按钮始终可见。

点顶栏的齿轮可以切换浅色、深色或跟随系统。齿轮随面板开合转动，面板从略小的位置放大到原尺寸，背景逐渐变暗。修改立即生效，偏好保存在当前浏览器里。

+   主题色有五种预设。在支持相对颜色语法的浏览器里，还可以选「自定义」，用取色器或输入六位十六进制色值。选取的颜色用来决定色调，链接和按钮的明度会随浅色、深色调整。
+   网站字体默认跟随系统，也可选择黑体、宋体，或输入本机已安装的字体名称，例如 `霞鹜文楷`。正文不下载字体。浏览器找不到指定字体或字形时会自动选用后备字体，代码块有独立的「代码字体」选项，默认使用 M PLUS 1 Code，也可以选 Ubuntu Mono、Kosugi Maru 或 Inconsolata。
+   正文行距有紧凑（1.55 倍）、标准（1.8 倍）和宽松（2.05 倍）三档。阅读模式隐藏常驻侧栏，让正文居中。有目录的条目在阅读模式下仍可用右下角的按钮展开目录。窄屏还可以打开导航抽屉。
+   正文字号有四档，选项用对应大小的字显示。选「大」或「特大」时，提示框里的字也会放大，信息框和脚注保持原样。正文宽度有窄、标准和宽三档。屏幕较窄时，正文最多占满可用空间，首页和标签页保持原来的布局。
+   关闭「显示外链图标」会隐藏网站标志和普通外链箭头，保留文件类型提示和表示需登录的锁。
+   「减少动效」会关闭齿轮转动、弹窗动画、水波纹、换页涂黑和回到顶部的动画。「默认揭开黑幕」会直接显示被遮住的内容，仍可点一下重新盖住。
+   「展开背景说明」控制条目里给大陆以外读者看的说明框。没有选过时，浏览器语言是大陆简体就收起，其他语言展开。改过以后按选择显示，单独点开或收起某一个说明框不影响其他的。宽屏时说明框像边注一样浮在正文右侧，收起时缩成一个小标签；旁边有信息框时排在信息框左边，展开后占满那一栏。

「恢复默认」会回到跟随系统、雾蓝色、系统字体、M PLUS 1 Code、标准字号、标准行距和标准宽度，重新显示外链图标，关闭阅读模式、手动减少动效和默认揭开黑幕，背景说明重新按浏览器语言决定。

## 原则

+   能点的东西一定看得出能点：正文链接用主题色并带下划线，按钮和标签有底色或边框，整行可点的列表在行末有 › 箭头；黑色文字一律不可点。
+   打开页面时不跳动、不闪烁：内容在构建时生成好，脚本只在点击、输入时工作。
+   全站一种底色，不给某个页面单独换背景色；标签不按数量改变字号。
+   同一种东西只有一种样子：字号、圆角、悬停效果、按钮高度、列表尺寸都取自同一组设计变量。
+   尽量沿用 Zensical 的组件。404 页面保留原来的终端动画，并提供搜索和返回首页的入口。
+   图标一律用 Material Design Icons 的实心（filled）版本；同一个板块在主页目录、面包屑导航、条目清单里用同一个图标，写在板块首页 front matter 的 `icon` 里。

## 设计变量

设计变量写在 `md3.css` 开头。新写样式时先用它们，不要写死数值。

### 站点标志

站标是一个带斜杠的手柄，左边有十字键，右边有四颗圆键。打开 [Xbox](../company/Microsoft/xbox.md)、[PlayStation](../company/Sony/playstation.md) 或 [Switch](../company/任天堂/switch.md)，页眉和手机菜单里的手柄会换成对应的款式。浏览器标签页始终显示浅蓝底的中立款手柄。

信息框中的单色标志可[按主题切换深浅两版](元数据侧边栏.md#图片)。浅色主题显示深色标志，深色主题显示浅色标志。
带底色的标志四周留白，图案按原图比例缩放。

### 外链图标

[外部链接符号](外部链接符号.md)里的图标跟随链接文字颜色。重画时只取标志本身，去掉应用图标的圆角底板。搜狐的双色狐尾用锯齿形留白分隔，澎湃新闻只取「澎」字，便于在正文大小下辨认。

### 颜色

以站点原来的蓝色为种子色，按 MD3 的色调规则取色，亮色、暗色各一套。在阅读设置里切换外观或主题色，下面的色块会跟着变。

| 色块 | 变量 | 用途 |
| --- | --- | --- |
| <span class="gg-swatch" style="background: var(--gg-primary)"></span> | `--gg-primary` | 主色：选中的按钮、焦点框、文字按钮 |
| <span class="gg-swatch" style="background: var(--gg-secondary-container)"></span> | `--gg-secondary-container` | 选中的标签、侧栏选中项、图标按钮、脚注编号 |
| <span class="gg-swatch" style="background: var(--gg-surface-container-low)"></span> | `--gg-surface-container-low` | 面板：列表、脚注、元数据侧边栏、页脚 |
| <span class="gg-swatch" style="background: var(--gg-outline-variant)"></span> | `--gg-outline-variant` | 标签、日期的边框，表格分隔线 |
| <span class="gg-swatch" style="background: var(--gg-works-container)"></span> <span class="gg-swatch" style="background: var(--gg-actors-container)"></span> <span class="gg-swatch" style="background: var(--gg-control-container)"></span> <span class="gg-swatch" style="background: var(--gg-sources-container)"></span> | `--gg-works-*` 等 | 主页四个板块分组的颜色，也用于各列表的圆形图标 |

### 代码块的等宽排版

[等宽字体](等宽字体.md)提供可切换字体的对齐样例和许可清单。

[漫展的旗帜](../activities/漫展.md#comicup-28-上的旗帜)需要按列对齐。代码块使用所选字体的西文子集，英文字母、数字和半角空格各占半格，汉字和全角标点由本机字体显示，各占一格。代码块不继承正文的字距。

代码块、行内代码和示例输出中的 Emoji 按完整字素簇占一格（1em），例如国旗、带肤色的手势和由多个字符组成的家庭表情。复制时保留原始字符。正文里的 Emoji 保持系统原有的宽度。

### 字阶

全站的字号只用四档，首页大标题这类展示字号除外。

| 变量 | 大小 | 用途 |
| --- | --- | --- |
| `--gg-font-label-s` | <span style="font-size: var(--gg-font-label-s)">11px 脚注</span> | 脚注、徽章里的数字 |
| `--gg-font-label-m` | <span style="font-size: var(--gg-font-label-m)">12px 日期</span> | 日期、所属板块、数量、说明小字 |
| `--gg-font-body-m` | <span style="font-size: var(--gg-font-body-m)">14px 按钮</span> | 按钮、标签、列表的说明、提示框正文 |
| `--gg-font-body-l` | <span style="font-size: var(--gg-font-body-l)">16px 标题</span> | 列表标题、面板标题、搜索栏 |

### 字重

字重也只有两档：标题（面板标题、提示框标题、列表标题、正文的二级标题）用 `--gg-weight-title`（600），标签、按钮、徽章和数字用 `--gg-weight-label`（500）。

### 圆角

MD3 的四档圆角：`--gg-radius-s`（8px）、`-m`（12px）、`-l`（16px）、`-xl`（28px）。全站按东西的大小分级使用：

| 类别 | 圆角 | 例子 |
| --- | --- | --- |
| 大面板 | `--gg-radius-xl`（28px） | 主页目录、条目清单、标签页的筛选区、脚注、首页横幅 |
| 内容块 | `--gg-radius-block`（16px） | 提示框、元数据侧边栏、代码块、表格、图片 |
| 小元件 | `--gg-radius-s`（8px） | 未选中的标签、按钮组中间的按钮 |
| 胶囊形 | 高度的一半 | 按钮、选中的标签、面包屑导航、搜索栏 |

面板里还有一层圆角时，里面的圆角等于外面的圆角减去两者之间的间距，内外两条圆弧才同心。列表的行就是这样算的：`--gg-list-radius` = `--gg-radius-xl` − `--gg-list-pad`。[^shape]

### 状态层

鼠标移到能点的东西上时，盖上一层元素自身文字颜色的 8%，这是 MD3 的状态层。[^states] 蓝字按钮出现的是浅蓝的一层，白字实心按钮是浅白的一层，亮暗模式都不用另写。

+   背景透明的元素：`background-color: var(--gg-state-hover)`
+   有底色的元素：底色写进 `--gg-fill`，悬停时 `background-color: color-mix(in srgb, currentcolor 8%, var(--gg-fill))`。不用内阴影来画：颜色里有 `currentcolor` 的内阴影，浏览器不会渐变，会在过渡到一半时突然变色

阅读设置里的选项、开关和按钮，以及搜索框里的示例词、筛选标签、返回和筛选按钮，都和正文共用同一套水波纹。按住时会出现水波纹：从按下的位置扩散开，按住不放就一直留着，松手后淡出，颜色同样是文字颜色，不透明度 12%。做法和时间照抄 Google 的 Material Web（扩散 0.45 秒，至少显示 0.225 秒，淡出 0.375 秒）。[^ripple] 触屏上先等 0.15 秒，手指是在滚动页面就不出现；用键盘时不出现；系统设置了「减少动态效果」或在阅读设置里开启「减少动效」时也不出现。上面「示例」面板里的组件都可以按住试试。

胶囊形和圆形的按钮，按下时变成圆角方形，松手弹回；连接按钮组、选项卡两端的滚动按钮、阅读设置里的按钮和搜索框里的示例词都一样。

用键盘的 Tab 键移动时，所有链接、按钮、标签、列表行都显示同一种焦点框 `--gg-focus-ring`（2px 主色），用鼠标点击时不显示。焦点框出现时先往外扩到 6px，再缩回 2px（0.6 秒），照 Material Web 的焦点框，让人一眼看出焦点跳到了哪里。

### 动效

选择自定义主题色或字体时，输入区在 320 毫秒内展开，收起用 220 毫秒。

在主要用触屏操作的窄窗口里，页面会隐藏「回到顶部」按钮。其它情况下，点这个按钮后，页面在 320 毫秒内滚回页首，接近顶部时减速。滚轮、触摸或按键可以中断滚动。

颜色、底色、状态层的变化用 `--gg-motion-fast`（0.15 秒）；圆角这类形状变化用 `--gg-motion-shape`（0.35 秒，略带回弹，MD3 Expressive 的「空间」缓动）。[^motion] 例如按钮组里选中一个按钮时，它的底色很快换好，形状则弹一下变成胶囊形。

滚动正文时，页内目录直接高亮当前小节。鼠标移到目录链接上或用键盘聚焦时，仍有颜色过渡。

按下首页或搜索框里的「随便看一篇」，骰子会转动 24°，稍微回摆，再回到原位。窄屏和桌面阅读模式下，页内目录从右下角的按钮旁展开，按钮变成叉号。按 Esc 可以收起目录。系统开启「减少动态效果」时跳过这两处动画。

换页时新页面迟迟不到，当前页面会先被黑条涂掉一部分，再淡出，换成 MD3 Expressive 的加载动画：一个图形边转边变，依次是星芒、饼干、五边形、药丸、太阳等七种形状。加载动画出现时，右下角的目录按钮暂时隐藏。开启「减少动效」时不播放。

### 阴影

照 MD3 的高度分级，只用三级：按钮悬停时 `--gg-elevation-1`；浮在页面上的东西（例如回到顶部按钮）`--gg-elevation-3`，回到顶部按钮悬停时升到 `--gg-elevation-4`。其它组件都是平的，用底色和边框区分层次。图像比较滑块的把手叠在图片上，阴影另外调深。

### 间距

面板之间、面板和上下正文之间都隔 `--gg-space-section`（32px）：宽屏首页横幅、板块目录、最近更新、标签页的筛选区和列表、条目清单、脚注、页底日期。

### 尺寸

+   标签类的高度 `--gg-chip-h`（32px）：标签、带图标的标签、面包屑导航。
+   按钮两档高度：`--gg-btn-s`（40px，一般按钮、文字按钮、图标按钮、分页）和 `--gg-btn-m`（56px，首页大按钮、按钮组、搜索栏）。
+   列表：`--gg-list-pad`（面板内边距）、`--gg-list-gap`（行间距 2px）、`--gg-list-icon`（行首图标 40px）、`--gg-list-chevron`（行末箭头的位置和大小）。

以后新加的样式，先找上面的设计变量；没有合适的再加新变量，并写进本页。

## 组件

每节先说明组件的用法。「示例」面板里是本站真正的组件，可以点、可以悬停；Zensical 原本就有的组件，旁边放了它在 Zensical 原生样式下的样子作对比。

### 正文链接

主题本来就给链接加下划线，这里改成细一点、浅一点的线，悬停时变实。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">本站</p>
<div id="demo-links" markdown>

条目里的链接，例如 [写作规范](写作规范.md) 和 [信息框](元数据侧边栏.md)，是蓝色带下划线的文字。

</div>
</div>
<div class="gg-compare__side">
<p class="gg-compare__label">Zensical 原生</p>
<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-links" title="Zensical 原生样式的正文链接" loading="lazy" style="height: 4.45rem"></iframe>
</div>
</div>

### 按钮

+   实心按钮、色调按钮：首页的「浏览游戏条目」「随便看一篇」，宽屏 56px 高，窄屏 48px 高，和搜索栏一样。
+   文字按钮 `.gg-text-btn`：蓝色文字，没有底色。标签页的「清除筛选」「展开其余 N 篇」，以及长页面里一次开合一节提示框的「全部展开 / 全部收起」（例如 [网络游戏出版合规讲座](../censorship/游戏审查要求笔记/网络游戏出版合规讲座.md)）。
+   图标按钮 `.gg-icon-btn`：首页「最近更新」旁的 RSS 按钮是圆形。「板块分类」旁的「全部标签」加了 `.gg-icon-btn--label`，图标后面带文字，拉长成胶囊形，高度和底色不变。
+   连接按钮组 `.gg-button-group`：标签页的「按数量」「按名称」，各板块首页条目清单的「最近更新」「创建时间」（用矮一档的 `.gg-button-group--s`，箭头表示从新到旧还是从旧到新）。几个按钮挨在一起，组的两端是圆头；选中的那个整个变圆、换成主色。

+   播放按钮 `.gg-play`：信息框里收听、观看的入口，第一个是实心按钮，其余是色调按钮，前面是平台图标，后面是外链标志。桌面高 40px，手机高 48px，铺满信息框的宽度，见 [播放入口](元数据侧边栏.md#播放入口)。
+   [X 帖子](../game/index.md#时光杂货铺)下的「加载帖子」按钮 `.gg-btn--x` 带有 X 标志。浅色模式下黑底白字，深色模式下白底黑字。点击后才连接 X。
+   搜索栏 `.gg-searchbar`：首页和各板块首页的搜索框，点了打开站内搜索；从板块首页打开时只搜这个板块。搜索框为空且未选标签时，可以点「随便看一篇」，从当前板块或全站随机打开一篇条目。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">示例</p>
<div class="gg-demo-row">
<a class="gg-btn gg-btn--filled" href="../game/index.html">浏览游戏条目</a>
<a class="gg-btn gg-btn--tonal" href="../game/index.html" data-gg-random><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><circle cx="8.5" cy="8.5" r="1.3" fill="currentColor"/><circle cx="12" cy="12" r="1.3" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.3" fill="currentColor"/></svg>随便看一篇</a>
<a class="gg-text-btn" href="../tags.html">全部标签</a>
<a class="gg-icon-btn gg-icon-btn--label" href="../tags.html"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5.5 7A1.5 1.5 0 0 1 4 5.5 1.5 1.5 0 0 1 5.5 4 1.5 1.5 0 0 1 7 5.5 1.5 1.5 0 0 1 5.5 7m15.91 4.58-9-9C12.05 2.22 11.55 2 11 2H4c-1.11 0-2 .89-2 2v7c0 .55.22 1.05.59 1.41l8.99 9c.37.36.87.59 1.42.59s1.05-.23 1.41-.59l7-7c.37-.36.59-.86.59-1.41 0-.56-.23-1.06-.59-1.42"/></svg>全部标签</a>
</div>
<div class="gg-demo-row">
<div class="gg-button-group" role="group" aria-label="示例：连接按钮组">
<button type="button" aria-pressed="true">按数量</button>
<button type="button" aria-pressed="false">按名称</button>
</div>
<button type="button" class="gg-searchbar" data-gg-search-open>
<svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
<span>搜索条目</span>
<kbd aria-hidden="true">/</kbd>
</button>
</div>
</div>
</div>

Zensical 原生的按钮是 `.md-button`，本站已不再使用。

### 标签

全站的标签只有一种样子 `.gg-tag-chip`：小圆角、浅色边框，前面一个浅色的 `#`。条目标题下、标签页的筛选标签、板块条目清单每一行里都用它；条目清单里空间小，用紧凑尺寸 `.gg-tag-chip--dense`。标签页的筛选标签选中后换底色、变成胶囊形，不加勾，免得把后面的标签挤走。从条目的标签点进标签页时，那个标签的列表和上面对应的筛选标签换成浅蓝底，用过筛选或排序后恢复。

标签页的筛选是分面筛选：选中一个标签后，和它有共同条目的标签保持原样，数字变成「再选它还剩几篇」；没有共同条目的标签变暗，只调浅文字和边框，仍然看得出能点，点了就改成只选它。选两个以上标签时，下面显示一个合并的列表，标题是「#steam + #腾讯」这样的写法。

带图标的标签 `.gg-chip`（首页的联系方式）和它同高、同边框，前面是图标而不是 `#`。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">示例：标签、紧凑标签、选中的筛选标签、变暗的筛选标签、没有 # 的筛选标签、带图标的标签</p>
<div class="gg-demo-row">
<a class="gg-tag-chip" href="../tags.html#steam">steam</a>
<a class="gg-tag-chip gg-tag-chip--dense" href="../tags.html#steam">steam</a>
<a class="gg-tag-chip gg-filter-chip" aria-pressed="true" href="../tags.html#steam">steam<span class="gg-filter-chip__count">32</span></a>
<a class="gg-tag-chip gg-filter-chip gg-filter-chip--dim" href="../tags.html#动画">动画<span class="gg-filter-chip__count">35</span></a>
<a class="gg-tag-chip gg-filter-chip gg-filter-chip--plain" href="../technology/WAPI.html">明基 P50</a>
<a class="gg-chip" href="https://github.com/gledos/ggame/issues"><span class="twemoji"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 2A10 10 0 0 0 2 12c0 4.42 2.87 8.17 6.84 9.5.5.08.66-.23.66-.5v-1.69c-2.77.6-3.36-1.34-3.36-1.34-.46-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.87 1.52 2.34 1.07 2.91.83.09-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.92 0-1.11.38-2 1.03-2.71-.1-.25-.45-1.29.1-2.64 0 0 .84-.27 2.75.1.79-.22 1.65-.33 2.5-.33s1.71.11 2.5.33c1.91-1.29 2.75-1.02 2.75-1.02.55 1.35.2 2.39.1 2.64.65.71 1.03 1.6 1.03 2.71 0 3.82-2.34 4.66-4.57 4.91.36.31.69.92.69 1.85V21c0 .27.16.59.67.5C19.14 20.16 22 16.42 22 12A10 10 0 0 0 12 2"/></svg></span>GitHub issues</a>
</div>
</div>
</div>

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">本站</p>
<div id="demo-tags" markdown>
<nav class="md-tags"><a class="gg-tag-chip" href="../tags.html#steam">steam</a><a class="gg-tag-chip" href="../tags.html#动画">动画</a></nav>
</div>
</div>
<div class="gg-compare__side">
<p class="gg-compare__label">Zensical 原生</p>
<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-tags" title="Zensical 原生样式的标签" loading="lazy" style="height: 4.35rem"></iframe>
</div>
</div>

### 时间线筛选

长时间线可以按专题筛选（例如 [WAPI](../technology/WAPI.md)）：上面一排是和标签页排序开关同样的连接按钮组（全部、机构、机型、事件），选了一组后，下面出现这一组的专题，样式和标签页的筛选标签一样，只是前面没有 #。选专题时只显示这个专题的段落，按钮下方写着「显示 5 / 95 段」。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">示例：可以点</p>
<div class="gg-timeline-filter" data-gg-timeline data-group="all">
<div class="gg-button-group" role="group" aria-label="示例：按专题筛选">
<button type="button" aria-pressed="true" data-gg-tl-group="all">全部</button>
<button type="button" aria-pressed="false" data-gg-tl-group="a">颜色</button>
<button type="button" aria-pressed="false" data-gg-tl-group="b">形状</button>
</div>
<ul class="gg-timeline-filter__chips" data-gg-tl-group="a" aria-label="颜色" hidden>
<li><button type="button" class="gg-tag-chip gg-filter-chip gg-filter-chip--plain" aria-pressed="false" data-gg-tl-topic="demo-blue">蓝色</button></li>
<li><button type="button" class="gg-tag-chip gg-filter-chip gg-filter-chip--plain" aria-pressed="false" data-gg-tl-topic="demo-green">绿色</button></li>
</ul>
<ul class="gg-timeline-filter__chips" data-gg-tl-group="b" aria-label="形状" hidden>
<li><button type="button" class="gg-tag-chip gg-filter-chip gg-filter-chip--plain" aria-pressed="false" data-gg-tl-topic="demo-round">圆形</button></li>
</ul>
<p class="gg-timeline-filter__status" aria-live="polite" hidden></p>
</div>

第一段：属于「蓝色」和「圆形」。
{: .tl .demo-blue .demo-round }

第二段：属于「绿色」。
{: .tl .demo-green }

第三段：不属于任何专题，只在「全部」里显示。
{: .tl }

</div>
</div>

### 列表

浅色面板里一行一行的链接：主页的板块目录和最近更新、各板块首页的条目清单、[标签页](../tags.md)、[致谢](致谢.md)。行末是 › 箭头（外链是斜箭头），整行可点。这些列表由构建脚本生成，Zensical 没有对应的组件。

主页板块目录、最近更新和标签页共用一套图标底板。「作品」用蓝色八瓣花，「平台与对象」用粉色圆角方形，「审查与规则」用绿色圆角八边形，「资料与线索」用橙色圆角菱形。条目上方的面包屑沿用板块图标的颜色，侧栏保留原来的胶囊形选中效果。

主页的板块目录在手机上排两列，平板和电脑排四列。列很窄时图标和行内间距收紧一档，板块名和箭头仍在一行。最近更新和各板块首页的条目清单在手机上是一列，平板和电脑是两列。主页的四个分组顶部对齐，各按自己的板块数决定高度；标签页的卡片放得下两栏时按瀑布流排列，不留大块空白。

各板块首页的标题前有和主页同款的板块图标，下面依次是介绍、搜索栏和条目清单；跳到「简易内容」等小节的按钮在「条目清单」标题的右边。条目清单先显示 20 篇，点「显示更多」再加。标签按钮展开后可以按标签筛选，用法和标签页一样。

下面是主页板块目录的一块：

<div class="wiki-directory wiki-group-works" markdown="1">

<p class="gg-directory__title">作品</p>

- [:material-gamepad: 游戏](../game/index.md){ title="游戏不同版本的内容修改、下架和运营限制" }
- [:material-file-video: 视频](../video/index.md){ title="电影、剧集、动画的播映、剪辑与下架" }

</div>

### 提示框

每种提示框归到一个色系，底色是该色系调得很淡的颜色，图标和展开箭头用该色系的深色：

+   蓝：备注、摘要、信息、日期、邮件
+   绿：提示、成功
+   琥珀：警告、疑问、示例
+   红：危险、失败
+   玫红：规则
+   中性灰：引用（用得最多，所以最淡）

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">本站</p>
<div id="demo-callouts" markdown>

> [!note] 备注
> 蓝色系。

> [!tip] 提示
> 绿色系。

> [!warning] 警告
> 琥珀色系。

> [!danger] 危险
> 红色系。

> [!quote] 引用
> 中性灰。

</div>
</div>
<div class="gg-compare__side">
<p class="gg-compare__label">Zensical 原生</p>
<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-callouts" title="Zensical 原生样式的提示框" loading="lazy" style="height: 26.75rem"></iframe>
</div>
</div>

### 相关链接

只有标题和一个列表的摘要框显示成分段列表：每条是一块白底的小面，彼此隔 2px。整条只有一个链接的条目整行可点，行末有箭头；带说明文字的条目（「链接, 网站, 日期.」）照常显示成文字加链接。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">本站</p>
<div id="demo-related" markdown>

> [!abstract]+ 相关链接
>
> +   [写作规范](写作规范.md)
> +   [信息框](元数据侧边栏.md)

</div>
</div>
<div class="gg-compare__side">
<p class="gg-compare__label">Zensical 原生</p>
<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-related" title="Zensical 原生样式的相关链接" loading="lazy" style="height: 7.6rem"></iframe>
</div>
</div>

### 表格

表头和行之间只用细线分隔，悬停的行换成面板底色。

日期、编号等短字段挤在一起容易断行时，可用 `<div class="gg-table-natural" markdown>` 和 `</div>` 包住表格，表格前后各留一个空行。
表格按内容的自然宽度排版，窄屏上可以左右滑动。在支持滚动驱动动画的浏览器中，哪一侧还有内容，哪一侧的边缘就会渐隐。见 [Minecraft 的语言选项](../game/Minecraft.md#语言选项)。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">本站</p>
<div id="demo-table" markdown>

| 地区 | 状态 |
| --- | --- |
| 大陆 | 下架 |
| 美国 | 可购买 |

</div>
</div>
<div class="gg-compare__side">
<p class="gg-compare__label">Zensical 原生</p>
<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-table" title="Zensical 原生样式的表格" loading="lazy" style="height: 9.8rem"></iframe>
</div>
</div>

### 内容选项卡

选中的选项卡是主色文字，下面一条带圆头的指示条。标签一行放不下时，两端出现圆形的滚动按钮，按下时变成圆角方形，标签在按钮旁边渐隐；也可以直接横向拖动。选项卡里再套一层选项卡时，里面那层改用小号的连接按钮组，选中的是主色胶囊，和外层区分开；写法不变，都是 `===`。

<div class="gg-compare" markdown>
<div class="gg-compare__side" markdown>
<p class="gg-compare__label">本站</p>
<div id="demo-tabs" markdown>

=== "国服"

    国服的内容。

=== "国际服"

    国际服的内容。

</div>
</div>
<div class="gg-compare__side">
<p class="gg-compare__label">Zensical 原生</p>
<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-tabs" title="Zensical 原生样式的内容选项卡" loading="lazy" style="height: 6.95rem"></iframe>
</div>
</div>

### 脚注

整块是浅色面板，每条来源一块白底，编号放在圆标里；字号比正文小一档。存档链接（Internet Archive、Archive Today）和其它脚注链接一样，是普通的蓝字链接。回到正文的箭头平时是浅色，鼠标移到这条脚注上才变深；被引用多次的脚注在箭头后标 a、b、c，每个都能跳回对应的引用处。点正文里的脚注编号跳过来时，那一条换成浅蓝底。鼠标停在正文的脚注编号上，会弹出小框预览这条脚注；触屏没有预览，点了直接跳过去。

本页底部的脚注就是本站的样子，下面是 Zensical 原生的样子：

<iframe class="gg-compare__native" src="MD3-native.html?demo=demo-footnotes" title="Zensical 原生样式的脚注" loading="lazy" style="height: 8.95rem"></iframe>

### 图片灯箱

点正文里的图片会打开灯箱，它是本站自己写的，取代了 Zensical 自带的 GLightbox。图片从原来的位置放大到接近整个窗口，关闭时再飞回去，照 MD3 的容器变换；很高的长截图按宽度显示，上下滚动。关闭、上一张、下一张是圆形的色调按钮，窄窗口也可以左右滑动换图。说明和按钮放在图片下面或右边，哪边能让图片更大就放哪边。

+   对照图：表格同一行的修改前、后两张图合成一组，用连接按钮组选滑块、并排或切换。两张图位置或大小略有出入时自动对齐。
+   AI 增强：图片太小、放大后会糊时出现，用 [WebSR](https://github.com/sb2702/websr-webgl) 在读者自己的显卡上计算，图片不会上传。计算时按钮里显示 MD3 Expressive 的加载动画。
+   透明又偏暗的图片会垫一块浅色底板。
+   键盘：←、→ 换图，↑、↓ 在切换模式里看修改前、后，Esc 关闭。

图片加上 `{data-footnote="poster"}` 后，灯箱说明末尾会显示本页脚注 `[^poster]` 的编号。点编号会关闭灯箱，跳到图片来源。可以点下面的海报试试。[^poster]

在识别出的存档回放中，点图片直接打开原图。如果脚本能运行，来源脚注编号会显示在图片旁边。

![《天降》海报。点开后，这段说明显示在图片下面或右边。](https://media.gledos.science/ggame/video/天降/Falling_from_the_Sky.webp){ width="240" data-footnote="poster" }

### 视频

YouTube 视频是一张居中的卡片：16:9 的封面，中间是圆形播放按钮，下面写说明和「在 YouTube 打开」。点了封面才连接 YouTube，播放按钮变成加载动画，连上后播放器在原地淡入，页面不动。10 秒没连上时，视频框里显示火墙标志，提示可能被 [GFW](../censorship/技术/GFW.md) 屏蔽，可以重试；之后又连上了，提示自动消失。封面取不到时显示浅色底板。写法见 [视频](图片和媒体.md#视频)。

[![《Metal Storm》的多重卷轴](https://media.gledos.science/ggame/game/彩虹六号：围攻/metal-storm.jxl)](https://www.youtube.com/watch?v=D_xGOAnpCqQ&t=65s){ .gg-video }

### 数值滑块

拖动竖条或点按轨道可以调节数值。用 Tab 键选中滑块后，方向键每次调一格，Home 和 End 跳到两端。
[隐蔽的追踪水印主题](../theme/隐蔽的追踪水印主题.md#实例) 用它调节水印的色差。

<div data-gg-slider="%">
  <label for="gg-slider-demo">示例值</label>
  <input id="gg-slider-demo" type="range" min="0" max="100" step="5" value="40">
  <output for="gg-slider-demo">40%</output>
</div>

### 音频

播客和音乐共用一个播放器：封面和标题，进度条，一排控制按钮，下面露出当前的一句转录稿或歌词。写法见 [音频](图片和媒体.md#音频)。

+   进度条是 MD3 滑块 `.gg-slider`，音量也用它：竖条把手，两边各留一点空，按住时把手变细。播放时已播放的一段变成流动的波浪（MD3 Expressive），暂停时变回直线；章节之间留缺口，已缓冲的部分颜色深一些。
+   播放按钮和视频封面上的是同一种，暂停时是胶囊形，播放时变成圆角方形，加载时换成站内的加载动画。其余按钮是图标按钮和小号连接按钮组，搜索框是搜索栏。下载按钮平时只有图标，点一下展开成格式、时长和大小，再点才下载；鼠标或键盘焦点不在上面时，5 秒后收回。
+   倍速按钮弹出 MD3 菜单 `.gg-menu`，当前的速度前面打勾、换成浅色底。菜单显示在最上层，下面放不下时翻到按钮上面；方向键移动，按 Esc 或点外面关闭。
+   平时只露出当前的一句稿子，不带时间，跟着播放换。一行放不下时，按这一句的时长先停 20%，再用 60% 的时间滑到结尾，最后停 20%；暂停时停在原处，开启「减少动效」时改用省略号。点这一句，或点「转录稿」「歌词」按钮，展开成整栏，出现搜索框，可以自己滚动；点「节目介绍」换成介绍；再点一次回到平时的一句。展开时高度平滑变化，互换时旧的一栏滑出、新的滑入，开启「减少动效」时直接切换。
+   节目介绍全部展开，里面的时间点了就跳过去，列表里的时间就是章节，当前章节换成浅色底。转录稿在自己的滚动区里显示，当前的一句换成浅色底并保持在视野里；自己滚动后停止跟随，出现「回到当前句」。展开后点哪一句就跳到哪一句，右键可以复制那一句的链接。
+   点播放之前不下载音频。没有脚本时显示浏览器自带的播放器和转录稿文件的链接。开启「减少动效」时进度条一直是直线。

### 其它

+   元数据侧边栏：浅色面板，不画分隔线，像维基百科的信息框，见 [信息框](元数据侧边栏.md)。里面的 `2021-09-09` 这类日期用等宽数字，上下几行能对齐。
+   [信息框时间线](元数据侧边栏.md#时间线)的日期用 12px，事件说明用 14px，两处的脚注编号都用 11px。空心圆标记事件，短横线表示结束，圆头竖线向下渐隐表示延续。各字段按蓝、紫、青、琥珀的顺序换色。
+   面包屑导航：标题上方的「首页 › 板块 › 条目」，每一级是带板块图标的胶囊形文字按钮。一行放不下时整级换到下一行，末尾的条目名过长时省略。
+   条目的标签：放在标题下面（Zensical 原本放在标题上方、紧贴面包屑导航）。
+   页底日期：「创建」「更新」两项，日历图标加文字，颜色和脚注文字一样浅。不能点，所以不加边框。
+   搜索框：Pagefind 的搜索对话框在输入前给出三个可点击的示例。结果用暖色标出命中词，按方向键选中一行时，整行底色变成蓝色。输入时可以正常键入 s、f 和 /。在识别出的存档回放中，搜索入口通往[条目索引](../catalog.md)。禁用脚本后也能用浏览器在索引页查找标题。
+   条目标题：手机上字号是正文的 1.6 倍，行距也收紧，长标题少占几行，但不截断。
+   键盘和读屏软件：窄屏的导航抽屉收起时不进 Tab 顺序，打开后焦点进抽屉，按 Esc 收起。图片灯箱关闭后焦点回到原来的图片。黑幕只是视觉上的遮挡，读屏软件会直接念出里面的文字，并说明这是黑幕。换页、筛选和翻页的结果会播报。
+   元数据侧边栏旁边的提示框：收窄的和绕排的离侧边栏一样远（`--gg-infobox-gap`，16px）；绕排时文字离提示框右边缘再留 16px（`--gg-infobox-text`）。表格放得下就排在侧边栏旁边，放不下整张排到侧边栏下方，不挤成窄条。
+   任务清单 `- [ ]`：MD3 的方形复选框，勾上后填主色、画勾。
+   [图像比较滑块](图像比较滑块.md)：分隔线和把手是白色加阴影，把手是 MD3 滑块那样的竖条，按住拖动时变细。在存档回放或禁用脚本时，两张图并排显示。
+   幻灯片转写 `.gg-slide`：把讲座 PPT 的一页抄成文字时用，白底卡片，第一段是小号灰字的页眉，例如 [网络游戏出版合规讲座](../censorship/游戏审查要求笔记/网络游戏出版合规讲座.md)。

[^m3]: *[Material Design 3](https://m3.material.io/)*, Google. (参照 2026-12-19).
[^shape]: *[Shape – Material Design 3](https://m3.material.io/styles/shape/overview)*, Google. (参照 2026-12-19).
[^motion]: *[Easing and duration – Material Design 3](https://m3.material.io/styles/motion/easing-and-duration/tokens-specs)*, Google. (参照 2026-12-19).
[^poster]: 海报取自 [天降](../video/天降.md) 条目，原图见 <https://zh.wikipedia.org/wiki/File:Falling_from_the_Sky.jpeg>。
[^ripple]: *[Ripple – Material Web](https://material-web.dev/components/ripple/)*, Google. (参照 2026-12-19).
[^states]: *[States – Material Design 3](https://m3.material.io/foundations/interaction/states/overview)*, Google. (参照 2026-12-19).
