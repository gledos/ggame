# 存档细节和故障处理

维护者 Lia 在本机存档的细节，其他人不用照做。日常用法见[存档与 Zotero](LIA-ARCHIVE.md)，这一份用到哪一节读哪一节。

| 遇到什么 | 读哪一节 |
| --- | --- |
| 下载慢、被限流，自己写脚本访问网站 | [联网和排队](#联网和排队) |
| 读不到登录后的内容，要用浏览器窗口 | [登录](#登录)、[浏览器窗口](#浏览器窗口) |
| archive.today 要验证，虚拟屏幕没反应 | [虚拟屏幕和人机验证](#虚拟屏幕和人机验证) |
| 锁推、哔哩哔哩字幕 | [要登录才能看的内容](#要登录才能看的内容) |
| 补存 `待存档.md` | [延后的存档](#延后的存档) |
| 网站存不了，快照对不上 | [网络存档的细节](#网络存档的细节) |
| 发频道 | [Telegram 转存](#telegram-转存) |
| 改脚本、加网站 | [增加或修改网站规则](#增加或修改网站规则) |
| Zotero 里放在哪、改旧记录 | [Zotero 文件夹](#zotero-文件夹)、[补充旧记录](#补充旧记录) |
| 换电脑、装菜单 | [本机设置](#本机设置) |

## 联网和排队

联网优先直连，连不上才走代理，`archive.py` 会自动换。「直连」是不用会话里的代理变量（7901 是付费节点），由 Clash 按域名分流：国内直连，国外走 TAGSS，现在选的是迷雾通。新脚本开头调用 `machine_lock.drop_proxies()`，不写死端口；手动用 `curl`、`uv` 等下载大文件时，前面加 `env -u HTTPS_PROXY -u HTTP_PROXY`。

访问 Internet Archive 自动排队（`scripts/archive/ia_queue.py`）：

+   本机所有会话合起来最多两路，查旧快照每 3 秒一次，提交新快照每 20 秒一个、同时最多存两个。
+   收到 429 就一起停，1 分钟起，一小时内再收到就加长到 5 分钟、30 分钟、1 小时，到时自动接着做。提交被拒时只有提交会停这么久，读旧快照停 1 分钟。停着的时候不能做什么，见[看输出](LIA-ARCHIVE.md#看输出)。
+   自己写的脚本要访问时，用 `download.fetch()`，它会排队。
+   它对假装浏览器的程序一律回 503，下载它的快照要如实写程序标识，`archive.py` 已经这样做。手写脚本时不要用浏览器的 User-Agent。

几个会话可以同时运行 `archive.py`。浏览器窗口和 Zotero 都只有一份，archive.today 最多同时开三个标签页，脚本用 `scripts/archive/machine_lock.py` 自动排队。

输出每行开头是已用的秒数，觉得慢时看停在哪一步。

## 登录

能用正式版 Chrome 就用 Chrome：脚本开无窗口的临时会话，需要登录时只读取那个网站的 Cookie，用完就关。Lia 的账号登录在 Chrome 里。NGA 的账号登录在 `bbs.nga.cn`，别的 NGA 域名都换成它。

**要读 Chrome 登录的命令，都在终端面板里运行**（Claude 桌面应用的 `run_in_terminal`），`read.py`、`archive.py`、`batch.py`、`subtitle.py`、`tab_group.py` 都一样。普通的 Bash 命令会被 macOS 拦住，日志说「系统不让读取 Chrome 的文件」，这时换到终端面板运行同一条命令，不用请 Lia 改系统设置。

终端面板不收中文。命令里有中文路径或群组名时，先写进草稿目录里的脚本文件，第一行 `cd` 到工作树，再运行 `sh 脚本文件`。

**V2EX 不用登录**：网页拦截脚本，`archive.py` 自动改用公开接口取主楼和全部回复，拼成单页文件存进 Zotero。两种网络存档都存不了它。

小红书的限制见[登录和浏览器](LIA-ARCHIVE.md#登录和浏览器)。

## 浏览器窗口

Chrome 不合适时才用 agent-browser 的 `ggame-archive` 会话：要用 Zotero Connector 或 SingleFile 扩展，以及无窗口的 Chrome 打不开网页、要 Lia 当面通过验证时。会话启动时加载 `~/.agent-browser/extensions/` 里的这两个扩展。

要登录才能看、或拦截脚本的网页，`archive.py` 先用无窗口的 Chrome 打开（先不带账号，被拦才带上那个网站的登录）；还读不到正文（例如 Cloudflare 验证页）就跳过原文，照样找旧快照。确实需要时先问 Lia，加 `--window` 才在这个窗口里打开，停在人机验证时发通知等人完成，再用 SingleFile 存成单个 HTML 文件，附进 Zotero 条目。只有一个来源停在人机验证时，其它不用浏览器窗口的照常完成。

agent-browser 里始终在同一个专用标签页（`ggame-archive-tab`）里跳转，不会盖掉别的标签页，但新开、关闭、切换标签页会把窗口抢到前台。在脚本以外手动操作这个窗口时：

+   人工操作前告诉 Lia，先排队，不另开、关闭或切换标签页。
+   把要执行的命令写进一个脚本，用下面的命令排队运行，不要绕过它：

    ```sh
    python3 scripts/archive/machine_lock.py browser -- 命令 参数…
    ```

+   代理变量或启动参数和窗口启动时不同，agent-browser 就会重启浏览器，关掉已经打开的网页。上面的命令会去掉代理变量，自己也不要另加 `--headed`、`--profile`、`--proxy`。
+   遇到人机验证时，确认验证页停在专用标签页再通知 Lia，保留页面给她操作，稍后重试原先的读取或存档任务。

## 虚拟屏幕和人机验证

archive.today 不认无窗口的浏览器，所以在 OrbStack 里开一个普通的有窗口 Chromium，Mac 上看不到它的窗口。不作任何伪装，里面没有账号。第一次用，或改过 `scripts/archive/box/` 之后，运行 `python3 scripts/archive/box.py build`（约 1.2 GB，下载前先问 Lia）。平时由 `archive.py` 自动启动，没人用满 10 分钟自己关掉。

要人机验证时会话做什么，见[看输出](LIA-ARCHIVE.md#看输出)的「退出码 3」。加了 `--wait` 以后：

+   虚拟屏幕里停着验证页时，它安静地等，最多 12 小时。没有停着的就直接开始，因为要不要验证，提交具体网址时才知道。
+   `batch.py` 中途又遇到验证会接着等，只重跑停下的，最多等五次。
+   验证记录会留着，但多久过期由 archive.today 决定。
+   停下时已经存好的 Internet Archive 快照会记下来，一天内重跑接着用，不再多存一份。
+   留给 Lia 点的标签页，通过后由下一个用完虚拟屏幕的脚本关掉，不用手动清理。

## 要登录才能看的内容

锁推等只有 Lia 的账号看得到的，请 Lia 在平时的 Chrome 里打开那一页，再运行：

```sh
uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md --open-tab
```

脚本读已经打开的标签页，存成单个 HTML 文件附进 Zotero，不提交网络存档，也不列入频道。它不刷新、不滚动、不切换标签页，只存得到已经显示出来的部分。Chrome 要开着「檢視 → 開發人員 → 允許 Apple 事件的 JavaScript」。小红书不能这样读。

### 哔哩哔哩视频的字幕

想知道视频里说了什么，先取字幕，不用下载视频。B 站登录后才给字幕，要读 Chrome 的登录，所以在[终端面板](#登录)里运行：

```sh
uv run scripts/archive/subtitle.py 输出目录 名字=视频网址
```

字幕多半是自动生成的，会听错人名和术语，只当线索，引用前对照原视频。画面上的字不在字幕里，要看画面就用 `yt-dlp` 下载，前面加 `env -u HTTPS_PROXY -u HTTP_PROXY`，走代理会被 B 站拦下。

## 延后的存档

写稿时用 `--zotero-only` 存、把要补的记进 `待存档.md` 的，以后在有这些页面的工作树里一起补：

```sh
python3 scripts/archive/batch.py --list 待存档.md
```

+   清单一页一节，标题写「板块／页面」，一条一行，写成 `+   [^标签] 原网址 — 为什么要存`。没有标签的写「相关链接」，容易消失的标「优先」，要存当天样子的在行末加 `` `--fresh` ``。
+   先加 `--dry-run` 看读得对不对。它先存优先的，存好后把存档链接补进页面里原来的脚注，别的字不动。只补这次真正存下的，没存成就不补。
+   同一页有两条脚注用同一个网址、日期不同时，只补日期最新的那条，旧版那条要手工挑快照。
+   最后列出没补上的，逐条处理。可以重跑，已经存好的跳过。

## 网络存档的细节

### 存不了的网站

+   两种都存不了的网站，只存 Zotero，并记入 [`scripts/archive/archive_unavailable.yml`](../scripts/archive/archive_unavailable.yml)，
    以后不再提交，加 `--fresh` 也不提交，要再试就改清单。只有一种存不了时，也记下来，注明是哪一种（例如 YouTube 只用 Internet Archive，视频文件由它在后台慢慢存）。
+   清单中的「否」只表示现在存不了、不提交新的。以前存的可能有正文，也可能是空壳，要看具体网页，所以 Internet Archive 的旧快照每次都会找，核对过才用。archive.today 的旧快照用 `archive.today/timemap/网址` 查，不开浏览器也不用验证；标「否」时只在提示里列出来，要打开看过再用。
+   清单中的「略」表示主动跳过该服务。SteamGridDB 的标志来源只保存到 Zotero，无需网络存档。
+   清单按域名匹配，子域名也算；只有一部分存不了时可以写到路径，例如 `example.com/search`。几条都符合时用写得最细的一条，与先后无关。
+   存不了的网站由脚本自己发现，不用等人登记。每次新存的结果都记在 `~/.local/share/ggame-archive/site-results.jsonl`，几个会话共用。同一网站连着两个不同网址存坏（以前存成过的要三个），就不再往那一边提交：Internet Archive 只找旧快照，archive.today 跳过。存好一次就重新计算。存坏的记录满 30 天不再计数，以后存这个网站的新来源时才会再试，不会自动补存旧网址。这样停手的，加 `--fresh` 可以强制提交。原网站拒绝 archive.today 时，从进度页的状态码看出来，一分半钟后放弃并记下，不等到超时。断网、超时、对方太忙和原网页已经不在的不算。
+   `uv run scripts/archive/sites.py` 列出已经停手的网站。加 `--write` 把坏满三个网址的写进清单，一批存完后运行一次，和条目一起提交。清单里写明能存的网站不会被自动推翻。
+   排查旧快照时发现整个网站存不了，直接登记，不用另列清单给 Lia。
+   酷安动态的网页版只写着用 App 扫码，`archive.py` 会自动换成 Coolapk1s 的网址再存，脚注也链接那里。

### Internet Archive

+   同一网址一天只能存 5 次。存满后脚本改用今天最近的一份，照常核对正文。
+   存一次会对同一网址抓好几份，报出来的那份可能是滚动时加载的片段，或换了语言的界面。对不上时，脚本会改看同一次存档里最早的一份。

### archive.today

+   有旧快照、又和现在的网页对得上，就直接用。要提交新的时，脚本才看这个网站近期能不能存：本地 7 天内有记录就用，没有才打开一次 `archive.today/域名`，只看标题，结果记在 `~/.local/share/ggame-archive/at-surveys.jsonl`。近 90 天都正常就存一次；有一部分是验证页（例如微信）就最多存 2–4 次；至少 4 份、九成以上是验证页就不提交，只找旧快照。
+   有时不收新的：通过人机验证后只显示「Loading」，什么也没存（2026-12-29）。脚本等半分钟就放弃，所有会话先停 1 小时不提交，只找旧快照；到时还不行就停 4 小时、24 小时，存成一次重新算。这期间不用请 Lia 点验证。
+   同一网址短时间内重存，只会给回刚才那份，所以存成验证页时加一个无关参数（`_r=2`）再存。都没存成就沿用没被拦的旧快照，并提醒打开看。
+   旧快照从最新的看起，最多看三份，跳过验证页和没有正文的空壳。一天内刚存过、又没被拦的，不重复提交。刚存的显示「Not Found (yet?)」时，脚本会在两分钟内重开几次；还没有就在提示里留下地址，过一会儿再打开看。
+   快照会核对原网址，对不上时不采用，并以错误退出；存成验证页、出错页的也不采用，正文差得多时会提醒。

### 漏图

脚本会查 archive.today 的快照里有没有只剩占位符的大图，对 Internet Archive 抽查三张正文图。漏了图的存档照用，同时列入频道待发，脚注里两个链接并列。

## Telegram 转存

小红书、微博、知乎、X 等网站，Internet Archive 和 Archive Today 常常存不到正文。`telegram.py` 取正文、图片和视频，发到公开频道 [ggame Archive](https://t.me/ggame_archive)，打印消息网址。频道由 Lia 维护，内容是自己转存的，只作补充，仍要存 Zotero，能做网络存档的也照做。

待发清单里的照[频道待发清单](LIA-ARCHIVE.md#频道待发清单)直接发。清单放在 `~/.local/share/ggame-archive/channel/`，加了 `--skip-at`、还没试过 archive.today 的不列，后来存成的自动移走。下表的网站照常发正文和图片，其它网站发单页 HTML 文件或 PDF。单页文件先用没登录的会话存，存不成就用登录后打开的那份。露出账号名没关系，不用检查。

清单以外的：

```sh
uv run scripts/archive/telegram.py 原网址 --dry-run
uv run scripts/archive/telegram.py 原网址
```

+   先用 `--dry-run` 核对标题、作者、日期和字数，缺的用 `--author`、`--date` 补上。发出去就是公开的。
+   脚注仍链接原网址，在参照日期后写「[Telegram 转存](消息网址)」，和其它存档链接并列。因为漏图列入清单的，会接在已有的存档链接后面。清单以外的，要手动写。

发送时：

+   同一网址只发一次，记录在 `~/.local/share/ggame-archive/telegram.json`。
+   一条通常半分钟内做完，图片、视频多的，或者前面有人在发时更久。不要加 `timeout`，条数多就放到后台运行。中途断了重跑同一条命令，发完了的只补脚注，不会再发。发到一半断的会停下来，按提示到频道看过，再用 `--sent` 或 `--force`。
+   发完正文先写脚注，再回复一条原链接，留下 Telegram 自己抓取的预览。暂时没有预览时先留着，过 3 分钟、半小时、一天各重抓一次，一直没有才删掉。重抓都在后台做，等一小时内的，其余的下次运行时接着做，也可以运行 `telegram.py --retry-previews`。
+   预览是登录页、出错页的网站，以后不再发链接。只是没有预览的，从没成功过、又连着三条都等不到，才不再发。要再试加 `--preview`。
+   小红书只认带 `xsec_token` 的链接，登录也打不开普通链接。只有普通链接时，请 Lia 从 App 或网页上复制完整链接。
+   知乎和 NGA 用本机 Chrome 的登录状态，钥匙串会询问。一次存一条，见[频道待发清单](LIA-ARCHIVE.md#频道待发清单)。
+   标题、作者、正文里的 `@abc` 由脚本链接到原网站的主页，不然 Telegram 会链接到同名的别人。不知道主页网址的，或者名字后面是省略号、可能被截断过的，改用等宽字体。邮箱和网址里的 `@` 不动。手动发消息时也要这样写。

大文件：

+   上传走迷雾通（本机 9909 端口），不走 7901 的付费节点。文件超过 10 MB 而迷雾通没开时，脚本会停下。
+   单个文件最大 50 MB。`.secrets/telegram.env` 里有 `API_ID`、`API_HASH` 时，大文件改用另一种接口发（`big_file.py`），最大 2000 MB，回复在正文后面。节点好的时候几十 MB 不到一分钟，差的时候要一个多小时，所以放到后台运行；不占频道的队，换节点、断线会接着传。再大的不上传，消息里会注明。
+   大文件没发成，或者以前因为太大没发的，用 `telegram.py 原网址 --big-files` 补发。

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

## 补充旧记录

`archive.py` 遇到同一文件夹的相同网址时，仅补网页或文档的空标题、作者、日期和网站名或出版者。
已有内容请在 Zotero 中核实后手动修改。更新前会检查条目版本，避免覆盖同时进行的编辑。

## 本机设置

+   `.secrets/`（不进 git）：`ia-s3.env` 放 Internet Archive 的 S3 密钥；`archive.env` 放本机常驻 Qwen 服务的地址、模型名和密钥文件路径（可选；脚本只调用已在运行的服务，不自己加载模型）。
+   Zotero 没开时脚本会在后台打开，等它就绪再开始存档，不用先手动打开。
+   Zotero 需开启「允许此计算机上的其他应用程序与 Zotero 通信」，并用 `zotero-mcp authorize-local` 授权本地写入。
+   「复制 ggame 脚注」菜单：在 macOS 运行一次 `python3 scripts/archive/install_footnote.py`，将打印出的本机 XPI 文件拖进 Zotero 10 插件管理器。更新脚注脚本后再运行安装命令刷新本机副本。
+   浏览器用 [agent-browser](https://github.com/vercel-labs/agent-browser)（`brew install agent-browser && agent-browser install`），资料目录在 `~/.agent-browser/profiles/ggame-archive`。
