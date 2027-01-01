---
title: Microsoft Bing
description: "2009年6月 上线后即出现简体中文审查，微软称是无意的错误，但未完全修复。本页记录 GreatFire 等机构的审查测试、2019 年和 2021 年的网络故障，以及搜索建议先后被关闭 30 天、7 天和 15 天。"
teaser: "一上线就审查简体中文搜索，搜索建议先后被关闭 30 天、7 天和 15 天。"
date: "2026-12-31T14:51:54"
search_aliases: [必应, 微软必应, Bing]
dateCreated: "2021-12-17T23:44:06"
banner:
  scene: full-microsoft-bing
---

## 简介

> [!summary inline end]+ Microsoft Bing
>
> ![必应标志，四色方块和灰色的 Microsoft Bing 字样](https://media.gledos.science/ggame/company/Microsoft/Bing/logo.svg#only-light){ width="220" data-footnote="logo" }
> ![必应标志，四色方块和白色的 Microsoft Bing 字样](https://media.gledos.science/ggame/company/Microsoft/Bing/logo-white.svg#only-dark){ width="220" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Microsoft Bing<br>微软必应 |
> | --- | --- |
> | 类型 | 搜索引擎 |
> | 网址 | 国际版 [www.bing.com](https://www.bing.com/)<br>大陆版 [cn.bing.com](https://cn.bing.com/) |
> | 运营者 | [微软](index.md) |
> | 上线时间 | 2009-06-03 |
> | 状态 | 运营中 |
> | GFW 状态 | 国际版 [](https://en.greatfire.org/https/www.bing.com "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked<br>大陆版 [](https://en.greatfire.org/https/cn.bing.com "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked |
>
> </div>

<ruby>微软必应<rt>Microsoft Bing</rt></ruby> 是微软的搜索引擎，2009年6月3日 上线，前身是 MSN Search、Windows Live Search 和 Live Search。[^enwiki]
2020 年由 Bing 改名为 Microsoft Bing。[^erica]

面向大陆以外的必应是 `www.bing.com`，大陆版是 `cn.bing.com`。[^zhwiki]
大陆版又分「国内版」和「国际版」两个选项。<ruby>公民实验室<rt>Citizen Lab</rt></ruby> 把两者都算作大陆地区的必应，没有找到说明两者区别的文档，测试发现「国际版」一般把字母当成英文，「国内版」更容易当成拼音。[^erica]
下文的「国际版」除另有说明外，都指面向大陆以外的必应。

## 2009 年简体中文审查

2009年6月 必应推出后，就开始审查言论了，只要使用简体中文搜索，即使不是大陆 IP，也会遭到审查。
同月，《纽约时报》专栏作者 <ruby>尼古拉斯·克里斯托夫<rt>Nicholas Kristof</rt></ruby> 发现，用简体字在必应搜索，得到的是审查过的结果，在美国、台湾和香港搜索也一样，例如搜天安门只有广场的漂亮照片。用英文或繁体字搜索，结果是正常的。
微软先说据他们所知没有这回事。克里斯托夫核实后，告诉微软怎样看到这些结果，微软承认存在，但称是无意的错误，答应修复。[^macc] 但五个月过去后，依然没有完全修复。

2009年11月20日，克里斯托夫再次撰文，说审查仍在继续，图片搜索尤其明显。
微软发言人 Kevin Kutz 这时的说法是，原来的错误已经修好，搜索结果会偏重使用这种文字的国家的内容，简体字的结果是算法造成的。克里斯托夫不接受这个解释，呼吁抵制必应。[^bmb]

同日，必应高级总监 Adam Sohn 在官方博客回应，称克里斯托夫夏天报道的网页搜索错误已经修好，当天又查出大陆以外用简体字搜索图片时「not functioning properly」（运作不正常），预计感恩节前修复。文章把两次问题都称为错误，没有承认是审查。[^c2cr]

<span id="进一步研究-bing-国际版简体中文审查"></span>
<span id="greatfire-的研究"></span>

## 2014 年 GreatFire 的测试

2014年2月11日，反审查组织 GreatFire 发表文章，称必应在大陆以外也审查了部分搜索结果。
当时必应会显示搜索是否删除了因法律法规而删除的条目，所以 GreatFire 制作了这个测试，分别在美国和大陆，用国际版 Bing 和大陆版「必应」搜索同一批词。当时打开哪个版本由浏览器的 Cookie 决定，与域名无关。[^bpccg]

有些页面的底部会出现下面三种提示中的一种，有些删除了结果却没有任何提示：[^bpccg]

+   通用删除提示：「某些结果已被删除」
+   部分审查提示：「依据中国的法律法规，我们屏蔽了特定的相关搜索结果。」
+   完全审查提示：「由于中国法律法规的限制，我们删除了这些搜索词的结果。」

测试结果如下：[^bpccg]

| 搜索词 | 在美国访问国际版 | 在美国访问大陆版 | 在大陆访问国际版 | 在大陆访问大陆版 |
| --- | --- | --- | --- | --- |
| 自由微博 ※ | 严重的审查<br>通用删除提示 | 严重的审查<br>部分审查提示 | 严重的审查<br>通用删除提示 | 严重的审查<br>部分审查提示 |
| 达赖喇嘛 | 严重的审查<br>无审查提示 | 严重的审查<br>无审查提示 | 严重的审查<br>通用删除提示 | 严重的审查<br>部分审查提示 |
| 自由门 | 搜索结果正常<br>无审查提示 | 无结果<br>完全审查提示 | 无结果<br>完全审查提示 | 无结果<br>完全审查提示 |
| 六四事件 | 搜索结果正常<br>无审查提示 | 搜索结果正常<br>无审查提示 | 少量搜索结果<br>通用删除提示 | 少量搜索结果<br>部分审查提示 |
| site:freeweibo.com<br>（自由微博） | 自由微博主页不在结果中<br>通用删除提示 ※※ | 自由微博主页不在结果中<br>部分审查提示 | 自由微博主页不在结果中<br>通用删除提示 | 自由微博主页不在结果中<br>部分审查提示 |
| site:nytimes.com<br>（纽约时报） | 搜索结果正常<br>无审查提示 | 搜索结果正常<br>无审查提示 | 部分搜索结果<br>通用删除提示 | 部分搜索结果<br>部分审查提示 |
| site:dongtaiwang.com<br>（动态网） | 搜索结果正常<br>无审查提示 | 搜索结果正常<br>无审查提示 | 少量搜索结果<br>通用删除提示 | 少量搜索结果<br>部分审查提示 |

※ 没有任何来自 freeweibo.com 的结果。搜索「freeweibo」时也不显示它的主页，而且没有审查提示。自由微博是 GreatFire 创建的网站，提供匿名、不受屏蔽的新浪微博搜索。[^bpccg]

※※ 关闭安全搜索后，提示会消失，但仍不显示自由微博的主页。[^bpccg]

GreatFire 在发表前把研究结果报告给微软，要求解释，并问是不是技术错误。[^bpccg] 微软回复「Thanks for your inquiry. We have no comment on this topic.」（感谢你的询问，对此不予置评）。[^scale]
2月11日，《卫报》也在美国用简体中文搜索「达赖喇嘛」，排在最前面的是中央电视台纪录片的资料，接着是两条百度百科，与英文搜索的结果完全不同。[^guard]

文章发表后，微软回应称，系统错误使部分搜索误出现了删除提示，大陆以外的搜索结果本身没有改动。
微软还说，自由微博的主页不在结果里，是因为以前被标为低质量或成人内容，复查后认为可以收录。
2月12日，GreatFire 发文反驳，称结果没有改动的说法「simply not true」（根本不是事实），而且关闭安全搜索后仍找不到自由微博，与微软的解释不符。[^scale]

2014年3月19日，GreatFire 公布了研究者 Xia Chu 的测试。Xia Chu 在大陆内外搜索了 3 万多个词，发现必应对大陆用户有 139 个词完全不给出结果，有 329 个网站和 1593 个网址从不显示，日文、法文、德文、荷兰文和瑞典文的维基百科也在其中。与微软沟通后，这五种维基百科恢复显示。[^rship]

<span id="2014-年关闭大陆访问国际版通道"></span>

## 大陆版与国际版的切换

据维基百科，2014年8月21日 起，大陆用户打开国际版必应，会被强制跳转到大陆版，使用加密连接时则显示 404 错误。微软没有回应。[^zhwiki]

2017 年上半年，大陆用户打开 `global.bing.com` 也开始跳转到 `cn.bing.com`。[^zhwiki]
8月1日，大陆版必应开始区分「国内版」和「国际版」，可以在搜索栏上方切换。[^63275547][^zhwiki] 这个「国际版」仍在 `cn.bing.com` 下运行，同样受到审查。[^zhwiki]
实际切换到「国际版」后，只能搜索到一点英文的网页。
知乎用户对这个国际版的评价不一：有人说英文搜索结果接近 Google，也有人说它是「被阉割的产物」，不如以前能在语言选项里切换的英文版。[^63275547]

<span id="没有透明度报告"></span>

## 政府要求删除搜索结果

至少从 2010年9月 到 2015年9月，必应的帮助页面都写有处理政府删除要求的办法，不同时期的译文略有不同。下面是 2014年2月21日 的版本：

> [!quote]+ 必应 Bing 如何返回搜索结果[^ff808447]
>
> 如果政府机构要求删除显示的搜索结果与我们联系，我们需要政府机构提供适用法律和权利的证明，以及官方的删除要求申请。如果提供了这类证明且我们可以查证，那么我们可以履行删除申请。如果要求我们必须实施申请，我们将有限地实施申请。如果删除申请不符合国际标准，我们可能选择询问相关解释以进一步减少我们须履行的义务。

2014年2月，GreatFire 希望微软公布必应的透明度报告，统计全球被删除的搜索结果。[^bpccg]

2015年10月，微软开始公布各国政府要求删除内容的数量。2015 年上半年，大陆提出 165 项，几乎是其他国家总和的八倍。[^pcworld][^msgov] PCWorld 说，微软收到的各类删除要求主要针对必应。[^pcworld]
此后每半年公布一次，数字合计了必应、OneDrive、Bing Ads 和 MSN 等服务。2025 年 7～12 月，大陆提出 384 项，微软处理了其中 351 项，占 91%。[^msgov]
报告的网页只列出各国的总数，没有单列必应，仍无法查证每一条被删除的结果具体违反了哪一条法律，也无法知道必应一年移除了多少个结果，其中违反某条法律的占比是多少。[^msgov]

<span id="charles-liu-的研究"></span>

## 2016 年英文搜索结果异常

2016年1月1日，用大陆版必应搜索英文，结果里大量出现新华社、《中国日报》等官方媒体的内容。The Nanfang 编辑 Charles Liu 试了几个词：[^bgfciec]

+   BBC：第一条不是 BBC 官网，而是新华社批评 BBC 的文章。
+   Wikipedia：出现一篇贬低维基百科的文章。
+   CNN：没有 CNN 官网，第二条是大陆商人扬言收购 CNN 的旧闻。
+   The New York Times：没有《纽约时报》官网，出现的是一年前大陆官方斥责该报的新华社文章。
+   United States of America：没有与美国直接相关的结果，出现的是两条关于中国外交部的页面。

这些结果基本没有有效信息，也无法通过这些关键词找到官网。
1月2日，这些结果已经不再出现。[^bgfciec]

<span id="2019-年首次故障"></span>

## 2019 年无法访问

2019年1月22日，自媒体「新闻实验室」的方可成发表《搜索引擎百度已死》，说百度搜索结果的第一页基本上有一半以上指向百度自家的产品，尤其是内容「质量堪忧」的百家号。文章提到了百度如何被百家号占据，成为低质量的搜索引擎。[^sebd]

2019年1月23日 下午，大陆开始大范围打不开 `cn.bing.com`，页面显示服务器拒绝连接，二级域名仍可以访问。[^172] 当时可用的备用网址是 `www2.bing.com` 和 `www4.bing.com`。[^zhwiki]

1月23日 晚，界面新闻称：「得到必应相关人员证实，由于百度流量冲向必应，必应浏览器暂时无法使用，目前还未恢复。必应已经组织人员修复。」[^hrfqzka]
界面新闻不久后删除了这条消息，只剩其他媒体的转载。[^zhwiki]
「百度流量冲向必应」指的是用户流量。Lia 推测，这名人员认为是大量用户从百度涌入，相当于造成了 DDoS，然后出现了大规模访问故障。

1月24日 上午，FT中文网发表《必应搜索在中国遭屏蔽》：

> [!quote]+ 必应搜索在中国遭屏蔽[^1215]
>
> 两位了解中国政府命令的消息人士证实，必应已遭屏蔽。其中一位消息人士解释称，中国主要国有电信公司之一的中国联通(China Unicom)证实，政府已下令屏蔽必应。

同日，微软发言人确认必应在大陆无法访问，表示「正在积极应对，以确定下一步相关措施」。[^172][^cmbcb]
微软总裁 <ruby>布拉德·史密斯<rt>Brad Smith</rt></ruby> 在达沃斯接受采访时说，这种情况不是第一次发生，有时是因为意见分歧，有时是因为与中国政府的协商困难，这次的原因还在查。[^80292]

1月24日 21 时左右，部分地区开始恢复，[^172][^zhwiki] 1月25日 基本完全恢复。
微软没有公开对这起严重事故做出任何直接回应，只通过媒体简单确认了无法访问，并表示会尝试解决。

1月28日，中央社转述路透社的报道，知情人士称无法访问是技术错误，不是被封锁。一名微软人士说，从技术上看，情形与被中国政府封锁的网站类似，但微软事先没有收到通知，这次中断也不是中国政府的意思。
中国当局和微软都没有就此评论。[^80177] 微软没有公布调查报告，这个事件就此结束。

<span id="全球审查"></span>

## 2021 年「坦克人」图片消失

2021年6月4日 是六四事件 32 周年，所有地区的必应搜索都审查了一张图片，数小时之后才修好。路透社报道称，当天美国、德国、新加坡等地的用户在必应搜索「Tank man」（坦克人），找不到图片。[^nktan][^dwtank] 《纽约时报》援引大陆以外的用户说，图片和视频搜索都没有相关内容，文本搜索仍有结果。[^nyttank]
DuckDuckGo 等使用微软搜索数据的搜索引擎也受到影响。[^nktan][^dwtank]

微软称这是「意外的人为差错」，[^nyttank] 但没有说明是什么差错、怎么发生的。[^05315] 微软承认问题几小时后，搜索结果里还只有其他地方的坦克图片。[^nktan] 到 6月5日 早些时候，图片和视频已经重新出现。《纽约时报》说，还不清楚受影响的地区有多大。[^nyttank]

这件事导致必应在全球受到一些抵制。6月7日，文本编辑器 [Notepad++](../../software/notepad_plus_plus.md) 发布新版，从「在互联网上搜索」功能里移除了内置的必应。提交记录引用了路透社对此事的报道，说搜索引擎不做本职工作而去审查，结果就不再可靠。[^06657c8][^v8]

> [!abstract]+ 相关链接
>
> +   《[“坦克人”照片六四消失：微软被质疑屏蔽六四敏感内容](https://web.archive.org/web/20210620190150/https://www.rfa.org/mandarin/Xinwen/6-06052021114948.html)》, 自由亚洲电台.

## 关闭搜索建议

搜索建议是在搜索框里输入文字时自动给出的联想词。大陆版必应几次按政府机构的要求暂停这项功能。

### 2021 年关闭 30 天搜索建议并出现网络故障

2021年12月16日 17:36，V2EX 用户 Peven 发帖说打不开 `cn.bing.com`。[^822647] 17:56 的测速显示，联通多数还能访问，电信和移动不容易连上。[^17CE_12_16] 20:52，V2EX 用户 smartisan2047 也说联通正常，电信和移动连不上，[^822688] 也有人说联通后来同样打不开。[^822647]
12月17日 傍晚，V2EX 用户 Scirocco 说恢复了，次日清晨 bigmoejun 又说打不开。[^822647]

大陆版必应的网页底部添加了名为「搜索建议暂时关闭」的链接，指向 `cn.bing.com/cnlegal`，添加的时间不清楚。维基百科写的是 12月15日 开始暂停，[^zhwiki] 12月16日 20:21，Reddit 用户 Gaudi0209 已发帖提到。[^rhpn14]
这个页面只有大陆 IP 能打开，用其他地区的 IP 访问会出现熊猫错误。故障当晚，V2EX 用户 Greatshu 说不用代理打不开这个页面，开了代理又会跳转到国际版，要从 `www4.bing.com/cnlegal` 看。[^822647]
内容是一段英文：

> [!quote]+ `cn.bing.com/cnlegal` 的提示（2021年12月16日）[^822647][^bcng]
>
> Bing China has been required by the relevant government agency to suspend the search auto suggestion feature in mainland China for 30 days under PRC laws. Bing is a global search platform and remains committed to respect the rule of law and users’ right to access information and to help users find information to the greatest extent feasible under applicable laws.

大意是，相关政府机构依照中华人民共和国法律，要求必应中国在大陆暂停搜索建议功能 30 天。

12月18日 上午，备用网址 `www4.bing.com`[^822647] 和 `www2.bing.com` 也出现了访问故障。当天上午，V2EX 用户 Scirocco 说联通仍能访问，电信不行。[^822647] 12:30 左右，大陆的网络基本完全恢复。[^213]
2022年1月17日，IT之家报道，搜索建议功能已经恢复。[^98911][^56437]

> [!abstract]+ 相关链接
>
> +   [最近必应中文搜索是否出现问题？](https://web.archive.org/web/20211216154036/https://www.zhihu.com/question/288799107), 知乎.
> +   [2021 年 12月 16日 18:30许，必应搜索在中国无法访问](https://web.archive.org/web/20211216153602/https://old.reddit.com/r/China_irl/comments/rhrb5x/2021_年_12月_16日_1830许必应搜索在中国无法访问/), reddit/China_irl.

### 2022 年关闭 7 天搜索建议

2022年3月19日，IT之家和凤凰网科技报道，大陆版必应再次关闭搜索建议，为期 7 天。[^08614][^nZ1]
次日，一名 V2EX 用户说，必应的网页快照功能当时也用不了。[^841505]

> [!quote]+ `cn.bing.com/cnlegal` 的提示（2022年3月19日）[^08614]
>
> Bing China has been required by the relevant government agency to suspend the search auto suggestion feature in mainland China for 7 days under PRC laws. Bing is a global search platform and remains committed to respect the rule of law and users’ right to access information and to help users find information to the greatest extent feasible under applicable laws.

与上一次相比，只有天数从 30 改成 7。2022年3月26日，搜索建议功能恢复。[^09826]

### 2024 年关闭 15 天搜索建议

2024年2月3日，必应贴吧用户 赤子涵心 发帖说，这几天突然没有搜索建议了。网页左下角又出现了「搜索建议暂时关闭」链接。[^98763] 维基百科写的是 2月2日 起暂停。[^zhwiki]
2月4日，知乎用户 wyivz（后来改名 0x800f081f）记下了提示内容：

> [!quote]+ `cn.bing.com/cnlegal` 的提示（2024年2月4日）[^34410]
>
> Bing China has been required by the relevant government agency to suspend the search auto suggestion feature in mainland China for 15 days under PRC laws. Bing is a global search platform and remains committed to respect the rule of law and users’ right to access information and to help users find information to the greatest extent feasible under applicable laws.

wyivz 说，在浏览器的地址栏里用必应搜索，仍能看到搜索建议。[^34410] 数日后仍没有媒体报道这次关闭。
2月17日，聚高 在文章下留言说「今天好像恢复了」。[^34410]

## 公民实验室的研究

2022年5月19日，多伦多大学的公民实验室发表报告，称必应的搜索建议会过滤在大陆政治敏感的人名，中文和英文都有，在美国和加拿大使用也受影响。
Windows 自带的搜索和使用必应数据的 DuckDuckGo 同样如此。[^erica]

2023年4月26日，公民实验室发表报告，比较了必应、百度、哔哩哔哩、抖音、京东、微博等 8 个大陆可用的搜索平台，共发现 6 万多条审查规则。
百度的规则比必应多，但必应的政治审查规则涵盖更广，受影响的搜索结果也更多，平均限制显示的网站域名也比百度多。[^china]

## 2023 年网络故障

2023年8月19日，多个省份的用户打不开必应。微软论坛用户 LiCaoZ 发文称，当天 11 时起，部分省份的中国移动网关屏蔽了包括必应在内的部分微软服务，中国广电的部分用户可能也受影响。文中说明自己不是微软员工。[^e99a3]
文章写的「移动侧通报故障原因」是护网行动，[^hwxd] 预计九月恢复。给出的解决办法是更换运营商、使用代理服务器、修改 Hosts，或者使用镜像网站 `s.cn.bing.net`。[^e99a3]
当天 17:10，LiCaoZ 更新说，根据用户反馈和自己的验证，必应已经在部分省市恢复。[^e99a3][^13540]
据维基百科，微软员工随后在帖子下说这不是官方公告，要求删除，帖子后来被删。[^zhwiki]

## 2024 年美国参议员的批评

2024年3月，《彭博商业周刊》报道称，大陆版必应有一份包含数千个网站、词语和短语的黑名单，涉及人权、民主和诺贝尔和平奖等话题。
美国参议员 <ruby>马克·华纳<rt>Mark Warner</rt></ruby> 随后呼吁微软考虑关闭大陆版必应，<ruby>马可·鲁比奥<rt>Marco Rubio</rt></ruby> 也批评了微软。[^yfbing]

微软发言人称，大陆版必应是当地「the least censored search engine」（审查最少的搜索引擎），退出只会切断用户原本能通过必应得到的信息，微软也只在收到范围有限、且认定自己必须遵守的法律命令时才删除结果。[^yfbing]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [微软](index.md)
> +   [LinkedIn](../../software/LinkedIn.md)
> +   [GFW](../../censorship/技术/GFW.md)

[^logo]: *[File:Microsoft Bing logo.svg](https://commons.wikimedia.org/wiki/File:Microsoft_Bing_logo.svg)*, Wikimedia Commons.（参照 2026-12-30）附言：深色主题的版本把灰色的字改成了白色。

[^enwiki]: *[Microsoft Bing](https://en.wikipedia.org/wiki/Microsoft_Bing)*, Wikipedia.（参照 2026-12-30）

[^erica]: Jeffrey Knockel, Lotus Ruan, *[Bada Bing, Bada Boom: Microsoft Bing’s Chinese Political Censorship of Autosuggestions in North America](https://citizenlab.ca/2022/05/bada-bing-bada-boom-microsoft-bings-chinese-political-censorship-autosuggestions-north-america/)*, The Citizen Lab, 2022-05-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230075221/https://citizenlab.ca/research/bada-bing-bada-boom-microsoft-bings-chinese-political-censorship-autosuggestions-north-america/)）

[^zhwiki]: 《[Microsoft Bing](https://zh.wikipedia.org/wiki/Microsoft_Bing#网络审查)》, 维基百科.（参照 2026-12-30）附言：2014年8月21日 开始跳转一说，暂无其他资料证明。上线日期，信息框写 2009年6月1日，正文写 6月3日。

[^macc]: Nicholas Kristof, *[Microsoft and Chinese Censorship](http://kristof.blogs.nytimes.com/2009/06/24/microsoft-and-chinese-censorship/)*, The New York Times, 2009-06-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20100710232333/http://kristof.blogs.nytimes.com/2009/06/24/microsoft-and-chinese-censorship/)）

[^bmb]: Nicholas Kristof, *[Boycott Microsoft Bing](http://kristof.blogs.nytimes.com/2009/11/20/boycott-microsoft-bing/)*, The New York Times, 2009-11-20.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20110219193403/http://kristof.blogs.nytimes.com/2009/11/20/boycott-microsoft-bing/)）

[^c2cr]: Adam Sohn, *[Committed to Comprehensive Results](http://blogs.bing.com/search/2009/11/20/committed-to-comprehensive-results/)*, Bing Search Blog, 2009-11-20.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20150322022104/http://blogs.bing.com/search/2009/11/20/committed-to-comprehensive-results/)）

[^bpccg]: percy, 《[Bing在全球实行中国式审查](https://zh.greatfire.org/blog/2014/feb/bing-practicing-chinese-censorship-globally)》, GreatFire, 2014-02-11.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20140221150345/https://zh.greatfire.org/blog/2014/feb/bing-practicing-chinese-censorship-globally)）

[^scale]: percy, *[No error here: Microsoft deploying Chinese censorship on global scale](https://zh.greatfire.org/blog/2014/feb/no-error-here-microsoft-deploying-chinese-censorship-global-scale)*, GreatFire, 2014-02-12.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20140701175719/https://zh.greatfire.org/blog/2014/feb/no-error-here-microsoft-deploying-chinese-censorship-global-scale)）

[^guard]: Dominic Rushe, *[Bing censoring Chinese language search results for users in the US](https://www.theguardian.com/technology/2014/feb/11/bing-censors-chinese-language-search-results)*, The Guardian, 2014-02-11.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230080549/https://www.theguardian.com/technology/2014/feb/11/bing-censors-chinese-language-search-results)）

[^rship]: *[Bing Bests Baidu Censorship](https://en.greatfire.org/blog/2014/mar/bing-bests-baidu-censorship)*, GreatFire, 2014-03-19.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20140528193033/https://en.greatfire.org/blog/2014/mar/bing-bests-baidu-censorship)）

[^63275547]: 《[如何评价Bing搜索中国页面8月1日起区分国内版与国际版？](https://www.zhihu.com/question/63275547)》, 知乎.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211218042357/https://www.zhihu.com/question/63275547)）

[^ff808447]: 《[必应 Bing 如何返回搜索结果](http://onlinehelp.microsoft.com/zh-CN/bing/ff808447.aspx)》, Microsoft.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20140221075520/http://onlinehelp.microsoft.com/zh-CN/bing/ff808447.aspx)）附言：2010年9月25日 和 12月21日 的版本大意相近，但「有限地实施申请」一句当时写的是「按照法律要求执行操作」。到 2016年2月2日，这一页已显示「主题不再可用」。

[^pcworld]: Blair Hanley Frank, *[Microsoft details takedown requests in expanded transparency report](https://www.pcworld.com/article/423997/microsoft-details-takedown-requests-in-expanded-transparency-report.html)*, PCWorld, 2015-10-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211209120902/https://www.pcworld.com/article/423997/microsoft-details-takedown-requests-in-expanded-transparency-report.html)）

[^msgov]: *[Government Requests for Content Removal Report](https://www.microsoft.com/en-us/corporate-responsibility/government-content-removal-requests-report)*, Microsoft.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230091259/https://www.microsoft.com/en-us/corporate-responsibility/government-content-removal-requests-report)）

[^bgfciec]: Charles Liu, *[Bing Goes Full-on Censorship in English Search Results Within China](https://thenanfang.com/search-engine-bing-com-featuring-skewed-results-china/)*, The Nanfang, 2016-01-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20180107175119/https://thenanfang.com/search-engine-bing-com-featuring-skewed-results-china/)）附言：网页上显示的 2016-05-17 是更新日期。

[^sebd]: 方可成, 《[搜索引擎百度已死](https://www.huxiu.com/article/282406.html)》, 虎嗅网, 2019-01-22.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201111072259/https://www.huxiu.com/article/282406.html)）

[^172]: 远洋, 《[微软必应中国部分地区已恢复访问](https://www.ithome.com/0/407/172.htm)》, IT之家, 2019-01-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20190502202234/https://www.ithome.com/0/407/172.htm)）

[^hrfqzka]: 《[因百度流量冲向必应 必应暂时无法使用](http://finance.sina.com.cn/roll/2019-01-23/doc-ihrfqzka0445279.shtml)》, 新浪财经, 2019-01-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20190902121845/http://finance.sina.com.cn/roll/2019-01-23/doc-ihrfqzka0445279.shtml)）附言：转载自界面新闻。

[^1215]: 杨缘, 《[必应搜索在中国遭屏蔽](http://www.ftchinese.com/story/001081215)》, FT中文网, 2019-01-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20190124044953/http://www.ftchinese.com/story/001081215)）

[^cmbcb]: Paul Mozur, Karen Weise, *[China Appears to Block Microsoft’s Bing as Censorship Intensifies](https://www.nytimes.com/2019/01/23/business/china-microsoft-bing.html)*, The New York Times, 2019-01-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211023144607/https://www.nytimes.com/2019/01/23/business/china-microsoft-bing.html)）

[^80292]: 《[Bing在中國斷線非首次 微軟還在找原因](https://www.cna.com.tw/news/acn/201901250292.aspx)》, 中央通訊社, 2019-01-25.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20190126212448/https://www.cna.com.tw/news/acn/201901250292.aspx)）

[^80177]: 陳家倫, 《[Bing中國異常 消息人士：技術錯誤](https://www.cna.com.tw/news/acn/201901280177.aspx)》, 中央通訊社, 2019-01-28.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20250123133753/https://www.cna.com.tw/news/acn/201901280177.aspx)）

[^nktan]: Joseph Menn, Paresh Dave, *[Microsoft says error led to no matching Bing images for Tiananmen ‘tank man’](https://www.reuters.com/technology/microsoft-bing-raises-concerns-over-lack-image-results-tiananmen-tank-man-2021-06-04/)*, Reuters, 2021-06-04.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210705124052/https://www.reuters.com/technology/microsoft-bing-raises-concerns-over-lack-image-results-tiananmen-tank-man-2021-06-04/)）

[^dwtank]: 《[“坦克人”照片搜不到 微软Bing被质疑屏蔽六四敏感内容](https://www.dw.com/zh/坦克人照片搜不到-微软bing被质疑屏蔽六四敏感内容/a-57786620)》, 德国之声, 2021-06-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210620000617/https://www.dw.com/zh/坦克人照片搜不到-微软bing被质疑屏蔽六四敏感内容/a-57786620)）

[^nyttank]: 孟建国, 《[微软必应“六四”当日屏蔽“坦克人”图片](https://cn.nytimes.com/business/20210607/bing-tank-man-microsoft/)》, 纽约时报中文网, 2021-06-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210612060310/https://cn.nytimes.com/business/20210607/bing-tank-man-microsoft/)）

[^05315]: Zen Soo, Frank Bajak, *[Microsoft says 'tank man' image blocking due to human error](https://abcnews.go.com/Technology/wireStory/microsoft-tank-man-censorship-due-human-error-78105315)*, ABC News, 2021-06-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210628172506/https://abcnews.go.com/Technology/wireStory/microsoft-tank-man-censorship-due-human-error-78105315)）附言：美联社稿件。

[^06657c8]: *[Remove Microsoft Bing from search engines for Search on Internet command](https://github.com/notepad-plus-plus/notepad-plus-plus/commit/06657c82b3b9a1871c483982282f046b1ac7b3be)*, GitHub, 2021-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210608143826/https://github.com/notepad-plus-plus/notepad-plus-plus/commit/06657c82b3b9a1871c483982282f046b1ac7b3be)）

[^v8]: *[Notepad++ v8 release](https://notepad-plus-plus.org/downloads/v8/)*, Notepad++, 2021-06-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210611062428/https://notepad-plus-plus.org/downloads/v8/)）

[^822647]: Peven, 《[必应崩啦？](https://www.v2ex.com/t/822647)》, V2EX, 2021-12-16.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211217114535/https://www.v2ex.com/t/822647)）附言：12月18日 的回复在存档之后，见原网页。

[^17CE_12_16]: 《[cn.bing.com GET测试结果 网站速度测试](http://www.17ce.com/site/http/20211216_751f80c05e5611eca8ff613adab63e9c:1.html)》, 17CE, 2021-12-16.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211216154611/http://www.17ce.com/site/http/20211216_751f80c05e5611eca8ff613adab63e9c:1.html)）附言：检测时间 17:56:36。返回 200 的监测点，联通 47 个里有 42 个，电信 53 个里有 4 个，移动 47 个里有 1 个。

[^822688]: smartisan2047, 《[疑似电信移动到联通互联节点故障导致 Bing 无法访问](https://www.v2ex.com/t/822688)》, V2EX, 2021-12-16.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211216153646/https://v2ex.com/t/822688)）

[^rhpn14]: Gaudi0209, 《[bing的在中国的搜索自动建议功能被暂停服务30天 目前.cn域名无法打开](https://old.reddit.com/r/China_irl/comments/rhpn14/bing的在中国的搜索自动建议功能被暂停服务30天_目前cn域名无法打开/)》, Reddit／China_irl, 2021-12-16.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211216153557/https://old.reddit.com/r/China_irl/comments/rhpn14/bing的在中国的搜索自动建议功能被暂停服务30天_目前cn域名无法打开/)）附言：发帖时间是 12:21:26 UTC。

[^bcng]: Nucon, 《[Bing 无法访问临时解决方案](https://www.nucomblog.com/bing-无法访问临时解决方案/)》, NucomBlog, 2021-12-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211218124110/https://www.nucomblog.com/bing-无法访问临时解决方案/)）

[^213]: 远洋, 《[微软 Bing（必应）已可正常访问](https://www.ithome.com/0/593/213.htm)》, IT之家, 2021-12-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211218062903/https://www.ithome.com/0/593/213.htm)）

[^98911]: 远洋, 《[微软 Bing 必应中国恢复“搜索建议”功能](https://www.ithome.com/0/598/911.htm)》, IT之家, 2022-01-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220801024724/https://www.ithome.com/0/598/911.htm)）

[^56437]: *[Bing’s suspension of auto-suggestion function shouldn’t be over-interpreted: expert](https://globaltimes.cn/page/202203/1256437.shtml)*, Global Times, 2022-03-21.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220321152746/https://www.globaltimes.cn/page/202203/1256437.shtml)）

[^08614]: 潇公子, 《[微软 Bing 必应在中国内地“搜索建议”暂时关闭 7 天](https://www.ithome.com/0/608/614.htm)》, IT之家, 2022-03-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231202083622/https://www.ithome.com/0/608/614.htm)）

[^nZ1]: 《[微软必应在内地“搜索建议”暂时关闭7天](https://i.ifeng.com/c/8EVnZ1E62aX)》, 凤凰网科技, 2022-03-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220319234845/https://i.ifeng.com/c/8EVnZ1E62aX)）

[^841505]: linshiyouxiang, 《[各位 Bing 最近搜索质量感觉有下降吗? (不排除是个人网络配置问题)](https://www.v2ex.com/t/841505)》, V2EX, 2022-03-19.（参照 2026-12-30）附言：快照功能一说见 Osk 在 2022-03-20 的回复。

[^09826]: 潇公子, 《[微软 Bing 必应在中国内地“搜索建议”功能已恢复](https://www.ithome.com/0/609/826.htm)》, IT之家, 2022-03-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230405191909/https://www.ithome.com/0/609/826.htm)）

[^98763]: 赤子涵心, 《[怎么没有搜索建议了](https://tieba.baidu.com/p/8886098763)》, 百度贴吧／必应吧, 2024-02-03.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240210132836/https://tieba.baidu.com/p/8886098763)）

[^34410]: wyivz, 《[微软Bing(CN)近日关闭了搜索建议功能](https://zhuanlan.zhihu.com/p/681434410)》, 知乎专栏, 2024-02-04.（参照 2026-12-30）附言：作者现在的用户名是 0x800f081f。

[^china]: Jeffrey Knockel, Ken Kato, Emile Dirks, *[Missing Links: A Comparison of Search Censorship in China](https://citizenlab.ca/2023/04/a-comparison-of-search-censorship-in-china/)*, The Citizen Lab, 2023-04-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230075902/https://citizenlab.ca/research/a-comparison-of-search-censorship-in-china/)）

[^e99a3]: LiCaoZ, 《[关于中国移动网络下部分 Microsoft 服务无法正常访问的解决方案](https://answers.microsoft.com/zh-hans/microsoftedge/forum/msedge_issue-msedge_win11/关于中国移/e0f15624-0873-4a88-9c06-e077b61e99a3)》, Microsoft 论坛, 2023-08-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230819092657/https://answers.microsoft.com/zh-hans/microsoftedge/forum/msedge_issue-msedge_win11/关于中国移/e0f15624-0873-4a88-9c06-e077b61e99a3)）

[^hwxd]: 护网行动是公安部牵头的网络安全演练，用来评估企事业单位的网络安全。公安部组织攻守两方，进攻方在一个月内对防守方发动网络攻击，找出防守方存在的安全漏洞。通过对抗，企事业单位的网络、系统和设备等的安全能力会大大提高。这段说明来自 LiCaoZ 的文章。

[^13540]: 泽泷, 《[中国移动网络部分 Microsoft 服务无法正常使用](https://www.ithome.com/0/713/540.htm)》, IT之家, 2023-08-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230819125732/https://www.ithome.com/0/713/540.htm)）

[^yfbing]: Ryan Gallagher, *[Microsoft is Attracting Growing Criticism for Censoring Bing in China](https://finance.yahoo.com/news/microsoft-attracting-growing-criticism-censoring-181250378.html)*, Bloomberg, 2024-03-21.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241006223730/https://finance.yahoo.com/news/microsoft-attracting-growing-criticism-censoring-181250378.html)）附言：Yahoo Finance 转载。
