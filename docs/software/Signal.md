---
title: Signal
description: "Signal 是端到端加密的即时通讯软件。2021 年 3 月起在大陆需要翻墙才能使用，2024 年 4 月又从 App Store 大陆区下架。"
date: "2026-12-23T16:55:19"
tags:
- 即时通讯
- gfw
dateCreated: "2021-03-18T10:40:04"
---

## 简介

> [!summary inline end]+ Signal
>
> ![Signal 标志](https://media.gledos.science/ggame/software/Signal/logo.svg){ id="fnref:logo" data-footnote="logo" }
>
> <div markdown=1 class="infobox">
>
> | 名称         | Signal |
> | ------------ | ------ |
> | 类型         | 即时通讯 |
> | 开发者       | Signal 技术基金会<br>Signal Messenger LLC |
> | 平台         | :material-apple-ios: iOS<br>:material-android: Android |
> | 首次发布     | 2014 |
> | 官网         | [signal.org](https://signal.org) |
> | 国内上架状态 | 2024-04-19 从 App Store 大陆区下架 |
> | GFW 状态     | [](https://en.greatfire.org/https/signal.org "GreatFire，2026-12-22 查询"){.gfw-blocked} blocked |
>
> </div>

Signal 是一款自由、开源的即时通讯软件，可以发送文字、图片和视频，也可以语音通话。[^88046]
消息采用端到端加密，只有收发双方能看到内容。[^ignal] 软件在 2014 年推出。[^40316]

## 注册和登录时收不到验证码

Signal 用手机号注册，需要接收验证码。在大陆，登录页面也受到网络封锁。[^63242]

2016年7月22日，有知乎用户提问说，用大陆手机号在 iPhone 上注册时收不到验证码，
换成美国手机号后收到了，却仍然无法登录。[^63242]

2020年7月10日，有 [V2EX](../website/V2EX.md) 用户表示短信和电话两种验证方式都收不到验证码，无法注册。
同年 9月15日，另一名用户回复说，自己以前能收到，现在也收不到了。[^88953] 收不到的原因未知。

## 大陆号码无法使用 CallKit

CallKit 是 iOS 的通话框架，能让第三方软件的来电像普通电话一样显示。2018年5月，
Apple 要求 App Store 大陆区的软件停用这一功能，详情可以阅读 [WAPI](../technology/WAPI.md#禁止-callkit) 条目。

2020年7月，《Signal 中国大陆使用报告》的作者影子与他人测试后确认，用大陆号码注册的 Signal 账号无法使用 CallKit。[^tsb2b]

## 使用时网络劣化

在被彻底封锁之前，Signal 在大陆使用时已经有网络劣化，难以发送图片等较大文件。
不过 2020年7月，《Signal 中国大陆使用报告》的作者用广东移动的宽带测试，可以正常收发图片等附件。[^tsb2b]

## 封锁前下载量上升

2020年8月6日，美国总统特朗普签署行政令，将从 9月20日 起禁止美国的个人和公司与微信进行交易。随后几个小时里，
Signal 在大陆的下载量开始激增。次日，Signal 发言人 Jun Harada 说「信不信由你，我们其实没有在中国被禁」。当时 iPhone 用户可以从 App Store 下载，
Android 用户可以从官网下载安装包。[^36184]

## 封锁

2021年3月15日，Signal 在大陆被彻底封锁。当天下午，大陆用户发现它无法正常访问。[^03634] 3月16日，《纽约时报》在上海和北京测试，
确认软件已无法使用，通过 VPN 连接后仍能运行。[^ignal] GreatFire 的检测显示，Signal 官网最晚从 3月15日 起遭到屏蔽。[^88046]

当天的外交部例行记者会上，彭博社记者问到为什么封禁 Signal，发言人赵立坚作了回应：[^88046]

> [!quote]+ 赵立坚的回应[^88046]
>
> 我不了解你提到的有关情况，请你向主管部门了解。作为原则，我可以告诉你的是，中国互联网是开放的。
> 同时，中国政府依法依规管理互联网。

此前 Signal 也曾数次出现不翻墙就无法使用的情况，之后又自行恢复，用户没有得到解释。[^55676]
这一次封锁后，软件仍可以从 App Store 大陆区下载。大陆的 Android 应用商店则没有上架 Signal。[^china]
据 Sensor Tower 统计，封锁时 Signal 在大陆 iOS 设备上的安装量接近 51 万次。[^china]

## 从 App Store 下架

2024年4月19日，Signal 与 WhatsApp、Threads、Telegram 一同从 App Store 大陆区下架。
Apple 称，公司因国家安全方面的关切被要求下架某些应用，但没有说明具体是哪些关切。[^3c4c4]
详情可以阅读 [App Store](../company/Apple/App_Store.md#下架多款社交软件) 条目。

## 相关内容

> [!abstract]+ 相关链接
>
> +   [域前置](../anti-censorship/域前置.md)：Signal 曾用来规避封锁的技术
> +   《[微信被封 这款代替软件下载量激增 竟没被“墙”](https://www.ipkmedia.com/微信被封-这款代替软件下载量激增-竟没被墙/)》, 光传媒, 2020-08-09.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201007015442/https://www.ipkmedia.com/微信被封-这款代替软件下载量激增-竟没被墙/)）
> +   《[微信在美将被封禁 Signal在中国下载量激增，LINE和户也大增](https://www.sohu.com/a/412260365_120595979)》, 搜狐, 2020-08-10.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006152836/https://www.sohu.com/a/412260365_120595979)）
> +   吕熙, 《[Signal“被墙了”](https://www.rfa.org/mandarin/Xinwen/wul0316c-03162021052806.html)》, 自由亚洲电台, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210318084148/https://www.rfa.org/mandarin/Xinwen/wul0316c-03162021052806.html)）
> +   《[不讓人民言論太自由？加密通訊軟體Signal疑似遭中國禁用](https://newtalk.tw/news/view/2021-03-16/549774)》, 新頭殼 Newtalk, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210316092346/https://newtalk.tw/news/view/2021-03-16/549774)）
> +   Bang Xiao 萧邦, 「[Multiple contacts in mainand China just confirmed difficulties using #Signal app from Monday evening.](https://twitter.com/BangXiao_/status/1371681976638267400)」, Twitter, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210316085651/https://twitter.com/BangXiao_/status/1371681976638267400)）
> +   GTAHarry, 《[Signal用戶報告在中國使用該聊天軟件出現困難](https://old.reddit.com/r/China_irl/comments/m625ii/signal用戶報告在中國使用該聊天軟件出現困難/)》, Reddit, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210318084119/https://old.reddit.com/r/China_irl/comments/m625ii/signal用戶報告在中國使用該聊天軟件出現困難/)）
> +   Kevin Collier, *[As Trump bans WeChat, some in China turn to encrypted messaging app Signal](https://news.yahoo.com/trump-bans-wechat-china-turn-191700145.html)*, Yahoo News, 2020-08-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201007015708/https://news.yahoo.com/trump-bans-wechat-china-turn-191700145.html?guccounter=1&guce_referrer=aHR0cHM6Ly9ndWNlLnlhaG9vLmNvbS8&guce_referrer_sig=AQAAAHohZ1v0ev45IGwmGrJ-YlKsMBqX6fX7BPsxwUJnssJefPzCAuYHNb3Cq1SVaOQ1An7nhlJIwA3SLh_Lbt08kTHZYmNJZWJByJ5Ih_RSFWjIMYmqmJytb4SgDiIq2Mlqwh-va3-f7dqE_-bRGEta98D-MVQwJmPXNU1ed4HKIQCb)）
> +   《[【Signal】外電：Signal疑似被中國禁用　需「翻牆」才可使用](https://inews.hket.com/article/2902488/【Signal】外電：Signal疑似被中國禁用　需「翻牆」才可使用?mtc=20023)》, 香港經濟日報, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210318084139/https://inews.hket.com/article/2902488/【Signal】外電：Signal疑似被中國禁用　需「翻牆」才可使用?mtc=20023)）
> +   Dylan Hill, 《[尋找高度安全的通訊方式？放棄Telegram投奔Signal！](https://medium.com/@hahaquadrad/尋找高度安全的通訊方式-放棄telegram投奔signal-f5ee473bb179)》, Medium, 2019-06-26.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20200307040653/https://medium.com/@hahaquadrad/尋找高度安全的通訊方式-放棄telegram投奔signal-f5ee473bb179)）
> +   《[Signal | 实在是不得不推荐的一款聊天软件](https://zhuanlan.zhihu.com/p/85935088)》, 知乎.（参照 2026-12-22, [Archive Today](https://archive.today/2020.10.07-013927/https://zhuanlan.zhihu.com/p/85935088 "https://archive.today/BK02M")）

[^88953]: sisterphoebe, 《[Signal ios App 收不到手机验证码，为什么呢？短信和电话验证方式都试过，都收不到，这样就注册不了了。](https://www.v2ex.com/t/688953)》, V2EX, 2020-07-10.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201007015113/https://www.v2ex.com/t/688953)）

[^63242]: 《[手机聊天软件Signal无法验证登录？](https://www.zhihu.com/question/48763242)》, 知乎, 2016-07-22.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201007015109/https://www.zhihu.com/question/48763242)）

[^tsb2b]: 影子, 《[Signal 中国大陆使用报告](https://tsb2blog.com/signal)》, TSBBLOG, 2020-07-12.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20200922155052/https://tsb2blog.com/signal)）

[^36184]: Kevin Collier, *[As Trump bans WeChat, some in China turn to encrypted messaging app Signal](https://www.nbcnews.com/tech/security/trump-bans-wechat-some-china-turn-encrypted-messaging-app-signal-n1236184)*, NBC News, 2020-08-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201007015700/https://www.nbcnews.com/tech/security/trump-bans-wechat-some-china-turn-encrypted-messaging-app-signal-n1236184)）

[^ignal]: 孟建国, 《[加密聊天软件Signal疑在中国被封锁](https://cn.nytimes.com/technology/20210317/china-signal/)》, 纽约时报中文网, 2021-03-17.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210318084205/https://cn.nytimes.com/technology/20210317/china-signal/)）

[^88046]: 洪沙、达扬, 《[加密消息应用软件Signal在中国停止运作](https://www.dw.com/zh/加密消息应用软件signal在中国停止运作/a-56888046)》, 德国之声, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210316152543/https://www.dw.com/zh/加密消息应用软件signal在中国停止运作/a-56888046)）

[^55676]: 《[中国封禁加密应用Signal 使用者须“翻墙”](https://www.abc.net.au/chinese/2021-03-17/encrypted-messaging-app-signal-no-longer-working-in-china/13255676)》, ABC中文, 2021-03-17.（参照 2026-12-22, [Archive Today](https://archive.today/2021.03.18-105332/https://www.abc.net.au/chinese/2021-03-17/encrypted-messaging-app-signal-no-longer-working-in-china/13255676 "https://archive.today/KVX5K")）

[^china]: Rita Liao, *[Rising encrypted app Signal is down in China](https://techcrunch.com/2021/03/15/signal-is-down-in-china/)*, TechCrunch, 2021-03-15.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210316144125/https://techcrunch.com/2021/03/15/signal-is-down-in-china/)）

[^03634]: 一冰, 《[Signal疑被墙 中国计划出新规筑更高的墙](https://www.rfa.org/mandarin/yataibaodao/meiti/bx-03172021103634.html)》, 自由亚洲电台, 2021-03-17.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210318084151/https://www.rfa.org/mandarin/yataibaodao/meiti/bx-03172021103634.html)）

[^3c4c4]: Aaron Tilley、Liza Lin、Jeff Horwitz, 《[苹果从中国应用商店下架WhatsApp和Threads](https://cn.wsj.com/articles/苹果从中国应用商店下架whatsapp和threads-a883c4c4)》, 华尔街日报中文网, 2024-04-19.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240419235250/https://cn.wsj.com/articles/苹果从中国应用商店下架whatsapp和threads-a883c4c4)）

[^40316]: 林兰, 《[又一款安全网络聊天应用Signal在中国被封](https://www.rfi.fr/cn/中国/20210316-又一款安全网络聊天应用signal在中国被封)》, RFI - 法国国际广播电台, 2021-03-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210316121038/https://www.rfi.fr/cn/中国/20210316-又一款安全网络聊天应用signal在中国被封)）

[^logo]: Signal Technology Foundation, *[File:Signal-Logo-Ultramarine (2024).svg](https://commons.wikimedia.org/wiki/File:Signal-Logo-Ultramarine_%282024%29.svg)*, Wikimedia Commons.（参照 2026-12-22, [固定版本](https://commons.wikimedia.org/w/index.php?title=File:Signal-Logo-Ultramarine_%282024%29.svg&oldid=1196220581)）
