---
title: Windows
description: "微软的桌面操作系统。2014 年起中央国家机关采购电脑排除 Windows 8，2017 年推出 Windows 10 中国政府版；2021 年连通性测试域名在大陆部分地区被劫持；2023 年起向大陆电脑推送电脑管家。"
teaser: "中央国家机关采购时排除 Windows 8，微软后来推出 Windows 10 中国政府版。"
date: "2026-12-31T14:51:54"
search_aliases: [微软电脑管家, Windows 10 中国政府版, 视窗]
dateCreated: "2021-10-08T22:25:51"
banner:
  scene: full-windows
---

## 简介

> [!summary inline end]+ Windows
>
> ![Windows 标志，四个蓝色方块和 Windows 字样](https://media.gledos.science/ggame/company/Microsoft/Windows/logo.svg){ id="fnref:logo" width="220" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Microsoft Windows |
> | --- | --- |
> | 类型 | 操作系统 |
> | 开发者 | [微软](index.md) |
> | 首次发布 | 1985-11-20 |
> | 官网 | [microsoft.com/windows](https://www.microsoft.com/windows/) |
> | 大陆状态 | 2014-01 中央国家机关采购电脑开始排除 Windows 8 |
> | | 2017-05-23 发布中国政府版 |
>
> </div>

Windows 是微软的桌面操作系统，1985年11月20日 首次发布。[^enwin]

## 政府特供版

2014年1月3日～1月6日，中央国家机关政府采购中心连续发出变更公告，把四个涉及个人电脑的采购项目改为不接受 Windows 8 系列。《每日经济新闻》称，此后所有涉及个人电脑的中央采购都注明「Windows8系列除外」。[^nbd]

2014年5月16日，该中心又发出采购通知，写明「所有计算机类产品不允许安装Windows8操作系统」，引起媒体关注。
这份通知对应 30 台电脑，一名参与中央政府采购的企业人士说，它只管通知里列出的产品，不影响所有政府采购。
通知没有说明原因，采购中心的一名负责人对媒体说，主要是因为价格贵、占用资源多，是否涉及安全问题「不便回答」。[^nbd]

2017年5月23日，微软在上海发布 Windows 10 中国政府版。它由企业版改造，可以移除 OneDrive 等功能，管理所有的遥测与更新，并允许中国政府采用自己的加密算法。
负责这个版本的 C&M Information Technologies（CMIT）是微软与国有的中国电子科技集团的合资公司。
最先试用的有海关总署和上海市经济和信息化委员会，[^toms] 除政府机关和国有企业外不对外出售。[^ithometw]

2026年8月，彭博社援引知情人士的话报道，国家安全部要求部分有国家背景的机构卸载 Windows 10 中国政府版。知情人士称原因是数据安全，但没有说明具体担心什么漏洞。
CMIT 原定在 2027年2月 停用这个版本。微软称没有发现影响该产品的安全事件。[^toms]

<span id="active-probe-被劫持"></span>

## 连通性测试域名被劫持

Windows 会检测能不能连接 `www.msftconnecttest.com`，以此判断电脑有没有联网。这项检测叫 Active Probe。[^806309]
2021年10月 左右，Windows 10/11 的这个测试域名在部分大陆地区被劫持。受影响的电脑实际能上网，网络图标却显示「无 Internet, 已连接」，很多依赖检测结果的系统功能也用不了。[^806309]

2021年10月8日，V2EX 用户 mason961125 发帖说，自己前几天就发现了这个问题，域名对应的 IP 被 TCP 劫持，全国各地都访问不了它的 80 端口。
也有人说同一个局域网里有的电脑正常，还有人说 IPv6 的检测不受影响。
回复里有人在 9月30日 就遇到过，也有人说已经困扰了一两个月。
有人怀疑是有人恶作剧，向这个域名发送敏感词，触发 [GFW](../../censorship/技术/GFW.md) 封锁了这个 IP 的 TCP 连接，也有人认为不是劫持，只是换了 IP。[^806309]

10月9日，tempestissimo 转贴微软社区的回复，说问题与 Windows 自身无关，建议联系网络运营商。10月11日，Smallsun1231 转贴微软的答复，说反映这个问题的大陆客户越来越多，后台认为是潜在的服务故障。[^806309]
10月13日，Overfill3641 说检测结果从前一天的全部阻断变成了全部正常，TomChaai 说原来的 IP 似乎仍是坏的，但大陆已改为解析到 Akamai 的服务器。之后仍有人遇到同样的问题。[^806309]

> [!abstract]+ 相关链接
>
> +   晨钟酱Official, 《[【建议收藏】最近频繁出现的Win10/11 网络断连，无网络原因及解决方法](https://archive.is/pqqfy "https://www.bilibili.com/video/BV1v44y1x7zM")》, 哔哩哔哩, 2021-10-12.

## 微软电脑管家

<ruby>微软电脑管家<rt>Microsoft PC Manager</rt></ruby> 是微软中国团队开发的软件，可以清理垃圾文件和内存、管理启动项，也能杀毒，杀毒引擎来自 Microsoft Defender。[^98949][^22456]

2022年1月，微软电脑管家 1.0 内测版发布在小众软件的论坛上。[^29410] 2022年6月，2.0 公开测试版上线。[^22456]

2023年6月1日，蓝点网报道，最近一周接到大量网友反馈，称电脑被装上了微软电脑管家。推送的对象是大陆的 Windows 10/11 用户。
安装包由 [Microsoft Edge](EDGE.md) 浏览器下载，有的电脑没有任何提示就自动安装，有的先弹出窗口，点击「立即开启」后安装。
蓝点网称，系统区域不是中国大陆的用户不会收到推送，并把它称作「国内特供版」。此前，微软还通过系统更新向大陆用户静默安装过 Office Plus 插件。[^98949]

2024年2月13日，小众软件报道，微软电脑管家正式上架微软商店，面向全球用户，当时的版本是 v3.3。[^24541] 之前仅限大陆。[^29410][^98949]

2024年5月17日，微软在 Windows 11 的 22621.3668 和 22631.3668 预览版说明中写道：「This update adds PC Manager to devices in China.」（此更新会为中国的设备添加电脑管家。）[^22621]
5月29日 的可选更新 KB5037853 也有同样的说明。[^kb5037853]

2024年6月5日，V2EX 用户 MajestySolor 称，微软将在 6月11日 用系统更新向所有区域设为中国的 Windows 推送电脑管家。
有人回复说，区域设为香港、澳大利亚或美国的电脑也被装上了，还有人说自己设为香港区的两台电脑好像在 2023 年就被装上了。[^47023]
6月11日 的安全更新 KB5039212 包含了 KB5037853 的改进，说明里没有单独提到电脑管家。[^kb5039212]

## 相关内容

<span id="edge-浏览器"></span>

> [!abstract]+ 相关链接
>
> +   [Microsoft Edge](EDGE.md)
> +   [微软](index.md)

[^logo]: *[File:Windows logo and wordmark - 2021.svg](https://commons.wikimedia.org/wiki/File:Windows_logo_and_wordmark_-_2021.svg)*, Wikimedia Commons.（参照 2026-12-30）

[^enwin]: *[Microsoft Windows](https://en.wikipedia.org/wiki/Microsoft_Windows)*, Wikipedia.（参照 2026-12-30）

[^nbd]: 张斯, 《[“Win8禁令”出炉前两月 政府采购已向国产“加分”](https://www.nbd.com.cn/articles/2014-05-27/837020.html)》, 每日经济新闻, 2014-05-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230091327/https://www.nbd.com.cn/articles/2014-05-27/837020.html)）

[^toms]: Luke James, *[China reportedly orders state agencies to uninstall its government-only edition of Windows 10 — Beijing accelerates planned retirement over data security concerns](https://www.tomshardware.com/software/operating-systems/china-reportedly-orders-state-agencies-to-uninstall-its-government-only-edition-of-windows-10)*, Tom's Hardware, 2026-08-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260930185515/https://www.tomshardware.com/software/operating-systems/china-reportedly-orders-state-agencies-to-uninstall-its-government-only-edition-of-windows-10)）

[^ithometw]: 陳曉莉, 《[微軟推出中國政府版Windows 10，聯想搶先搭載](https://www.ithome.com.tw/news/114430)》, iThome, 2017-05-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230091340/https://www.ithome.com.tw/news/114430)）

[^806309]: mason961125, 《[Windows 用来检测网络连通性的 IP 似乎被劫持了](https://www.v2ex.com/t/806309)》, V2EX, 2021-10-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211008141151/https://v2ex.com/t/806309)）附言：存档只到 2021年10月8日，之后的回复见原网页。

[^98949]: 山外的鸭子哥, 《[微软通过Microsoft Edge批量向中国用户推送微软电脑管家(特供版)](https://www.landiannews.com/archives/98949.html)》, 蓝点网, 2023-06-01.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240520121553/https://www.landiannews.com/archives/98949.html)）

[^22456]: 青小蛙, 《[微软电脑管家 v.2.0：公开测试版](https://www.appinn.com/ms-guanjia-2/)》, 小众软件, 2022-06-20.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231211222456/https://www.appinn.com/ms-guanjia-2/)）

[^29410]: WEIWEI98, 《[【微软】微软电脑管家v.1.0内测，欢迎小众小伙伴们反馈和建议](https://meta.appinn.net/t/topic/29410)》, 小众软件官方论坛, 2022-01-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240316091941/https://meta.appinn.net/t/topic/29410)）

[^24541]: 青小蛙, 《[微软电脑管家 上架 微软商店，为全球用户提供服务｜适合新手用户](https://www.appinn.com/microsoft-pc-manager-on-the-microsoft-store/)》, 小众软件, 2024-02-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240308024541/https://www.appinn.com/microsoft-pc-manager-on-the-microsoft-store/)）

[^22621]: Windows Insider Program Team, *[Releasing Windows 11 Builds 22621.3668 and 22631.3668 to the Release Preview Channel](https://blogs.windows.com/windows-insider/2024/05/17/releasing-windows-11-builds-22621-3668-and-22631-3668-to-the-release-preview-channel/)*, Windows Insider Blog, 2024-05-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240531104819/https://blogs.windows.com/windows-insider/2024/05/17/releasing-windows-11-builds-22621-3668-and-22631-3668-to-the-release-preview-channel/)）

[^kb5037853]: *[May 29, 2024—KB5037853 (OS Builds 22621.3672 and 22631.3672) Preview](https://support.microsoft.com/help/5037853)*, Microsoft Support.（参照 2026-12-30）

[^47023]: MajestySolor, 《[微软将在 11 号对所有区域为中国的 windows 系统推送 windows 管家🐶](https://www.v2ex.com/t/1047023)》, V2EX, 2024-06-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240606004746/https://v2ex.com/t/1047023)）

[^kb5039212]: *[June 11, 2024—KB5039212 (OS Builds 22621.3737 and 22631.3737)](https://support.microsoft.com/help/5039212)*, Microsoft Support.（参照 2026-12-30）
