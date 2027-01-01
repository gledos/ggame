# 存档与 Zotero

维护者 Lia 在本机存档来源的办法，其他人不用照做。写条目的步骤见 [Lia 的工作流程](LIA-WORKFLOW.md)。

## 存档流程

每个来源默认都存进本地 Zotero，并做网络存档。`scripts/archive/archive.py` 依次做这些事：

1.  下载原网页，先查 Internet Archive 已有的快照，从最老的查起（最老三份，再加最新一份），正文对得上就直接沿用，不再存新的。比所引内容的日期早一天以上的不沿用，日期看 `--since`、`--date`，没有就看网页上写的。原网页已经没了、只有更早的快照时才用它，输出里写「需要人工看一下」。
2.  没有合用的旧快照，才用 Internet Archive 的 API 存新的。旧的、新的都要和原网页比较正文，确认不是验证页、登录页或空白页；拿不准时交给本机的 Qwen 服务判断；[eco](LIA-WORKFLOW.md#eco-开关) 关着时不问，输出里写「需要人工看一下」的，自己打开快照核对。
3.  两样都不行时，在虚拟屏幕里提交 archive.today（见下面的「虚拟屏幕」）。archive.today 已有旧快照时，和现在的正文对得上就沿用；对不上就存新的，并在提示里列出旧快照。原网页已经打不开时只找旧快照。
4.  在 Zotero 建文件夹和条目，加本地快照（网页或 PDF）和存档链接。
5.  两种网络存档都没存成，或者存下的漏了图时，列入 ggame Archive 频道的待发清单（见「Telegram 转存」）。标明没有参考图片的，漏图不列入（见「参考了什么」）。
6.  打印脚注。

检测结果、网站首页这类会变的网页，要引用当天的样子时加 `--fresh`，跳过旧快照直接存新的，对 archive.today 也有效。输出提示「旧快照和现在的网页对不上」时，看引用的是哪个时候的内容，引用旧内容就改用旧快照。网页只剩「条目不存在」「页面不存在」这类提示时，按已经失效处理，只找以前的正文；要存这张提示页作证据，也加 `--fresh`。提示「暂时取不到，没有核对正文」时，是 Internet Archive 正忙，脚注先用着，交稿前打开那份快照核对一次。文章后来更新过、要引用的正是更新的部分时，先看沿用的旧快照里有没有那一段，没有就加 `--fresh`。

**存档不要挡住写稿**：确定要用一个来源就把它放进后台存，接着读资料、写正文，不要停下来等，也不要用 `sleep` 轮询。几个来源一起存时用：

```sh
python3 scripts/archive/batch.py docs/路径/页面.md 结果文件夹 键=网址 '键=网址 --date 2026-12-27'
```

它同时处理三个来源，每完成一个就把脚注写进 `结果文件夹/键.log`，已经有脚注的跳过，可以放心重跑。写稿时先用「键」占位，存完再换成脚注。只有一个来源停在人机验证时，其它不用浏览器窗口的照常完成。

Lia 说存档延后时，写稿先用 `--zotero-only`，把要补的记进 `待存档.md`，以后在有这些页面的工作树里一起补：

```sh
python3 scripts/archive/batch.py --list 待存档.md
```

清单一页一节，标题写「板块／页面」，一条一行，写成 `+   [^标签] 原网址 — 为什么要存`。没有标签的写「相关链接」，容易消失的标「优先」，要存当天样子的在行末加 `` `--fresh` ``。先加 `--dry-run` 看读得对不对。它先存优先的，存好后把存档链接补进页面里原来的脚注，别的字不动。只补这次真正存下的，没存成就不补。同一页有两条脚注用同一个网址、日期不同时，只补日期最新的那条，旧版那条要手工挑快照。最后列出没补上的，逐条处理。可以重跑，已经存好的跳过。

联网优先直连，连不上才走代理，`archive.py` 会自动换。「直连」是不用会话里的代理变量（7901 是付费节点），由 Clash 按域名分流：国内直连，国外走 TAGSS，现在选的是迷雾通。新脚本开头调用 `machine_lock.drop_proxies()`，不写死端口；手动用 `curl`、`uv` 等下载大文件时，前面加 `env -u HTTPS_PROXY -u HTTP_PROXY`。访问 Internet Archive 自动排队（`scripts/archive/ia_queue.py`）：本机所有会话合起来最多两路，查旧快照每 3 秒一次，提交新快照每 20 秒一个、同时最多存两个；收到 429 就一起停，1 分钟起，一小时内再收到就加长到 5 分钟、30 分钟、1 小时，到时自动接着做，不用重跑。提交被拒时只有提交会停这么久，读旧快照停 1 分钟。停着的时候不要换代理、换标识或另写脚本去抓，否则会被封一小时以上。自己写的脚本要访问时，用 `download.fetch()`，它会排队。

几个会话可以同时运行 `archive.py`。浏览器窗口和 Zotero 都只有一份，archive.today 最多同时开三个标签页，脚本用 `scripts/archive/machine_lock.py` 自动排队。agent-browser 里始终在同一个专用标签页（`ggame-archive-tab`）里跳转，不会盖掉别的标签页，但新开、关闭、切换标签页会把窗口抢到前台。archive.today 的快照会核对原网址，对不上时不采用，并以错误退出；存成验证页、出错页的也不采用，正文差得多时会提醒。在脚本以外手动操作 `ggame-archive` 窗口时也要排队，把要执行的命令写进一个脚本再运行：

```sh
python3 scripts/archive/machine_lock.py browser -- 命令 参数…
```

不要绕过它直接对 `ggame-archive` 运行 `agent-browser`，列标签页也不行。代理变量或启动参数和窗口启动时不同，agent-browser 就会重启浏览器，关掉已经打开的网页。上面的命令会去掉代理变量，自己也不要另加 `--headed`、`--profile`、`--proxy`。

发布日期只在网页或网址里找得到依据时才采用，否则留空并提醒，需要时用 `--date` 指定。

自动识别的作者、网站、日期会列在输出里，不对时加 `--author`、`--site`、`--date`、`--title` 重跑；已经建立的条目和链接不会重复建立。

能用正式版 Chrome 就用 Chrome：脚本开无窗口的临时会话，需要登录时只读取那个网站的 Cookie，用完就关。Lia 的账号登录在 Chrome 里（知乎、NGA 等），不用再到别处登录。日志说「系统不让读取 Chrome 的文件」时，是 macOS 没有允许：要由 Lia 在「系统设置 → 隐私与安全性 → 完全磁盘访问权限」里打开 Claude Code（2026-12-29 开过，更新后可能要重开）。重试、复制文件都没有用，也不要另找办法去读，在那之前先找不用登录的来源。NGA 的账号登录在 `bbs.nga.cn`，别的 NGA 域名都换成它。

**V2EX 不用登录**：网页拦截脚本，`archive.py` 自动改用公开接口取主楼和全部回复，拼成单页文件存进 Zotero。两种网络存档都存不了它。

**小红书不用 Lia 的账号**：它把第三方脚本当成违规，警告过账号。不读取、不复制它的 Cookie，也不在 `ggame-archive` 窗口里登录后用脚本打开。不登录看不到的就跳过。

Chrome 不合适时才用 agent-browser 的 `ggame-archive` 会话：要用 Zotero Connector 或 SingleFile 扩展，以及无窗口的 Chrome 打不开网页、要 Lia 当面通过验证时。`ggame-archive` 会话启动时加载 `~/.agent-browser/extensions/` 里的 Zotero Connector 和 SingleFile。要登录才能看、或拦截脚本的网页，`archive.py` 先用无窗口的 Chrome 打开（先不带账号，被拦才带上那个网站的登录）；还读不到正文（例如 Cloudflare 验证页）就跳过原文，照样找旧快照。确实需要时先问 Lia，加 `--window` 才在这个窗口里打开，停在人机验证时发通知等人完成，再用 SingleFile 存成单个 HTML 文件，附进 Zotero 条目。

**不能打断 Lia 用电脑。** 后台任务不控制 Mac 上的浏览器窗口：窗口跳到最前面一次，输入法里没上屏的字就没了。

**虚拟屏幕**：archive.today 不认无窗口的浏览器，所以在 OrbStack 里开一个普通的有窗口 Chromium，Mac 上看不到它的窗口。不作任何伪装，里面没有账号。第一次用，或改过 `scripts/archive/box/` 之后，运行 `python3 scripts/archive/box.py build`（约 1.2 GB，下载前先问 Lia）。平时由 `archive.py` 自动启动，没人用满 10 分钟自己关掉。

archive.today 要人机验证时，脚本不写脚注，以退出码 3 结束，批量存档时其它来源照常存完。这时会话做两件事：在对话里请 Lia 用平时的浏览器打开 <http://127.0.0.1:6080/vnc_lite.html> 点一次验证；同时把原来的命令加 `--wait` 放进后台重跑（`batch.py` 写在最前面）。虚拟屏幕里停着验证页时，它安静地等，最多 12 小时，Lia 一通过就自动接着存；没有停着的就直接开始，因为要不要验证，提交具体网址时才知道。`batch.py` 中途又遇到验证会接着等，只重跑停下的，最多等五次。验证记录会留着，但多久过期由 archive.today 决定。停下时已经存好的 Internet Archive 快照会记下来，一天内重跑接着用，不再多存一份。留给 Lia 点的标签页，通过后由下一个用完虚拟屏幕的脚本关掉，不用手动清理。

Internet Archive 同一网址一天只能存 5 次。存满后脚本改用今天最近的一份，照常核对正文。

Internet Archive 对假装浏览器的程序一律回 503，下载它的快照要如实写程序标识，`archive.py` 已经这样做。手写脚本时不要用浏览器的 User-Agent。

人工操作专用窗口前告诉 Lia，先排队，不另开、关闭或切换标签页。
遇到人机验证时，确认验证页停在专用标签页再通知 Lia，保留页面给她操作。先处理其它工作，稍后重试原先的读取或存档任务。
不要因一次验证失败而跳过后续所有来源。重试仍失败的在批次记录注明，不把验证页当作快照。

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
+   退出码 1 是有没读到的。3 是 archive.today 要人机验证，请 Lia 点一次后原样重跑。4 是 Internet Archive 一直限流，过一阵再重跑，不要换代理或另写脚本去抓。

## 要登录才能看的内容

锁推等只有 Lia 的账号看得到的，请 Lia 在平时的 Chrome 里打开那一页，再运行：

```sh
uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md --open-tab
```

脚本读已经打开的标签页，存成单个 HTML 文件附进 Zotero，不提交网络存档，也不列入频道。它不刷新、不滚动、不切换标签页，只存得到已经显示出来的部分。Chrome 要开着「檢視 → 開發人員 → 允許 Apple 事件的 JavaScript」。账号随时可能消失，看到就先存。小红书不能这样读。

公开的 X 帖子不用打开，`archive.py` 会自己取正文、图片、作者和日期。

X 链接的编号里有发布时间，几家报道写的日期不一致时先算一下，不用联网：

```sh
python3 scripts/archive/tweet_time.py https://x.com/用户名/status/编号
```

+   它同时打印北京时间和 UTC。外媒常按当地日期写，差一天多半是时区不同。
+   转发有自己的编号，链接形如 `x.com/转发者/status/编号`。只有原帖链接时，算出来的是原帖时间，只能说明转发不早于它。
+   打开 `https://api.vxtwitter.com/转发者/status/编号`，有 `retweet` 一项就是转发，里面是原帖。

### 哔哩哔哩视频的字幕

想知道视频里说了什么，先取字幕，不用下载视频。B 站登录后才给字幕，要读 Chrome 的登录，所以在**终端面板**里运行（Claude 桌面应用的 `run_in_terminal`，和 `tab_group.py` 一样），Bash 会被 macOS 拦住：

```sh
uv run scripts/archive/subtitle.py 输出目录 名字=视频网址
```

字幕多半是自动生成的，会听错人名和术语，只当线索，引用前对照原视频。画面上的字不在字幕里，要看画面就用 `yt-dlp` 下载，前面加 `env -u HTTPS_PROXY -u HTTP_PROXY`，走代理会被 B 站拦下。

## 选择存档方式

游戏发售日等只需核对出处的资料，可以加 `--zotero-only`。脚本仍会下载原文和附件，保存本地快照并生成脚注。它会跳过 Internet Archive 和 archive.today 的提交及旧快照查询，无需 Internet Archive 密钥。已有的存档链接仍会出现在脚注里。日后用 `footnote.py` 重新生成时也可加 `--zotero-only`，省略缺少网络存档的提示。检查脚注时，注意区分报道发布日期和游戏发售日。

```sh
uv run scripts/archive/archive.py 原网址 --page docs/game/Minecraft.md --zotero-only
```

几个来源一起存时，把 `--zotero-only` 写在批量命令最前面。来源属于别的页面时，在后面再写一个页面，它后面的就归那一页：

```sh
python3 scripts/archive/batch.py --zotero-only docs/software/React.md 结果文件夹 键=网址 键=网址 docs/software/Audacity.md 键=网址
```

`--skip-at` 只跳过 archive.today。

`--fresh` 不沿用旧快照，用于状态刚变的网页（仓库归档、网站停服）。Internet Archive 对不久前存过的网址可能仍给旧的，脚本会写明早了几分钟，这时要打开快照看有没有所引的内容。Zotero 里会另附一份新的本地副本，旧的保留。

Internet Archive 存一次会对同一网址抓好几份，报出来的那份可能是滚动时加载的片段，或换了语言的界面。对不上时，脚本会改看同一次存档里最早的一份。

输出里有「没有存成：」时，来源还缺网络存档、本地正文，或者快照不是新的，脚注先不要用。`batch.py` 也会显示这一行，原样重跑会再存一次。条目页面还没建好也可以先存。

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

## 网络存档

+   以 Internet Archive 为主；Archive Today 只在 Internet Archive 存不了或存不全时使用。
+   老脚注只有 Archive Today 的，说明当时 Internet Archive 就用不了。补存时直接用 Archive Today，不再试 Internet Archive；Archive Today 也存不了就不做网络存档。
+   两种都存不了的网站，只存 Zotero，并记入 [`scripts/archive/archive_unavailable.yml`](../scripts/archive/archive_unavailable.yml)，
    以后不再尝试。只有一种存不了时，也记下来，注明是哪一种（例如 YouTube 只用 Internet Archive，视频文件由它在后台慢慢存）。
+   清单中的「否」只表示现在存不了、不提交新的。以前存的可能有正文，也可能是空壳，要看具体网页，所以 Internet Archive 的旧快照每次都会找，核对过才用。archive.today 的旧快照用 `archive.today/timemap/网址` 查，不开浏览器也不用验证；标「否」时只在提示里列出来，要打开看过再用。有旧快照或者没查到时，先看完再决定发不发 Telegram 频道，能用就不发。
+   清单按域名匹配，子域名也算；只有一部分存不了时可以写到路径，例如 `example.com/search`。几条都符合时用写得最细的一条，与先后无关。
+   存不了的网站由脚本自己发现，不用等人登记。每次新存的结果都记在 `~/.local/share/ggame-archive/site-results.jsonl`，几个会话共用。同一网站连着两个不同网址存坏（以前存成过的要三个），就不再往那一边提交：Internet Archive 只找旧快照，archive.today 跳过。存好一次就重新计算，30 天后也会再试，加 `--fresh` 可以强制提交。原网站拒绝 archive.today 时，从进度页的状态码看出来，一分半钟后放弃并记下，不等到超时。断网、超时、对方太忙和原网页已经不在的不算。
+   archive.today 有旧快照、又和现在的网页对得上，就直接用。要提交新的时，脚本才看这个网站近期能不能存：本地 7 天内有记录就用，没有才打开一次 `archive.today/域名`，只看标题，结果记在 `~/.local/share/ggame-archive/at-surveys.jsonl`。近 90 天都正常就存一次；有一部分是验证页（例如微信）就最多存 2–4 次；至少 4 份、九成以上是验证页就不提交，只找旧快照。
+   archive.today 有时不收新的：通过人机验证后只显示「Loading」，什么也没存（2026-12-29）。脚本等半分钟就放弃，所有会话先停 1 小时不提交，只找旧快照；到时还不行就停 4 小时、24 小时，存成一次重新算。这期间不用请 Lia 点验证。
+   同一网址短时间内重存，archive.today 只会给回刚才那份，所以存成验证页时加一个无关参数（`_r=2`）再存。都没存成就沿用没被拦的旧快照，并提醒打开看。
+   archive.today 的旧快照从最新的看起，最多看三份，跳过验证页和没有正文的空壳。一天内刚存过、又没被拦的，不重复提交。刚存的显示「Not Found (yet?)」时，脚本会在两分钟内重开几次；还没有就在提示里留下地址，过一会儿再打开看。
+   文字存全了，图也可能漏（知乎的 archive.today 快照很常见，Internet Archive 也有）。脚本会查 archive.today 的快照里有没有只剩占位符的大图，对 Internet Archive 抽查三张正文图。漏了图的存档照用，同时列入频道待发，脚注里两个链接并列。抽查不保证找全，引用的内容要靠图说明时，自己打开看一眼。
+   `uv run scripts/archive/sites.py` 列出已经停手的网站。加 `--write` 把坏满三个网址的写进清单，一批存完后运行一次，和条目一起提交。清单里写明能存的网站不会被自动推翻。
+   输出每行开头是已用的秒数，觉得慢时看停在哪一步。
+   排查旧快照时发现整个网站存不了，直接登记，不用另列清单给 Lia。
+   酷安动态的网页版只写着用 App 扫码，`archive.py` 会自动换成 Coolapk1s 的网址再存，脚注也链接那里。
+   清单中的「略」表示主动跳过该服务。SteamGridDB 的标志来源只保存到 Zotero，无需网络存档。维基百科、维基文库和维基共享资源的页面通常也不需要存档。

## Telegram 转存

小红书、微博、知乎、X 等网站，Internet Archive 和 Archive Today 常常存不到正文。`telegram.py` 取正文、图片和视频，发到公开频道 [ggame Archive](https://t.me/ggame_archive)，打印消息网址。频道由 Lia 维护，内容是自己转存的，只作补充，仍要存 Zotero，能做网络存档的也照做。

```sh
uv run scripts/archive/telegram.py 原网址 --dry-run
uv run scripts/archive/telegram.py 原网址
```

+   先用 `--dry-run` 核对标题、作者、日期和字数，缺的用 `--author`、`--date` 补上。发出去就是公开的。
+   同一网址只发一次，记录在 `~/.local/share/ggame-archive/telegram.json`。
+   一条通常半分钟内做完，图片、视频多的，或者前面有人在发时更久。不要加 `timeout`，条数多就放到后台运行。中途断了重跑同一条命令，发完了的只补脚注，不会再发。发到一半断的会停下来，按提示到频道看过，再用 `--sent` 或 `--force`。
+   发完正文先写脚注，再回复一条原链接，留下 Telegram 自己抓取的预览。暂时没有预览时先留着，过 3 分钟、半小时、一天各重抓一次，一直没有才删掉。重抓都在后台做，等一小时内的，其余的下次运行时接着做，也可以运行 `telegram.py --retry-previews`。
+   预览是登录页、出错页的网站，以后不再发链接。只是没有预览的，从没成功过、又连着三条都等不到，才不再发。要再试加 `--preview`。
+   小红书只认带 `xsec_token` 的链接，登录也打不开普通链接。只有普通链接时，请 Lia 从 App 或网页上复制完整链接。
+   知乎和 NGA 用本机 Chrome 的登录状态，钥匙串会询问。请求算在 Lia 的账号上，一次存一条，不要批量跑。
+   上传走迷雾通（本机 9909 端口），不走 7901 的付费节点。文件超过 10 MB 而迷雾通没开时，脚本会停下。
+   单个文件最大 50 MB。`.secrets/telegram.env` 里有 `API_ID`、`API_HASH` 时，大文件改用另一种接口发（`big_file.py`），最大 2000 MB，回复在正文后面。节点好的时候几十 MB 不到一分钟，差的时候要一个多小时，所以放到后台运行；不占频道的队，换节点、断线会接着传。再大的不上传，消息里会注明。
+   大文件没发成，或者以前因为太大没发的，用 `telegram.py 原网址 --big-files` 补发。
+   标题、作者、正文里的 `@abc` 由脚本链接到原网站的主页，不然 Telegram 会链接到同名的别人。不知道主页网址的，或者名字后面是省略号、可能被截断过的，改用等宽字体。邮箱和网址里的 `@` 不动。手动发消息时也要这样写。

**待发清单**：两种网络存档都没存成，或者漏了图、而条目参考了图片或没有标过的来源，`archive.py` 会自动列入，放在 `~/.local/share/ggame-archive/channel/`。加了 `--skip-at`、还没试过 archive.today 的不列，后来存成的自动移走。

```sh
uv run scripts/archive/telegram.py --queue
uv run scripts/archive/telegram.py 原网址
uv run scripts/archive/telegram.py 原网址 --discard
```

+   下表的网站照常发正文和图片，其它网站发单页 HTML 文件或 PDF。
+   单页文件先用没登录的会话存，存不成就用登录后打开的那份。露出账号名没关系，不用检查。
+   清单里的直接发，不用先预览，也不用问 Lia。新来源存完就顺手发，不攒着。消息都是静音的，不会打扰订阅的人。缺作者、日期时用 `--author`、`--date` 补上。
+   发完会把消息网址写进 Zotero 和条目的脚注。中途断了就重跑同一条命令，不会重复发。

脚注仍链接原网址，在参照日期后写「[Telegram 转存](消息网址)」，和其它存档链接并列。因为漏图列入的，会接在已有的存档链接后面。待发清单以外的，要手动写。

各网站的情况（2026-12-28 用站内的链接试过）：

| 网站 | 结果 |
| ---- | ---- |
| 微博、X、小红书、知乎、NGA、酷安、Facebook 帖子、哔哩哔哩动态和专栏、贴吧 | 能取到正文、作者和日期。NGA 和贴吧只取主楼，NGA 链接有 `pid` 时取那一层 |
| 哔哩哔哩视频、豆瓣小组、今日头条、微信公众号、YouTube、Instagram、Bangumi 小组 | 能取到正文，作者和日期要手动补 |
| 小黑盒 | 要人机验证，脚本不处理 |
| Threads | 站内仅有的一条已经失效，没有试出结果 |

酷安用 Coolapk1s，Facebook 用 facebed，X 用 FxTwitter，哔哩哔哩专栏的链接预览用 vxbilibili，都是别人维护的服务，停用时要另找。

## 增加或修改网站规则

怎么整理网址、怎么认标题和日期、怎么取正文、`@用户名` 链接到哪里，都写在 [`scripts/archive/site_rules/`](../scripts/archive/site_rules/__init__.py)，一个网站一个文件，`archive.py` 和 `telegram.py` 共用。加网站的步骤写在 `__init__.py` 开头。不要在别的脚本里按域名另写判断。
改了 `scripts/archive/` 或 `scripts/eco.py`，提交前在本机运行 `tests/run.sh archive`，没通过就不提交。GitHub 不会自动跑这组测试。
能不能网络存档写在 `archive_unavailable.yml`，链接旁的图标写在 `scripts/link_icons.py`。

## Zotero 文件夹

本地 Zotero 的 `ggame_mac` 文件夹对应 `docs/`，子文件夹与页面路径一致，脚本会自动建立：

| 页面                                              | Zotero 文件夹                          |
| ------------------------------------------------- | -------------------------------------- |
| `docs/game/Steam.md`                              | `ggame_mac/game/Steam`                 |
| `docs/game/index.md`                              | `ggame_mac/game/index`                 |
| `docs/punish/涉诈情况突出APP通报/2026年第四批.md` | `ggame_mac/punish/涉诈情况突出APP通报` |

普通条目各建一个文件夹；板块的 `index.md` 也建文件夹；同一系列里只有一两个页面的条目（例如各批次的通报），
来源放在系列文件夹里，用 `--zotero-folder punish/涉诈情况突出APP通报` 指定。

每个来源一个 Zotero 条目：字段有标题、作者、日期、网站名或出版者、原网址、访问日期；
附件是本地快照和存档链接（标题为 `Internet Archive`、`Archive Today`、`Archive Today（短链）`）。
网页的附件（例如通报附带的 PDF）单独建条目，放在同一文件夹。推文、动态等没有标题的内容，条目类型用「论坛帖子」，
脚注会用「」。

自己误存的条目（抓成首页、错误页等）看过附件后直接移进回收站，不用问 Lia，再把正确的存进去。

已经在 Zotero 里的条目，可以只生成脚注：

```sh
uv run scripts/archive/footnote.py 条目KEY [--attach 附件条目KEY …] --page docs/路径/页面.md
```

### 备用资料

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

在 macOS 运行一次 `python3 scripts/archive/install_footnote.py`，将打印出的本机 XPI 文件拖进 Zotero 10 插件管理器。
在个人文库右键点击有原网址的单条资料，选择「复制 ggame 脚注」。附件、多选和群组文库不启用这个菜单。
菜单只读取本机记录，保留已有的存档链接。粘贴到条目前核对脚注标签有没有重复。
更新脚注脚本后再运行安装命令刷新本机副本。

也可以用 `ggame-footnote 条目KEY --copy --page docs/game/Minecraft.md` 对照指定页面生成。页面已有同网址脚注时会沿用原文，想从 Zotero 重新生成就省略 `--page`。

## 补充旧记录

`archive.py` 遇到同一文件夹的相同网址时，仅补网页或文档的空标题、作者、日期和网站名或出版者。
已有内容请在 Zotero 中核实后手动修改。更新前会检查条目版本，避免覆盖同时进行的编辑。

## 本机设置

+   `.secrets/`（不进 git）：`ia-s3.env` 放 Internet Archive 的 S3 密钥；`archive.env` 放本机常驻 Qwen 服务的地址、模型名和密钥文件路径（可选；脚本只调用已在运行的服务，不自己加载模型）。
+   Zotero 没开时脚本会在后台打开，等它就绪再开始存档，不用先手动打开。
+   Zotero 需开启「允许此计算机上的其他应用程序与 Zotero 通信」，并用 `zotero-mcp authorize-local` 授权本地写入。
+   浏览器用 [agent-browser](https://github.com/vercel-labs/agent-browser)（`brew install agent-browser && agent-browser install`），资料目录在 `~/.agent-browser/profiles/ggame-archive`。
