---
title: Google翻译
description: "Google 的翻译服务。2014 年 Google 在大陆被大规模干扰后，.cn 域名的网页版仍可使用，2017 年手机应用也不再需要代理。2022年9月，Google 以使用率低为由停止大陆服务。"
teaser: "2017 年起手机应用不用代理也能用，2022 年以使用率低为由停止大陆服务。"
date: "2026-12-31T14:26:27"
dateCreated: "2022-09-29T15:41:05"
icon: material/google-translate
banner:
  scene: full-google-translate
---

## 简介

> [!summary inline end]+ Google翻译
>
> ![Google 翻译的图标，蓝色方块上的字母 G 和灰色方块上的「文」](https://media.gledos.science/ggame/company/Google/Google翻译/Google_Translate_logo.svg){ id="fnref:logo" width="120" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Google翻译<br>Google Translate<br>谷歌翻译 |
> | --- | --- |
> | 类型 | 翻译服务 |
> | 网址 | [translate.google.com](https://translate.google.com/) |
> | 运营者 | [Google](index.md) |
> | 上线时间 | 2006-04 |
> | 状态 | 运营中（全球）<br>2022-09 停止服务（大陆） |
> | GFW 状态 | .com [](https://en.greatfire.org/https/translate.google.com "GreatFire，2026-12-30 查询"){.gfw-partial} intermittent<br>.cn [](https://en.greatfire.org/https/translate.google.cn "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked |
>
> </div>

Google 翻译是 Google 提供的翻译服务，可以翻译文字和网页，2006年4月 推出，[^tr10] 当时用自己开发的统计翻译系统支持阿拉伯文和英文互译。[^smt06]
其他多数语言起初使用 SYSTRAN 引擎。2007年10月，网站上的 25 个语言对全部改用 Google 自己的系统，
此前只有阿拉伯文、中文和俄文使用。[^gos07] 巴别鱼、美国在线和雅虎也使用过 SYSTRAN 引擎。

## 2014 年封锁后仍可使用

<span id="网络问题"></span>
2014年5月27日 起，Google 的所有服务（各个 IP 段）在大陆被大规模干扰至今。[^2014b] GreatFire 在 6月1日 称，受影响的产品包括翻译。[^gf14]
但翻译和地图的网页版有 `.cn` 域名的入口，并且使用专门设在大陆的服务器和 IP 地址，所以当时仍然能正常使用。[^2014b][^tc17]

## 手机应用不再需要代理

2017年3月29日，Google 翻译的 Android 和 iOS 应用更新到 5.8 版。Google 称新版优化了大陆用户的体验，
Android 用户可以从 `translate.google.cn` 下载应用，iOS 用户可以从 App Store 下载。[^google_29]

此后，大陆用户不用代理就能使用这款应用。在此之前，应用要连上代理才能翻译，[^tc17] 但下载离线翻译包后可以离线翻译。
也有离线功能在大陆可能用不了的说法，见 [Google](index.md#限制大陆用户使用的功能)。
Google 向 TechCrunch 确认，应用由它在大陆的合资公司维护，要服从政府提出的要求和审查。[^tc17]

## 停止大陆服务

2022年9月29日，V2EX 用户 872517414 发现，打开 `translate.google.cn` 有时会看到跳转提示页，上面写着「translate.google.com.hk 请收藏我们的网址」。
Chrome 内置的翻译使用 `translate.googleapis.com`，这个域名原来会分配大陆的服务器地址，能够直连，发帖时已不再分配，内置翻译随之失效。
手动把域名指向大陆服务器的 IP 地址，还可以继续使用。当天，fengtalk 说前几天就见过这个跳转提示，
kttde 说 Chrome 内置的网页翻译这几天都用不了，bclerdx 则表示 `translate.google.cn` 仍能正常访问。[^883802]

2022年10月1日，Google 发言人告诉 TechCrunch，Google 已经停止大陆的 Google 翻译，原因是「使用率低」（due to low usage）。
TechCrunch 引述《南华早报》转引的 Similarweb 数据称，这项服务当年 8 月约有 5350 万次访问。据报道，受影响的还有阅读器 KOReader 等应用的翻译功能。
TechCrunch 在收到答复以前推测，如果不是技术问题，这次停用可能与 10月16日 召开的中共二十大有关。[^tc22] 其他说法见 [Google](index.md#2022年大规模封锁)。

大陆的网址改为把用户引到香港版，香港版在大陆不能访问。[^tc22][^cnbc22] `translate.google.cn` 现在只显示上述提示页。[^tcn]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Google](index.md)
> +   [GFW](../../censorship/技术/GFW.md)

[^logo]: *[File:Google Translate logo.svg](https://commons.wikimedia.org/wiki/File:Google_Translate_logo.svg)*, Wikimedia Commons.（参照 2022-09-29）

[^tr10]: Barak Turovsky, *[Ten years of Google Translate](https://blog.google/products/translate/ten-years-of-google-translate/)*, Google Blog, 2016-04-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20161107215644/https://blog.google/products/translate/ten-years-of-google-translate/)）

[^smt06]: Franz Och, *[Statistical machine translation live](https://research.google/blog/statistical-machine-translation-live/)*, Google Research Blog, 2006-04-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240519122026/https://research.google/blog/statistical-machine-translation-live/)）

[^gos07]: Alex Chitu, *[Google Switches to Its Own Translation System](https://googlesystem.blogspot.com/2007/10/google-translate-switches-to-googles.html)*, Google Operating System, 2007-10-22.（参照 2026-12-30）

[^2014b]: 《[2014年中国大陆屏蔽谷歌服务事件](https://zh.wikipedia.org/wiki/2014年中国大陆屏蔽谷歌服务事件)》, 维基百科, 2022-05-05.（参照 2022-09-29）

[^gf14]: *[Google disrupted prior to Tiananmen Anniversary; Mirror sites enable uncensored access to information](https://en.greatfire.org/blog/2014/jun/google-disrupted-prior-tiananmen-anniversary-mirror-sites-enable-uncensored-access)*, GreatFire, 2014-06-01.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20140603091308/https://en.greatfire.org/blog/2014/jun/google-disrupted-prior-tiananmen-anniversary-mirror-sites-enable-uncensored-access)）

[^google_29]: Google, 《[Google 翻译更新了](https://china.googleblog.com/2017/03/google_29.html)》, Google 黑板报, 2017-03-29.（参照 2022-09-29, [Internet Archive](https://web.archive.org/web/20220815040727/https://china.googleblog.com/2017/03/google_29.html)）

[^tc17]: Jon Russell, *[Google makes its Translate mobile apps available for users in China](https://techcrunch.com/2017/03/28/google-translate-china)*, TechCrunch, 2017-03-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20170330045704/https://techcrunch.com/2017/03/28/google-translate-china/)）

[^883802]: 872517414, 《[谷歌翻译疑似退出中国内地市场](https://www.v2ex.com/t/883802)》, V2EX, 2022-09-29.（参照 2022-09-29, [Internet Archive](https://web.archive.org/web/20220929071309/https://www.v2ex.com/t/883802)）

[^tc22]: Kyle Wiggers, *[Google appears to have disabled Google Translate in parts of China](https://techcrunch.com/2022/09/30/google-appears-to-have-disabled-google-translate-in-parts-of-china/)*, TechCrunch, 2022-09-30.（参照 2022-10-03, [Archive Today](https://archive.ph/3c9Ht)）附言：发布日期是美国时间，发言人的答复在北京时间 10月1日 早上补入。这份存档没有访问量一段，见 [2022年10月16日 的快照](https://web.archive.org/web/20221016105202/https://techcrunch.com/2022/09/30/google-appears-to-have-disabled-google-translate-in-parts-of-china/)。

[^cnbc22]: Arjun Kharpal, *[Google shuts down Translate service in China](https://www.cnbc.com/2022/10/03/google-shuts-down-translate-service-in-china-.html)*, CNBC, 2022-10-03.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20221003092228/https://www.cnbc.com/2022/10/03/google-shuts-down-translate-service-in-china-.html)）

[^tcn]: 打开 [translate.google.cn](https://translate.google.cn/) 的首页。（参照 2026-12-30）
