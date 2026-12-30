---
title: AdGuard
description: "AdGuard 是一系列广告拦截软件。Android 版在 2014年11月 上线两周后被 Google Play 下架，2023年1月，官方宣布 VPN 和 DNS 两项服务的官网被封锁。"
date: "2026-12-30T12:49:52"
tags:
- gfw
- dns
dateCreated: "2023-01-15T16:32:44"
banner:
  scene: full-adguard
---

## 简介

> [!summary inline end]+ AdGuard
>
> ![AdGuard 标志，绿色盾牌上有白色的对勾](https://media.gledos.science/ggame/ShareX/software_AdGuard_logo.svg){ width="80" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | AdGuard |
> | --- | --- |
> | 开发者 | AdGuard |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux<br>:material-android: Android<br>:material-apple-ios: iOS |
> | 类型 | 广告拦截软件 |
> | 官网 | <https://adguard.com/> |
> | GFW 状态 | 官网 [](https://en.greatfire.org/https/adguard.com "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked<br>VPN 官网 [](https://en.greatfire.org/https/adguard-vpn.com "GreatFire，2026-12-30 查询"){.gfw-blocked} blocked<br>DNS 官网 [](https://en.greatfire.org/https/adguard-dns.io "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked |
>
> </div>

AdGuard 是一系列拦截广告的软件，有浏览器扩展，也有 Windows、macOS、Linux、Android 和 iOS 的应用程序。
同一系列还有 AdGuard VPN 和 AdGuard DNS。[^ag14]
AdGuard Home 则装在 NAS、路由器等设备上，拦截家中所有设备的广告。[^home]

## 从 Google Play 下架

2013年3月13日，Google 从 Google Play 下架了多款广告拦截软件，理由是违反开发者分发协议的第 4.4 条。这一条禁止软件干扰第三方的设备、网络和服务。
2014年11月25日，Android 版的 AdGuard 也因同一条款被下架，当时距离正式上线只有两周。[^ag14][^mag]

此后，AdGuard 主要在官网提供 Android 版。2016年7月，它在 Google Play 上架了功能有限的 AdGuard Content Blocker，只能拦截 Yandex 和三星两款浏览器中的广告。[^ag14]

## 域名被封锁

AdGuard 的 VPN 和 DNS 两项服务的官网被 [GFW](../censorship/技术/GFW.md) 封锁，域名分别是 adguard-vpn.com 和 adguard-dns.io。
2023年1月11日，AdGuard 在 Twitter 宣布了这件事：

> [!quote]+ AdGuard 的推文[^27585]
>
> And while we can't say we're surprised to see the Chinese government take down the AdGuard VPN website, it's beyond us why the AdGuard DNS website was banned too.
>
> <hr>
>
> 中国政府封掉 AdGuard VPN 的网站，我们不能说感到意外，但我们不明白，为什么 AdGuard DNS 的网站也被禁了。

GreatFire 的记录比推文更早：从 2020年7月1日 起，大陆访问 adguard-vpn.com 就受到干扰。2026年10月 的检测结果仍是被封锁。[^vpn]
adguard-dns.io 最近一次检测在 2026年6月，当时可以访问。同一域名不加密的 HTTP 网址则时通时断。[^dns]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Firefox](Firefox.md#限制去广告的扩展)：2022 年起，大陆 IP 无法打开 AdGuard AdBlocker 等去广告扩展的页面。
> +   *[AdGuard](https://en.wikipedia.org/wiki/AdGuard)*, Wikipedia.

[^ag14]: Ekaterina Kachalova, *[Why is AdGuard not on Google Play?](https://adguard.com/en/blog/google-removes-adguard-android-app-google-play.html)*, AdGuard Blog, 2023-08-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230045453/https://adguard.com/en/blog/adguard-google-play-removal.html)）

[^home]: *[GitHub - AdguardTeam/AdGuardHome: Network-wide ads & trackers blocking DNS server](https://github.com/AdguardTeam/AdGuardHome)*, GitHub.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261228120106/https://github.com/AdguardTeam/AdGuardHome)）

[^mag]: Daria Magdik, *[Google Removes Adguard App From Google Play](https://adguard.com/en/blog/google-removes-adguard-android-app-google-play.html)*, AdGuard Blog, 2014-11-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20200501183519/https://adguard.com/en/blog/google-removes-adguard-android-app-google-play.html)）附言：同一网址在 2023 年换成了另一篇文章。

[^27585]: AdGuard, *[🚫Both http://adguard-vpn.com and http://adguard-dns.io were blocked in 🇨🇳 China.](https://twitter.com/AdGuard/status/1612874213781827585)*, Twitter, 2023-01-11.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230111092401/https://twitter.com/AdGuard/status/1612874213781827585)）

[^vpn]: *[Is https://adguard-vpn.com blocked in mainland China?](https://en.greatfire.org/https/adguard-vpn.com)*, GreatFire, 2026-10-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230045431/https://en.greatfire.org/https/adguard-vpn.com)）

[^dns]: *[Is https://adguard-dns.io blocked in mainland China?](https://en.greatfire.org/https/adguard-dns.io)*, GreatFire, 2026-06-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230045512/https://en.greatfire.org/https/adguard-dns.io)）
