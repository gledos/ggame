---
title: 学习强国
description: "学习强国是中宣部制作的政治学习软件，2019年1月 上线，许多单位要求员工每天刷积分。App Store 的评分被关闭，编写刷分程序的人被拘留，Cure53 审计发现疑似后门的代码。"
date: "2026-12-27T17:00:12"
dateCreated: "2020-10-15T04:32:22"
banner:
  scene: full-xuexi-qiangguo
---

## 简介

> [!summary inline end]+ 学习强国
>
> ![学习强国图标](https://media.gledos.science/ggame/software/学习强国/logo.jxl){ id="fnref:logo" width="128" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | 学习强国<br>Study the Great Nation |
> | --- | --- |
> | 类型 | 政治学习、新闻、社交软件 |
> | 开发者 | 中共中央宣传部 |
> | 平台 | :material-apple-ios: iOS<br>:material-android: Android |
> | 首次发布 | 2019-01-01 |
> | 官网 | [xuexi.cn](https://www.xuexi.cn) |
> | App Store 评分 | 2019-02 关闭 |
>
> </div>

学习强国是中共中央宣传部制作的政治学习软件，结合了阿里巴巴的钉钉，2019年1月1日 上线。[^20190215][^wiki]
用户阅读新闻、观看视频和答题，可以得到「学习积分」。[^20190215]

各高校和地方政府的党支部安排管理员，指导和监督党员使用。[^20190215]
江西宜春经济技术开发区一名后来因编写刷分程序被拘留的工作人员称，单位要求全体人员下载，每天至少获得 30 个积分，不足的会被通报。
自由亚洲电台致电开发区，对方确认全员使用，并且有积分要求。[^xxrfa]

2019年10月 起，全国新闻采编人员要在学习强国上参加考试，没有通过就无法继续持有记者资格，不合格者可以补考一次。[^xxcna]

## 用户协议

> [!abstract]+ 相关链接
>
> +   《[学习平台信息保护政策](https://h5.xuexi.cn/page/setting/ios/protection-policy.html)》, 学习强国.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201015032431/https://h5.xuexi.cn/page/setting/ios/protection-policy.html)）
> +   《[学习强国隐私权政策](https://h5.xuexi.cn/page/protection-policy/index.html)》, 学习强国, 2020-06-10.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201015032434/https://h5.xuexi.cn/page/protection-policy/index.html)）

## 禁止评论评分

2019年2月13日，豆瓣用户发现学习强国在 App Store 没有评分了。[^douban]
分析公司 App Annie 保存了关闭前的 497 条评价，平均 2.7 颗星。[^20190215]

> [!quote]+ 纽约时报中文网[^20190215]
>
> 在“学习强国”案例当中，苹果应用商店这款应用的评分与评价功能目前无法使用。但分析公司App Annie已经保存了截至周二提交给苹果商店的497条评价。
>
> 总的来说，评价并不好。很多都带着冷嘲热讽的口吻。总共5颗星的评价平均评分只有2.7颗星。
>
> “大家都是自愿的安装的，”一位给了一颗星评价的评论者写道。“没人强迫我们。”

App Store 大陆区不显示学习强国的评分。[^app]

## 刷分工具 Fuck-XueXiQiangGuo

2019年3月，GitHub 上的刷分工具 [Fuck-XueXiQiangGuo](../anti-censorship/Fuck-XueXiQiangGuo.md) 走红，被介绍为「懒人刷分工具」。[^xxrfa]

同月，中国数字时代报道，江西宜春经济技术开发区安监局的这名工作人员，因编写学习强国的自动刷分程序被刑事拘留。这个程序向每名用户收取 80～85 元。
自由亚洲电台向安监局询问此事，对方称不清楚。[^xxrfa]

2021 年，福州一名网民通过 QQ 群传播学习强国外挂，被依据著作权法规处以警告，没收违法所得，罚款 1 万元。
福州市委网信办还发现 30 个传播外挂的网页、14 款外挂软件。[^xxfz]

## Cure53 的分析

2019年8月，德国网络安全公司 Cure53 受开放技术基金委托，审计了学习强国的 Android 版（2.5.1）。[^faq]
审计发现：[^otf][^sgn]

+   含有能以超级用户权限执行任意命令的代码，相当于已 root 设备的后门，但没有发现它被使用的证据
+   按照 960 款应用的列表，扫描用户设备上运行的其他应用
+   在涉及用户敏感数据的地方，开放技术基金称其「故意」使用弱加密算法
+   每天收集并发送详细日志，含有大量用户数据和应用活动

开放技术基金称，这些「后门」代码所在的包名含有「aliyun」和「alibaba」。[^otf]
国务院新闻办公室否认学习强国有这些功能，钉钉称其技术工具没有任何「后门代码」或扫描问题。[^wapo]

2019年10月16日，Cure53 补充说明，没有发现能影响未改动的普通设备的后门，相关代码也可能是开发时的遗留，或所用软件包的一部分。[^faq]
V2EX 上也有用户认为，判断设备是否 root 的函数在许多 SDK 里都有，报告的 root 部分不合理。[^608880]

> [!abstract]+ 相关链接
>
> +   *[This App Helps You Learn About China, While China Learns All About You](https://www.wsj.com/articles/china-broadens-data-collection-through-propaganda-app-and-translation-service-11571058689)*, The Wall Street Journal, 2019-10-14.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200919151658/https://www.wsj.com/articles/china-broadens-data-collection-through-propaganda-app-and-translation-service-11571058689)）
> +   Arjun Kharpal, *[〇〇's ideology app has 'backdoor' that could let Beijing snoop: Report](https://www.cnbc.com/2019/10/14/china-xi-jinping-ideology-app-has-backdoor-that-could-let-beijing-snoop-on-users-report.html)*, CNBC, 2019-10-14.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200401220822/https://www.cnbc.com/2019/10/14/china-xi-jinping-ideology-app-has-backdoor-that-could-let-beijing-snoop-on-users-report.html)）
> +   《[学习"强国"的后门 - 扫描你的手机、运行任意命令](https://www.iyouport.org/学习强国的后门-扫描你的手机、运行任意命令/)》, iYouPort, 2019-10-15.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200804060551/https://www.iyouport.org/学习强国的后门-扫描你的手机、运行任意命令/)）
> +   《[중국 안드로이드 인기어플 학습대국 대규모 사용자 해킹이 가능한 어플로 파악](https://www.clien.net/service/board/news/14159989)》, 클리앙, 2019-10-14.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201015043235/https://www.clien.net/service/board/news/14159989)）

## MIUI 权限使用统计白名单

2021年1月，有 V2EX 用户发现，小米手机的 [MIUI](../company/小米/MIUI.md) 把学习强国加入了白名单，隐私保护中的「权限使用统计」不记录学习强国的行为。[^748635]
把包名改掉后可以正常显示，发帖人据此认为，白名单是按包名添加的。
多名回帖者复现，把其它应用的包名改成学习强国的，也不会被记录，另有回帖称 EU 版复现失败。[^748635]

[^20190215]: Raymond Zhong, 《[“学习强国”App：在线版**〇〇〇**{: .mohu }“红宝书”](https://cn.nytimes.com/technology/20190215/china-communist-app/)》, 纽约时报中文网, 2019-02-15.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20190215133906/https://cn.nytimes.com/technology/20190215/china-communist-app/)）

[^wiki]: 《[学习强国](https://zh.wikipedia.org/wiki/学习强国)》, 维基百科.（参照 2026-12-27）

[^xxrfa]: 吳亦桐、李弘音, 《[強逼觀看「學習強國」軟件 公務員編寫程式逃避遭刑拘](https://www.rfa.org/cantonese/news/arrest-03222019083446.html)》, 自由亞洲電台, 2019-03-22.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227083812/https://www.rfa.org/cantonese/news/arrest-03222019083446.html)）

[^xxcna]: 張淑伶, 《[中國記者考學習強國 滿分不難質疑很少](https://www.cna.com.tw/news/acn/201911010129.aspx)》, 中央社, 2019-11-01.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227083810/https://www.cna.com.tw/news/acn/201911010129.aspx)）

[^douban]: 《[发现学习强国这个app没有评分了](https://www.douban.com/group/topic/132814272/)》, 豆瓣, 2019-02-13.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201015042753/https://www.douban.com/group/topic/132814272/)）

[^app]: 《[学习强国](https://apps.apple.com/cn/app/id1426355645)》, App Store.（参照 2026-12-27）

[^xxfz]: 福州新闻网, 《[福州一网民非法传播“学习强国”外挂软件被处罚](https://m.thepaper.cn/newsDetail_forward_12608598)》, 澎湃新闻, 2021-05-10.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227083743/https://m.thepaper.cn/newsDetail_forward_12608598)）

[^faq]: Cure53, *[“Study the Great Nation" Mobile Application: Cure53 Analysis FAQ](https://cure53.de/#study-the-great-nation-faq)*, Cure53, 2019-10-16.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201015030403/https://cure53.de/#study-the-great-nation-faq)）

[^otf]: *[Studying “Study the Great Nation”](https://www.opentech.fund/news/studying-study-the-great-nation/)*, Open Technology Fund.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200820180026/https://www.opentech.fund/news/studying-study-the-great-nation/)）

[^sgn]: Cure53, *[Analysis-Report “Study the Great Nation” 08.-09.2019](https://cure53.de/analysis_report_sgn.pdf)*, Cure53, 2019-09.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200918043709/https://cure53.de/analysis_report_sgn.pdf)）

[^wapo]: Anna Fifield, *[Chinese propaganda app doubles as new spying tool for authorities, report says](https://www.washingtonpost.com/world/asia_pacific/chinese-app-on-xis-ideology-allows-data-access-to-100-million-users-phones-report-says/2019/10/11/2d53bbae-eb4d-11e9-bafb-da248f8d5734_story.html)*, The Washington Post, 2019-10-12.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200807011214if_/https://www.washingtonpost.com/world/asia_pacific/chinese-app-on-xis-ideology-allows-data-access-to-100-million-users-phones-report-says/2019/10/11/2d53bbae-eb4d-11e9-bafb-da248f8d5734_story.html)）

[^608880]: austinchou0126, 《[Cure53 的对某个 App 的审计报告，大家怎么看？](https://www.v2ex.com/t/608880)》, V2EX, 2019-10-13.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201012124248/https://www.v2ex.com/t/608880)）

[^748635]: uiuiwee, 《[MIUI 的权限使用统计把学 Xi 强国屏蔽了？](https://v2ex.com/t/748635)》, V2EX, 2021-01-26.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20210326235940/https://v2ex.com/t/748635)）

[^logo]: 《[学习强国](https://apps.apple.com/cn/app/id1426355645)》, App Store.（参照 2026-12-27）
