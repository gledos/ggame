# 存档与 Zotero

维护者 Lia 在本机存档来源的日常用法，其他人不用照做。写条目的步骤见 [Lia 的工作流程](LIA-WORKFLOW.md)。脚本出了问题，或要发频道、改网站规则、设置本机时，再读[存档细节和故障处理](LIA-ARCHIVE-DETAILS.md)里对应的一节。

## 存档流程

每个来源默认都存进本地 Zotero，并做网络存档。`scripts/archive/archive.py` 依次做这些事：

1.  下载原网页，先查 Internet Archive 已有的快照，从最老的查起（最老三份，再加最新一份），正文对得上就直接沿用，不再存新的。比所引内容的日期早一天以上的不沿用，日期看 `--since`、`--date`，没有就看网页上写的。原网页已经没了、只有更早的快照时才用它，输出里写「需要人工看一下」。
2.  没有合用的旧快照，才用 Internet Archive 的 API 存新的。旧的、新的都要和原网页比较正文，确认不是验证页、登录页或空白页；拿不准时交给本机的 Qwen 服务判断；[eco](LIA-WORKFLOW.md#eco-开关) 关着时不问，输出里写「需要人工看一下」的，自己打开快照核对。
3.  两样都不行时，在[虚拟屏幕](LIA-ARCHIVE-DETAILS.md#虚拟屏幕和人机验证)里提交 archive.today。archive.today 已有旧快照时，和现在的正文对得上就沿用；对不上就存新的，并在提示里列出旧快照。原网页已经打不开时只找旧快照。
4.  在 Zotero 建文件夹和条目，加本地快照（网页或 PDF）和存档链接。
5.  两种网络存档都没存成，或者存下的漏了图时，列入 ggame Archive 频道的[待发清单](#频道待发清单)。标明没有参考图片的，漏图不列入（见[参考了什么](#参考了什么)）。
6.  打印脚注。

**存档不要挡住写稿**：确定要用一个来源就把它放进后台存，接着读资料、写正文，不要停下来等，也不要用 `sleep` 轮询。几个来源一起存时用：

```sh
python3 scripts/archive/batch.py docs/路径/页面.md 结果文件夹 键=网址 '键=网址 --date 2026-12-27'
```

它同时处理三个来源，每完成一个就把脚注写进 `结果文件夹/键.log`，已经有脚注的跳过，可以放心重跑。写稿时先用「键」占位，存完再换成脚注。条目页面还没建好也可以先存。

Lia 说存档延后时，写稿先用 `--zotero-only`，把要补的记进 `待存档.md`，格式和补存的办法见[延后的存档](LIA-ARCHIVE-DETAILS.md#延后的存档)。

### 看输出

+   **「没有存成：」**：来源还缺网络存档、本地正文，或者快照不是新的，脚注先不要用。`batch.py` 也会显示这一行，原样重跑会再存一次。
+   **「暂时取不到，没有核对正文」**：Internet Archive 正忙，脚注先用着，交稿前打开那份快照核对一次。
+   **「旧快照和现在的网页对不上」**：看引用的是哪个时候的内容，引用旧内容就改用旧快照。
+   **作者、网站、日期**是自动识别的，不对时加 `--author`、`--site`、`--date`、`--title` 重跑，已经建立的条目和链接不会重复建立。发布日期只在网页或网址里找得到依据时才采用，否则留空并提醒，需要时用 `--date` 指定。
+   **限流**：脚本自己排队，到时接着做，不用重跑。停着的时候不要换代理、换标识或另写脚本去抓，否则会被封一小时以上。
+   **退出码 3**：archive.today 要人机验证，没有写脚注，批量存档时其它来源照常存完。这时做两件事：在对话里请 Lia 用平时的浏览器打开 <http://127.0.0.1:6080/vnc_lite.html> 点一次验证；同时把原来的命令加 `--wait` 放进后台重跑（`batch.py` 写在最前面），Lia 一通过就自动接着存。
+   不要因一次验证失败而跳过后续所有来源。先处理其它工作，稍后重试。重试仍失败的在批次记录注明，不把验证页当作快照。

文字存全了，图也可能漏（知乎的 archive.today 快照很常见，Internet Archive 也有），脚本的抽查不保证找全。引用的内容要靠图说明时，自己打开看一眼。

### 登录和浏览器

+   **不能打断 Lia 用电脑。** 后台任务不控制 Mac 上的浏览器窗口：窗口跳到最前面一次，输入法里没上屏的字就没了。不要直接对 `ggame-archive` 运行 `agent-browser`，列标签页也不行，确实要用时看[浏览器窗口](LIA-ARCHIVE-DETAILS.md#浏览器窗口)。
+   **小红书不用 Lia 的账号**：它把第三方脚本当成违规，警告过账号。不读取、不复制它的 Cookie，也不在 `ggame-archive` 窗口里登录后用脚本打开。不登录看不到的就跳过。
+   知乎、NGA 等由脚本读取 Chrome 里的登录，不用再到别处登录。日志说「系统不让读取 Chrome 的文件」时，先找不用登录的来源，处理办法见[登录](LIA-ARCHIVE-DETAILS.md#登录)。
+   锁推等只有 Lia 的账号看得到的，以及哔哩哔哩视频的字幕，照[要登录才能看的内容](LIA-ARCHIVE-DETAILS.md#要登录才能看的内容)做。账号随时可能消失，看到就先存。

## 搜已有的资料

`search.py` 一次搜条目、本机 Zotero 的网页和 PDF、`ggame-handoff` 的批次快照。它只读，不联网，繁简都认：

```sh
uv run scripts/archive/search.py 网信办 约谈
uv run scripts/archive/search.py '下架|移除' VPN --in zotero,handoff
```

+   几个词都要有，用 `|` 隔开的有一个就行。`--page 板块/页面` 只看这一页的来源，其它选项见脚本开头。
+   同一网址合并成一条，写明哪些页面用过。摘句只用来判断值不值得读，引用前打开列出的文件看上下文。
+   文件不在本机的 Zotero 条目只能搜到标题。扫描的 PDF 和坏文件搜不到，用 `--unread` 列出。
+   关键词找到的太少、或者不知道来源用了什么说法时，加 `--similar '一句话'`，另外列出 5 条意思相近的。常有不相关的，只当线索。
+   它提示有资料没进索引时，在后台运行 `uv run scripts/archive/similar.py --update`。可以随时中断，重跑会接着做。

## 读原网页和旧快照

写稿时要看来源原文，用 `read.py` 存成网页和文本。它只读，不提交存档，也不写 Zotero。在工作树根目录运行：

```sh
uv run scripts/archive/read.py 输出目录 --page 标签=板块/页面
```

`--page` 读旧页引用的全部 Internet Archive 快照，旧页默认取自 `origin/master`，用 `--base` 换别的版本。单读几份时写 `名字=来源`，来源可以是 Internet Archive 或 archive.today 的快照网址、archive.today 的短码、原网址，或已经存下的 `.html` 文件：

```sh
uv run scripts/archive/read.py 输出目录 旧稿=https://web.archive.org/web/20210111224414/https://github.com/ShirosakiMieru 新京报=M3Bd4
```

+   存成 `名字.html` 和 `名字.txt`，`--page` 的是 `标签-时间`，archive.today 的是 `at-名字`。PDF 存成 `.pdf`，要另外读。已有的跳过，可以原样重跑。
+   验证页、出错页、离线页和只有脚本的空壳会报错，留在 `名字.坏页.html`，不算读到。引的就是这种提示页时加 `--any`。提示「看一眼是不是验证页、登录页」的，自己打开确认。
+   archive.today 的旧快照连着读十几份到三十几份，多半会要人机验证。份数多时加 `--wait` 放在后台跑，它会等 Lia 点完再接着读，不用另写脚本。
+   查一个网址有哪些快照，也用 `read.py`，它会排队。写法照抄 `read.py` 开头「Internet Archive 的查询网址」那条，不要用 `curl`，多半会被限流。
+   退出码 1 是有没读到的。3 是 archive.today 要人机验证，请 Lia 点一次，同时加 `--wait` 在后台重跑。4 是 Internet Archive 一直限流，过一阵再重跑。

### X 链接的发布时间

公开的 X 帖子不用打开，`archive.py` 会自己取正文、图片、作者和日期。链接的编号里有发布时间，几家报道写的日期不一致时先算一下，不用联网：

```sh
python3 scripts/archive/tweet_time.py https://x.com/用户名/status/编号
```

+   它同时打印北京时间和 UTC。外媒常按当地日期写，差一天多半是时区不同。
+   转发有自己的编号，链接形如 `x.com/转发者/status/编号`。只有原帖链接时，算出来的是原帖时间，只能说明转发不早于它。
+   打开 `https://api.vxtwitter.com/转发者/status/编号`，有 `retweet` 一项就是转发，里面是原帖。

## 选择存档方式

以 Internet Archive 为主，Archive Today 只在 Internet Archive 存不了或存不全时使用。维基百科、维基文库和维基共享资源的页面通常不需要存档。

+   **`--fresh`**：不沿用旧快照，直接存新的，对 archive.today 也有效。这几种情况用：
    +   检测结果、网站首页这类会变的网页，要引用当天的样子。
    +   状态刚变的网页（仓库归档、网站停服）。
    +   文章后来更新过，要引用的正是更新的部分，而沿用的旧快照里没有那一段。
    +   网页只剩「条目不存在」「页面不存在」这类提示，要存这张提示页作证据。不加时按已经失效处理，只找以前的正文。

    Internet Archive 对不久前存过的网址可能仍给旧的，脚本会写明早了几分钟，这时要打开快照看有没有所引的内容。Zotero 里会另附一份新的本地副本，旧的保留。
+   **`--zotero-only`**：用于游戏发售日等只需核对出处的资料。脚本仍会下载原文和附件，保存本地快照并生成脚注，但跳过 Internet Archive 和 archive.today 的提交及旧快照查询，无需 Internet Archive 密钥。已有的存档链接仍会出现在脚注里。检查脚注时，注意区分报道发布日期和游戏发售日。
+   **`--skip-at`**：只跳过 archive.today。

```sh
uv run scripts/archive/archive.py 原网址 --page docs/game/Minecraft.md --zotero-only
```

几个来源一起存时，把 `--zotero-only` 写在批量命令最前面。来源属于别的页面时，在后面再写一个页面，它后面的就归那一页：

```sh
python3 scripts/archive/batch.py --zotero-only docs/software/React.md 结果文件夹 键=网址 键=网址 docs/software/Audacity.md 键=网址
```

老脚注只有 Archive Today 的，说明当时 Internet Archive 就用不了。补存时直接用 Archive Today，不再试 Internet Archive；Archive Today 也存不了就不做网络存档。

哪些网站存不了由脚本自己判断，见[网络存档的细节](LIA-ARCHIVE-DETAILS.md#网络存档的细节)。同一系列里只有一两个页面的条目（例如各批次的通报），要指定 [Zotero 文件夹](LIA-ARCHIVE-DETAILS.md#zotero-文件夹)。

## 参考了什么

存档时用 `--uses` 写明条目用了来源里的什么，几种用英文逗号隔开。脚本在 Zotero 条目上打「参考文字」「参考图片」等标签：

```sh
uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md --uses text,image
```

+   **`text` 文字**：存到正文就够，漏了图不用管。
+   **`image` 图片**：说法来自截图、照片，或者条目用了里面的图。脚本会逐张查正文里的图（最多 40 张），不只抽三张；用到的那张没存下来，就补发频道。
+   **`video` 视频、`audio` 声音**：确认文件本身存下来了，不能只有网页。
+   一个标签都没有的是没标过，不等于只参考文字。旧来源不批量补，改到那一页时再标。
+   改稿后多用了图片、视频，标签一起改。

存档以后再标或改标，用 `uses.py`，不重新存档。它换掉以前标的那几种，不再需要补图的会移出频道待发清单。不写后两项时列出这一页标了什么：

```sh
uv run scripts/archive/uses.py docs/路径/页面.md text,image 原网址
```

## 频道待发清单

两种网络存档都没存成，或者漏了图、而条目参考了图片或没有标过的来源，`archive.py` 会自动列入，由会话发到公开频道 [ggame Archive](https://t.me/ggame_archive)：

```sh
uv run scripts/archive/telegram.py --queue
uv run scripts/archive/telegram.py 原网址
uv run scripts/archive/telegram.py 原网址 --discard
```

+   提示里列出了 archive.today 的旧快照，或者没查到时，先看完再决定发不发，能用就不发。
+   清单里的直接发，不用先预览，也不用问 Lia。新来源存完就顺手发，不攒着。消息都是静音的，不会打扰订阅的人。缺作者、日期时用 `--author`、`--date` 补上。
+   发完会把消息网址写进 Zotero 和条目的脚注。中途断了就重跑同一条命令，不会重复发。
+   知乎和 NGA 的请求算在 Lia 的账号上，一次存一条，不要批量跑。

清单以外的要先预览，脚注也要手动写。这些和各网站能取到什么、大文件怎么发，见 [Telegram 转存](LIA-ARCHIVE-DETAILS.md#telegram-转存)。

## 备用资料

写稿时读到和审查有关、暂时不写进脚注的来源，顺手存进 `ggame_mac/备用/<页面路径>`，以后能搜到：

```sh
uv run scripts/archive/archive.py 原网址 --spare --page docs/game/Steam.md
```

+   **存**：讲到具体的审查事件、规定或当事人说法，而且有已有来源没有的事实。
+   **不存**：同一篇报道的转载、维基页面、搜索结果页、只是顺带提到审查的。脚本只按网址查重，转载要自己看内容。
+   不知道归哪一页的不写 `--page`，放进 `备用/未归类`。几个一起存时用 `batch.py`，写成 `'键=网址 --spare'`。
+   只存本地快照，不提交网络存档，不用先问 Lia。以后要引用时照常运行 `archive.py`，它会把条目移到页面文件夹，再补网络存档。
+   只管新读到的，以前批次快照里没引用的不用补存。

## 复制一条脚注

已经在 Zotero 里的条目，可以只生成脚注。加 `--zotero-only` 会省略缺少网络存档的提示：

```sh
uv run scripts/archive/footnote.py 条目KEY [--attach 附件条目KEY …] --page docs/路径/页面.md
```

也可以用 `ggame-footnote 条目KEY --copy --page docs/game/Minecraft.md` 对照指定页面生成。页面已有同网址脚注时会沿用原文，想从 Zotero 重新生成就省略 `--page`。

在 Zotero 里点：在个人文库右键点击有原网址的单条资料，选择「复制 ggame 脚注」。附件、多选和群组文库不启用这个菜单。
菜单只读取本机记录，保留已有的存档链接。粘贴到条目前核对脚注标签有没有重复。菜单的安装和更新见[本机设置](LIA-ARCHIVE-DETAILS.md#本机设置)。

自己误存的条目（抓成首页、错误页等）看过附件后直接移进回收站，不用问 Lia，再把正确的存进去。
