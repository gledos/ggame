---
title: 群晖
description: "台湾的知名 NAS 品牌。大陆先后下架 VPN Server 和 Synology Chat 套件（附群晖对 Chat 下架的回复），2020 年起大陆账号要绑定手机号。2022 年有用户发现，动态域名 myds.me 被广东电信污染到 127.0.0.1。"
date: "2026-12-31T15:37:01"
search_aliases: [Synology, 群暉, 群晖NAS, QuickConnect, myds.me]
tags:
- proxy
dateCreated: "2021-07-14T21:58:17"
banner:
  scene: full-synology
---

## 简介

> [!summary inline end]+ 群晖
>
> ![群晖标志，字样 Synology](https://media.gledos.science/ggame/company/Synology/logo.svg#only-light){ width="180" data-footnote="logo" }
> ![群晖标志，字样 Synology](https://media.gledos.science/ggame/company/Synology/logo-white.svg#only-dark){ width="180" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | 群晖<br>Synology<br>群暉科技 |
> | --- | --- |
> | 类型 | 网络存储设备公司 |
> | 成立时间 | 2000-01 |
> | 总部 | 台湾新北市板桥区 |
> | 创始人 | 翁英晖、廖群 |
> | 业务 | 网络存储设备（NAS） |
> | 官网 | [synology.com](https://www.synology.com/) |
>
> </div>

群晖（Synology）是台湾的网络存储设备公司，以 NAS 闻名，总部在新北市板桥区。2000年1月 由翁英晖和廖群创立，两人之前都在台湾微软工作。[^com][^wiki]
NAS 是放在家里或公司、通过网络存取文件的服务器。群晖的 NAS 运行自家的 DSM 系统，功能靠「套件」扩充，用户可以在系统的套件中心搜索安装。[^wiki][^vpn]

## <span id="在大陆下架-vpn-server-程序包"></span>在大陆下架 VPN Server 套件

VPN Server 能把 NAS 变成 VPN 服务器，供用户从外面连回家里或公司的内网。[^vpn]

最迟在 2020年10月，这个套件在大陆下架，无法在页面里直接搜索安装。
2020年10月15日，V2EX 用户 monkey110 说，国区账户「vpn server 套件下架了搜索不到了 不过浏览器进全球站下载离线套件可以正常安装使用」。[^714998]
大陆用户此后要自己下载套件，手动安装和更新。
2021年6月30日，用户 leoe 说自己问过群晖的售后，「由于不可抗的原因，国区下架了」，售后也不会告诉用户可以去国外官网下载。[^786442]

2023年6月1日，博主老梁写道，群晖的大陆网站没有 VPN Server 这类套件，国际网站也要把网页切换成中文以外的语言才能下载，再在套件中心手动安装。[^laoliang]

## <span id="在大陆下架-synology-chat-程序包"></span>在大陆下架 Synology Chat 套件

Synology Chat 是在 NAS 上搭建聊天服务的套件。[^chat]

2021年3月29日，贴吧用户 moffemoffe 说，大陆官网下载不到 Chat 的桌面版，手机应用商店里也找不到，只剩套件中心还有。4月4日，有人跟帖说「确实连套件里都没有了」。[^7279904426]

2021年6月1日，V2EX 用户 iiiooiii 说，VPN 与 Chat 套件在大陆「都被和谐掉了，只能去英文版页面下载，手动安装了」。[^780659]
2021年6月29日，DSM 7.0 正式版发布。V2EX 用户 dianqk 说，升级时有提示，Chat 在大陆不可用了，不过当时还可以从群晖的下载网址直接下载。[^786442]
用户发现，在大陆不能直接安装使用 Synology Chat 了，要自己下载套件，手动安装和更新。
bbyan2006 跟帖说，那个链接里的 Chat 装不上，要去官网另找新版。[^786442]

2021年7月1日，什么值得买用户「遛狗a」贴出群晖技术支持的邮件。这名用户问，新版 DSM 为什么取消了 Chat，对方说下架从 2021年3月11日 开始：[^az3o8gd0]

> [!quote]+ 群晖技术支持的邮件回复[^az3o8gd0]
>
> 十分抱歉，为符合国内使用环境及市场考量，自 2021 年 3 月 11 日起，Chat 相关套件与移动端应用程序及客户端将从各平台下架。
>
> 对于已安装的套件仍可继续使用，但将不再提供更新。

到 2026 年底，群晖的大陆官网没有 VPN Server 和 Synology Chat 的介绍页，打开网址会转到套件列表或 DSM 首页；台湾官网两个都有。[^cnpkg][^vpn][^chat]

## 大陆账号要绑定手机号

2020年10月14日，V2EX 用户 guidozeng 收到群晖的邮件，要求国区账号验证手机号。[^714998]
11月19日，用户 mgbaozi 贴出群晖发给外区账号的英文邮件：收件人在大陆用过 QuickConnect，如果想在大陆继续使用，须在 2021年1月1日 之前把账号的所在地改为「China」，并绑定手机号，否则不能在大陆使用群晖的网络服务。[^722712]
QuickConnect 是群晖的远程访问服务，不用公网 IP 也能从外面连上 NAS。

群晖的帮助页面把依据写作《网络安全法》：账号或设备在大陆的用户，必须把手机号绑定到群晖账号，才能使用 QuickConnect 等网络服务，否则服务可能暂停。[^bind]
住在大陆以外的用户，只有用 QuickConnect 访问位于大陆的设备时，才需要验证手机号。可以把账号的所在地改成「China」，验证后账号和授权资料改存到 `account.synology.cn`，不能撤销；也可以在 `account.synology.cn` 另建一个账号，但交易记录会清除，买过的授权不能转过去。[^out]

## <span id="动态域名被污染"></span>广东电信把动态域名解析到 127.0.0.1

`myds.me` 和 `synology.me` 是群晖提供的动态域名（DDNS），用户可以用域名从外面访问自己的 NAS，不必记住 IP 地址。[^ddns][^903115]

2022年12月17日，V2EX 用户 kttde 发现，群晖的动态域名 `myds.me` 被当地的 DNS 污染到了 `127.0.0.1`，帖子标题是「广东电信 dns 污染群晖动态域名」：电信的 DNS 服务器 `202.96.134.33` 和 `202.96.128.86` 把所有 `myds.me` 域名都解析到 `127.0.0.1`。[^903115]
`127.0.0.1` 指用户自己的设备，解析成这个地址就连不上 NAS。
跟帖里有人说「7 月份就这样了」；JoeoooLAI 说，半年前就发现 `synology.me` 也是这样，「目测只有广东电信有这个问题」。成都移动的用户说正常。[^903115]
用户 zlowly 认为，解析结果在传输途中被替换才算「污染」，这件事严格来说不是，可以换用别的权威 DNS。也有人说，DNS 查询不加密，换了服务器同样能被篡改。[^903115]
2024年2月，用户 ChenSino 仍在 `202.96.128.86` 上遇到同样的问题，kttde 说自己最后换了 DNS。[^903115]

2026年4月23日，深圳电信被发现把另一家 NAS 厂商威联通的动态域名 `myqnapcloud.com` 也解析到 `127.0.0.1`，用户 hyseiya 跟帖说，广东电信「也一样把群晖的域名解析到 127.0.0.1」。[^1207866]
jjxtrotter 说广州电信也是这样，发帖人 cloudsong 后来说，全国只有深圳和广州两地的电信这么做。[^1207866]
cloudsong 说这是「为了防上传过量」。跟帖里有人认为是公安下达了反诈指令，包括 cloudsong 在内的几人不同意，认为是电信自己做的。[^1207866]

[^com]: 《[關於我們](https://www.synology.com/zh-tw/company)》, Synology 群暉科技.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261210012255/https://www.synology.com/zh-tw/company)）

[^wiki]: 《[群晖科技](https://zh.wikipedia.org/wiki/群暉科技)》, 维基百科.（参照 2026-12-30）

[^vpn]: 《[VPN Server](https://www.synology.com/zh-tw/dsm/packages/VPNCenter)》, Synology 群暉科技.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240527210356/https://www.synology.com/zh-tw/dsm/packages/VPNCenter)）

[^714998]: guidozeng, 《[今天收到群晖的邮件，关于国区群晖账号的验证（手机号）。](https://www.v2ex.com/t/714998)》, V2EX, 2020-10-14.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/98)）

[^786442]: dianqk, 《[群晖 DSM7.0 正式发布了](https://www.v2ex.com/t/786442)》, V2EX, 2021-06-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210714132419/https://www.v2ex.com/t/786442)）

[^laoliang]: 老梁, 《[群晖(Synology)VPN Server套件下载方法](https://www.laoliang.net/jsjh/technology/17707.html)》, 老梁`s Blog, 2023-06-01.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230085557/https://www.laoliang.net/jsjh/technology/17707.html)）

[^chat]: 《[Synology Chat Server](https://www.synology.com/zh-tw/dsm/packages/Chat)》, Synology 群暉科技.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230105048/https://www.synology.com/zh-tw/dsm/packages/Chat)）

[^7279904426]: moffemoffe, 《[chat下架了吗？【群晖吧】](https://tieba.baidu.com/p/7279904426)》, 百度贴吧, 2021-03-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210714140652/https://tieba.baidu.com/p/7279904426)）

[^780659]: iCong, 《[群晖 DSM 7.0 正式版要来了](https://www.v2ex.com/t/780659)》, V2EX, 2021-06-01.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/51)）

[^az3o8gd0]: 吉呈吉佑, 《[NAS 篇四：群晖 D(大)S(色)M(魔) 7.0 正式版发布了，它还带来了一款密码管理套件。](https://post.smzdm.com/p/az3o8gd0/)》, 什么值得买, 2021-06-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210714140646/https://post.smzdm.com/p/az3o8gd0/)）邮件见评论。

[^cnpkg]: 《[套件](https://www.synology.cn/zh-cn/dsm/packages)》, 群晖科技 Synology.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230105213/https://www.synology.cn/zh-cn/dsm/packages)）VPN Server、Chat 的套件页网址都转到这一页，`/dsm/feature/chat` 转到 DSM 首页。

[^722712]: walkbox, 《[群晖要求 21 年一月前注册手机号，是不是账号信息的所在位置改成国外就可以规避，不用填手机号了？](https://www.v2ex.com/t/722712)》, V2EX, 2020-11-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220123233631/https://www.v2ex.com/t/722712)）

[^bind]: 《[Synology 帳戶手機驗證的常見問題](https://kb.synology.com/zh-tw/DSM/tutorial/bind_phone_number_to_Synology_Account)》, Synology 知識中心, 2025-09-29.（参照 2026-12-30）

[^out]: *[I live outside of China. Do I need to verify my phone number for my Synology Account?](https://kb.synology.com/en-global/DSM/tutorial/phone_verification_outside_of_China)*, Synology Knowledge Center, 2025-09-29.（参照 2026-12-30）

[^ddns]: 《[DDNS | DSM](https://kb.synology.com/zh-tw/DSM/help/DSM/AdminCenter/connection_ddns)》, Synology 知識中心.（参照 2026-12-30）

[^903115]: kttde, 《[广东电信 dns 污染群晖动态域名 myds.me](https://www.v2ex.com/t/903115)》, V2EX, 2022-12-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20221217152154/https://www.v2ex.com/t/903115)）

[^1207866]: cloudsong, 《[深圳电信，把 myqnapcloud.com 解析到 127.0.0.1](https://www.v2ex.com/t/1207866)》, V2EX, 2026-04-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260722142321/https://www.v2ex.com/t/1207866)）

[^logo]: [Synology Logo.svg](https://commons.wikimedia.org/wiki/File:Synology_Logo.svg), Wikimedia Commons.（参照 2026-12-30）
