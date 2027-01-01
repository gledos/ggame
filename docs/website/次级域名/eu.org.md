---
title: eu.org
description: "eu.org 免费提供子域名，与欧盟无关。2015年12月 起，子域名的 HTTP 连接在大陆被封锁。2024年3月27日，HTTPS 连接被阻断，HTTP 则能访问，4 月有多名用户说已解封。2026年12月，各子域名检测结果不一。"
date: "2026-12-30T18:44:03"
dateCreated: "2022-01-29T21:51:34"
banner:
  scene: full-eu-org
---

## 简介

> [!summary inline end]+ eu.org
>
> <div markdown=1 class="infobox">
>
> | 名称 | eu.org |
> | --- | --- |
> | 类型 | 免费子域名注册服务 |
> | 网址 | <https://nic.eu.org/> |
> | 上线时间 | 1996 |
> | 状态 | 在线 |
> | GFW 状态 | `https://eu.org`<br>[](https://en.greatfire.org/https/eu.org "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked<br>`http://eu.org`<br>[](https://en.greatfire.org/http/eu.org "GreatFire，2026-12-30 查询"){.gfw-partial} intermittent |
>
> </div>

`eu.org` 从 1996 年起免费提供子域名，主要目标是服务付不起部分注册机构费用的用户和非营利组织。
它虽然与欧盟无关，[^nic] 但也有一些知名度。Telegram 频道「VPS信号旗播报」说，它的子域名能通过 Cloudflare 的验证，一直受到许多人青睐。[^xh545]

## 2015 年起封锁 HTTP 连接

<span id="被封锁"></span>

2015年12月 月初 左右，`*.eu.org` 的 HTTP 连接被 [GFW](../../censorship/技术/GFW.md) 封锁，需要启用 HSTS，强制使用 HTTPS 才能连接。[^22795][^52009]

12月2日，使用 `eu.org` 子域名的博客 Logger 写道，根域名 `eu.org` 最近被墙，所有子域名都受到牵连，博客因此开启了 HSTS。
12月4日，博主补充说，`eu.org` 本身可以访问，任意子域名的连接都会被重置，GFW 匹配的是 HTTP 请求里的 `.eu.org`。[^52009]

2018年12月31日，V2EX 用户 podel 说，自己的 `eu.org` 子域名解析到香港的服务器，用域名访问后，服务器的 80 端口就会有一段时间无法连接。
有人回复说，`eu.org` 早就被关键字过滤，使用海外服务器只能走 HTTPS。[^22795]

直到 2022年5月，这种封锁仍在持续。

<!--
第一次是：2022年1月

现在（2024-03-29）看不懂之前留下的注释了……
-->

## 2024 年阻断 HTTPS 连接

<span id="封锁变化"></span>

在 2024 年以前，已有中国移动的用户说无法连接 `eu.org`。2022年11月19日，GitHub 用户 rkygogo 在翻墙工具 Xray-core 的讨论里说，
`eu.org` 被中国移动封锁，Xray 的 WebSocket 和 TCP 都无法连接，Naive 和 hy 不受影响。[^x1351]
2023年12月11日，用户 zhaohongxuan 在 Xray-core 的另一则讨论里回复说，上海移动无法访问 `eu.org` 域名，应该是被 [SNI](../../anti-censorship/域前置.md) 阻断。[^x2707]

2024年3月27日，`eu.org` 的封锁产生了变化。「VPS信号旗播报」援引论坛的消息说，大陆用户无法用 HTTPS 访问 `eu.org` 的子域名，
改用 HTTP 则访问畅通。[^xh545] 移动因为墙中墙，仍然无法直连。HTTP 连接的解封时间未知。

3月28日，V2EX 用户 snoopygao 说，自己用于 V2Ray 的 `eu.org` 域名从前一天开始无法使用 TLS，关闭后正常。
回复里有人说，这是 SNI 阻断，也有人说在河南联通的网络下确定无法访问。[^27631]

4月5日，GitHub 用户 xtexx 在讨论翻墙技术的 net4people 上说，中国电信和中国移动的网络都能确认这次封锁。
没有发现 DNS 污染，HTTP 的 80 端口也没有被封锁，但尝试在 443 端口建立 TLS 连接后，连接会被重置，之后几分钟内发往该端口的数据包都会被丢弃。
其他端口没有测试。4月13日，xtexx 贴出测试步骤，认为封锁看来针对的是 SNI。
4月16日，用户 7c 说，刚测试过，看来根域名 `eu.org` 没有被封，被封的是它的子域名。[^n4p]

4月18日，V2EX 有人提到 `eu.org` 的 SNI 也已解封，次日另一名用户确认。[^v2jf]
4月19日，net4people 上有人听说封锁已经解除，请别人确认。7c 当天回复说看来如此，试的是 nl 和 cy 两个子域名，xtexx 在 4月20日 也这样说。[^n4p]

2026年12月，GreatFire 测试过的 `eu.org` 网址结果不一，有的被封锁，有的时通时断，有的可以访问。[^gf]

[^nic]: *[EU.org: free domain names since 1996](https://nic.eu.org/)*, EU.org.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20161023142220/https://nic.eu.org/)）

[^52009]: cecil, 《[恭喜域名被墙了](https://blog.sereres.eu.org/misc/恭喜域名被墙了)》, Logger, 2015-12-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220129152009/https://blog.sereres.eu.org/misc/恭喜域名被墙了)）

[^22795]: podel, 《[发现一种新的干扰方式?](https://www.v2ex.com/t/522795)》, V2EX, 2018-12-31.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20190415090542/https://www.v2ex.com/t/522795)）

[^x1351]: rkygogo, 《[eu.org被移动封杀！是否有解？](https://github.com/XTLS/Xray-core/issues/1351)》, GitHub／XTLS/Xray-core, 2022-11-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250530100322/https://github.com/XTLS/Xray-core/issues/1351)）

[^x2707]: lelegaga, 《[最近一些观察，目前在自己VPS搭建了两个协议分别是 vless+vison+tls和vless+vision+reality](https://github.com/XTLS/Xray-core/issues/2707)》, GitHub／XTLS/Xray-core, 2023-11-09.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230073904/https://github.com/XTLS/Xray-core/issues/2707)）

[^xh545]: VPS信号旗播报, 《[免费域名eu.org的TLS连接被阻断](https://t.me/vps_xhq/545)》, Telegram, 2024-03-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240329005923/https://t.me/s/vps_xhq/545)）

[^27631]: snoopygao, 《[eu.org 套 CF 不行了啊？](https://www.v2ex.com/t/1027631 "需登录 V2EX 查看"){.login-required}》, V2EX, 2024-03-28.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/220)）

[^n4p]: xtexx, *[EU.ORG got blocked by GFW recently](https://github.com/net4people/bbs/issues/350)*, GitHub／net4people/bbs, 2024-04-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261126092056/https://github.com/net4people/bbs/issues/350)）

[^v2jf]: AlphaTauriHonda, 《[Cloudflare 测速的 SNI 解封了 https://speed.cloudflare.com](https://www.v2ex.com/t/1033577)》, V2EX, 2024-04-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240523193342/https://www.v2ex.com/t/1033577)）

[^gf]: *[Is https://eu.org blocked in mainland China?](https://en.greatfire.org/https/eu.org)*, GreatFire.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230074129/https://en.greatfire.org/https/eu.org)）
