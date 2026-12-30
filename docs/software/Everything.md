---
title: Everything
description: "Windows 文件搜索工具。2022年9月，有大陆用户更新时下载到木马 WinDealer，绿盟科技认为是黑客组织 LuoYu 劫持了未加密的更新请求，这篇分析文章随后被删除。"
date: "2026-12-30T13:24:43"
tags:
- 微信公众号
dateCreated: "2022-09-18T14:22:42"
banner:
  scene: full-everything
---

## 简介

> [!summary inline end]+ Everything
>
> ![Everything 的窗口，在搜索框输入路径后列出符合条件的 exe 文件](https://media.gledos.science/ggame/software/Everything/window.jxl){ id="fnref:logo" width="282" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Everything |
> | --- | --- |
> | 开发者 | voidtools（David Carpenter）[^878475] |
> | 平台 | :material-microsoft-windows: Microsoft Windows |
> | 首次发布 | 2005-03-07[^vth] |
> | 类型 | 文件搜索工具 |
> | 官网 | <https://www.voidtools.com/> |
> | GFW 状态 | [](https://en.greatfire.org/https/www.voidtools.com "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked |
>
> </div>

Everything 是 Windows 上的文件搜索工具，输入文件名就能立即列出硬盘中符合的文件。[^about]

## 更新被劫持

2022年9月7日，广东湛江的联通用户 KomeijiSatori 在 V2EX 发帖说，Everything 的更新服务疑似被劫持。
当时软件用不加密的 HTTP 检查更新，更新信息里的版本号被改高，让软件以为有新版本。用不加密的网址 `http://www.voidtools.com/downloads` 打开官网的下载页，则有一定概率直接收到一个 EXE 文件。[^878475][^vtf]

发帖人观察到，这个文件运行之后会：[^878475]

+   扫描硬盘
+   访问注册表
+   快速创建和删除大量临时文件
+   与 `116.251.65.100:4226` 进行 UDP 通讯，发送的包内容全为 `0x00`，但长度不固定

KomeijiSatori 查过 DNS 的结果，没有发现问题，觉得可能是运营商劫持。
同在湛江联通的另一名用户和一名四川移动用户都没有遇到劫持。[^878475]

9月8日，开发者在官方论坛确认，中间人攻击会让 Everything 报告有新版本，用户可能因此下载到恶意软件。据开发者了解，这种情况似乎只出现在被劫持的网络，大多在大陆。
开发者起初说，较新的英文版用加密连接打开下载页，不受影响，后来改为 1.4.1.1019 和更早的版本用的都是不加密的连接。[^vtf]
同一天发布的 1.4.1.1020 版改用加密连接打开下载页，10月3日 发布的 1.4.1.1021 版改用加密连接检查更新。[^vth]

## WinDealer 木马

9月8日，V2EX 用户 dasdcasd 比对样本后指出，这个文件与木马 WinDealer 的旧样本极为相似。[^878475]
9月14日，绿盟科技 CERT 发表分析文章说，9月8日 监测到有用户更新 Everything 时下载到一个被篡改的 EXE 文件，更新服务似乎被劫持。文章断定样本是 WinDealer 的变种，编译于 2022年7月4日，能收集进程、网络、磁盘和已安装的软件等信息，还能远程控制电脑。[^b2irp]

绿盟科技认为，Everything 更新时使用 HTTP 请求，攻击者因此可以用「旁观者攻击」劫持更新请求，返回 WinDealer 木马。
WinDealer 是木马的名称，使用它的是黑客组织 LuoYu（蠃鱼），绿盟科技称之为「中国的APT组织」。[^b2irp][^itw]

卡巴斯基在 2022年6月2日 的报告中说，LuoYu 从 2008 年开始活动，目标绝大多数在大陆，包括外国的外交机构、学术界人士，以及国防、物流和电信公司。[^sl][^itw]
这份报告早于 Everything 事件，举出的例子是 qgametool.exe，它从视频软件 PPTV 的网址下载更新，偶尔会收到 WinDealer。[^sl][^itw]

两份分析都说，LuoYu 使用旁观者攻击：
攻击者监听网络流量，抢在真正的服务器之前回应，把软件更新换成木马。[^b2irp][^sl]
绿盟科技说，它与中间人攻击不同，后者要能拦截并修改流量。[^b2irp]
攻击者怎样做到这一点，只有推测：

+   绿盟科技：可能「可以捕获并控制用户DNS请求，或者具备ISP级别的黑客工具，从而监控人们的网络流量」。[^b2irp]
+   卡巴斯基：可能入侵了中国电信网络（AS4134）内部或通往它的路由器，可能使用了外界不知道的信号情报手段，甚至可能以合法或欺骗的方式，取得了运营商一级执法工具的权限，再滥用它们发动攻击。[^sl]

## 分析文章被删除

相关讨论似乎受到了限制，绿盟科技的文章发表后也很快被删除。
9月16日 清晨，有人在 V2EX 贴出文章的链接，当天下午，KomeijiSatori 回复说「被删了」。[^878475]

[^logo]: *[voidtools](https://www.voidtools.com/)*.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261223082059/https://www.voidtools.com/)）

[^vth]: *[Changes.txt](https://www.voidtools.com/Changes.txt)*, voidtools.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261222193305/http://www.voidtools.com/Changes.txt)）

[^about]: *[Everything](https://www.voidtools.com/support/everything/)*, voidtools.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261218053459/https://www.voidtools.com/support/everything/)）

[^878475]: KomeijiSatori, 《[Everything 更新服务疑被劫持](https://www.v2ex.com/t/878475)》, V2EX, 2022-09-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220917045453/https://www.v2ex.com/t/878475)）附言：[9月8日 的快照](https://web.archive.org/web/20220908114128/https://v2ex.com/t/878475) 里还没有 9月16日 的回复。

[^vtf]: void, *[Everything update service suspected of being hijacked](https://www.voidtools.com/forum/viewtopic.php?t=11996)*, voidtools forum, 2022-09-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230050011/https://www.voidtools.com/forum/viewtopic.php?t=11996)）附言：开发者后来改过这个帖子，[9月8日 的快照](https://web.archive.org/web/20220908064848/https://www.voidtools.com/forum/viewtopic.php?t=11996) 是修改前的内容。

[^b2irp]: NS-CERT, 《[【安全事件】针对Everything更新劫持的APT攻击事件解析](https://mp.weixin.qq.com/s/30xXiia0USjyWeFv9Dvxmg)》, 微信公众号/绿盟科技CERT, 2022-09-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220914144648/https://mp.weixin.qq.com/s/30xXiia0USjyWeFv9Dvxmg), [Archive Today](https://archive.today/2022.09.14-145219/https://mp.weixin.qq.com/s/30xXiia0USjyWeFv9Dvxmg "https://archive.ph/b2irp")）附言：通告编号 NS-2022-0026。

[^sl]: GReAT, *[WinDealer dealing on the side](https://securelist.com/windealer-dealing-on-the-side/105946/)*, Securelist, 2022-06-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220602100321/https://securelist.com/windealer-dealing-on-the-side/105946/)）

[^itw]: 羅正漢, 《[中國駭客組織散布WinDealer惡意軟體有新手法，已具旁觀者攻擊手法能力](https://www.ithome.com.tw/news/151348)》, iThome, 2022-06-09.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230054453/https://www.ithome.com.tw/news/151348)）
