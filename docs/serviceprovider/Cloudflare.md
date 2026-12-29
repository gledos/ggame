---
title: Cloudflare
description: "美国 CDN 和域名解析服务商，先后与百度、京东云合作进入大陆。官网域名曾在四川被劫持，Pages、Workers、测速网站和 WARP 相继被封锁，还有人用「假墙」手法让防火长城封锁它的 IP 地址。"
date: "2026-12-26T19:32:09"
icon: simple/cloudflare
search_aliases: [CF, WARP, 假墙, 伪墙, 烈马团队, pages.dev, workers.dev]
dateCreated: "2022-05-09T16:16:56"
banner:
  scene: cloudflare
  width: 41
  shadow: false
  aliases: [CF]
---

## 简介

> [!summary inline end]+ Cloudflare
>
> ![Cloudflare 标志](https://media.gledos.science/ggame/serviceprovider/Cloudflare/logo.svg#only-light){ width="200" data-footnote="logo" }
> ![Cloudflare 标志](https://media.gledos.science/ggame/serviceprovider/Cloudflare/logo-white.svg#only-dark){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Cloudflare |
> | --- | --- |
> | 类型 | CDN、域名解析、网络安全 |
> | 国家 | 美国 |
> | 推出时间 | 2010 |
> | 大陆合作 | 2015-09[^cfcn] 宣布与百度合作 |
> |        | B(2020-04-28)->[^cfjd] 宣布与京东云合作 |
> | 网址 | [cloudflare.com](https://www.cloudflare.com/) |
>
> </div>

Cloudflare 是美国的网络服务公司，为网站提供基于反向代理的 CDN、分布式域名解析和 DDoS 防护等服务。[^02205][^cfjd]
2019 年，使用它的网站和服务超过 1900 万个，[^cf8] 所以它的域名或 IP 地址在大陆被封锁时，许多无关的网站也会受影响。

## 在大陆的合作

2015年9月，Cloudflare 宣布与百度合作进入大陆，启用 17 个数据中心。[^cfcn]
公告说，要用大陆的节点，网站必须有 ICP 许可。Cloudflare 认为自己不应该充当审查者，但会遵守当地法律：不能在大陆提供的内容，仍从大陆以外的节点提供。[^cfcn]

2020年4月28日，Cloudflare 宣布与京东云合作，计划在大陆增加 150 个数据中心，大陆境内的服务由京东云运营。[^cfjd]

## 网络中立性

Cloudflare 长期主张对客户的内容保持中立，过去大部分情况下，都没有停止为暴力和纳粹网站提供服务，不过也有例外：2017 年，它停止为新纳粹网站 Daily Stormer 提供服务。[^02205]

2019年8月，美国埃尔帕索发生枪击案，凶手疑似事先在匿名论坛 8chan 上发表了宣言，Cloudflare 随后停止了 8chan 的服务。公告提到，新西兰基督城的枪击案之前，8chan 上也发生过几乎一样的事。[^cf8][^02205]
就在前一天，首席执行官马修·普林斯还说，不应该因为内容停止服务。[^02205]

## 加密 SNI

见《[域前置〈将 SNI 加密〉](/anti-censorship/域前置.md#将-sni-加密)》。

## 四川劫持官网域名

2021年8月7日，有四川电信用户发现，运营商的默认 DNS 把 `cloudflare.com` 及其子域名解析到 `127.0.0.1`，也就是用户自己的电脑，官网因此打不开。[^794189]
2022年4月10日，又有人检测到四川的三大运营商都是这样。[^999020] 劫持持续了多久未知。

除了主页，管理面板 `dash.cloudflare.com` 和 API 的域名 `api.cloudflare.com` 也遭受了劫持。
到 2022年5月5日，成都、四川其他城市和重庆的移动、电信用户遇到这个问题已有约 7 个月。[^381238]

## Pages 与 Workers 被封锁

Pages 和 Workers 是 Cloudflare 的网页托管和程序运行服务，用户可以使用它分配的子域名。2022年5月8日 与 9日，Pages 与 Workers 分别被封锁，主要的阻断方式包括连接重置和 DNS 污染等，
受影响的域名是 `*.pages.dev`[^3574] 和 `*.workers.dev`。[^3576][^1013938]

## 部分地区屏蔽 IP

2022年11月20日，部分地区的移动和联通网络屏蔽了 Cloudflare 的香港 IP 或者全部 IP。一名移动宽带用户发现，移动屏蔽了 Cloudflare 通往香港的 IP 地址：能 ping 通，但 TCP 数据包全部被丢弃，使用这些地址的网站都打不开。[^896616]
回复里有联通用户说，当地从 4 月起就断断续续屏蔽 Cloudflare 的全部 IP；也有人说自己那里没有完全阻断，只是延迟明显上升。[^896616]

## 假墙

「假墙」是利用防火长城攻击网站的手法。攻击者向目标域名大量发送带违法关键词的请求，让防火长城误以为网站违规，把它的 IP 地址临时封锁。即使切换 IP 地址，新的也会被封。持续攻击，网站就会反复被封。[^2057]
攻击者用它勒索站长，需要挂上他们的广告或者缴费后，才会解除攻击。[^2057][^18658]
这种临时阻断，也许类似 2012 年在 Google 搜索「胡萝卜」「长江」时，连接会暂时中断。[^53537]

应对的办法，一是改用大陆的服务器，因为防火长城只针对境外；二是准备大量 IP 地址，被封就换，因为 IP 地址只是临时被封禁一段时间，之后会被释放。[^2057]

### 殃及官网

早在 2021年2月7日，Cloudflare 主站就被封锁过。当天，一名被勒索的站长发帖说，自己换了近 200 个 Cloudflare 的 IP 地址，全都被封。他听说官网的 IP 段在白名单里，就把域名的 CNAME 改成 `www.cloudflare.com`，结果不到十分钟，Cloudflare 官网也遭遇「假墙」，被封锁了。[^05361]

2023年6月17日，有人在 V2EX 上声称，自己能让使用 Cloudflare 的网站在大陆被屏蔽，并列出测试的网站。[^49599]

> [!abstract]- 示例网址（14）
>
> +   `https://cloudreve.org/cdn-cgi/trace`
> +   `https://speed.cloudflare.com/cdn-cgi/trace`
> +   `https://www.45office.com/cdn-cgi/trace`
> +   `https://fbi.gov/cdn-cgi/trace`
> +   `https://mubai.mcbk1.cn/cdn-cgi/trace`
> +   `https://91ai.net/cdn-cgi/trace`
> +   `https://cdn.anycast.eu.org/cdn-cgi/trace`
> +   `https://billing.virmach.com/cdn-cgi/trace`
> +   `https://www.racknerd.com/cdn-cgi/trace`
> +   `https://chatgpt.com/cdn-cgi/trace`
> +   `https://cf.areyouikun.com/cdn-cgi/trace`
> +   `https://wallheaven.cc/cdn-cgi/trace`
> +   `https://ip.sb/cdn-cgi/trace`
> +   `https://ip.skk.moe/cdn-cgi/trace`

几天后，许多正常网站的 IPv4 地址被封锁，包括 `ip.sb` 和 `speed.cloudflare.com`，6月23日，`www.cloudflare.com` 主站的 IPv4 也遭遇「假墙」。IPv6 不受影响。[^50591]

## 测速域名被屏蔽

2024年4月3日，Cloudflare 的测速网站 `speed.cloudflare.com` 被发现遭到大范围的 SNI 阻断。
17CE 在 4月3日 和 4月5日 的测试中，大陆的节点全部无法连接，连通率为 0 %，只有国外的节点能打开。[^e060e][^f1cc1] 不清楚屏蔽从什么时候开始。

## WARP 大规模被封禁

WARP 是 Cloudflare 的免费代理工具。2024年5月10日 晚上起，已有不少人的手机连不上 WARP。[^30632]
6月5日 开始，WARP 的 IPv4 基本被封禁，导致无法使用，[^30632][^L5gp0] 受影响的有 WARP、WARP+ 和 Zero Trust。[^23918]
不过有贴吧用户说，IPv6 还能连上。[^30632][^xsw]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [防火长城](/censorship/技术/GFW.md)
> +   「[github.laobiao.workers.dev GET测试结果](http://17ce.com/site/http/20220509_288e7d90cf4611eca6c6f3822089be12:1.html)」, 17CE, 2022-05-09.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220509032033/http://17ce.com/site/http/20220509_288e7d90cf4611eca6c6f3822089be12:1.html)）

[^02205]: Julia Carrie Wong, *[8chan: the far-right website linked to the rise in hate crimes](https://www.theguardian.com/technology/2019/aug/04/mass-shootings-el-paso-texas-dayton-ohio-8chan-far-right-website)*, The Guardian, 2019-08-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220505042122/https://www.theguardian.com/technology/2019/aug/04/mass-shootings-el-paso-texas-dayton-ohio-8chan-far-right-website)）

[^cfjd]: *[Creating a True One-Stop Solution for Companies to Go Global: Announcing a Partnership Between Cloudflare and JD Cloud & AI](https://blog.cloudflare.com/cloudflare-partners-with-jd-cloud/)*, Cloudflare Blog, 2020-04-28.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222094738/https://blog.cloudflare.com/cloudflare-partners-with-jd-cloud/)）

[^cf8]: *[Terminating Service for 8Chan](https://blog.cloudflare.com/terminating-service-for-8chan/)*, Cloudflare Blog, 2019-08-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222094849/https://blog.cloudflare.com/terminating-service-for-8chan/)）

[^cfcn]: *[How We Extended CloudFlare's Performance and Security Into Mainland China](https://blog.cloudflare.com/how-we-extended-cloudflares-performance-and-security-into-mainland-china/)*, Cloudflare Blog, 2015-09-14.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222094520/https://blog.cloudflare.com/how-we-extended-cloudflares-performance-and-security-into-mainland-china/)）

[^794189]: lns103, 《[四川电信运营商 DNS 将 cloudflare 官网解析为本地环回地址](https://www.v2ex.com/t/794189)》, V2EX, 2021-08-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220412064827/https://www.v2ex.com/t/794189)）

[^999020]: Mio, 《[四川运营商把CF解析到了本地](https://hostloc.com/thread-999020-1-1.html)》, 全球主机交流论坛, 2022-04-10.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220509033549/https://hostloc.com/thread-999020-1-1.html)）

[^381238]: xnephila, 《[中国移动网络访问api和dash](https://community.cloudflare.com/t/api-dash/381238)》, Cloudflare Community, 2022-05-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220612131115/https://community.cloudflare.com/t/api-dash/381238)）

[^3574]: 层叠 - The Cascading, 「[Cloudflare Pages (\*.pages.dev) 子域名上的站点可能于近期在中国大陆开始无法访问，主要的阻断方式包括连接重置和 DNS 污染等。](https://t.me/s/outvivid/3574)」, Telegram, 2022-05-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220509140245/https://t.me/s/outvivid/3574)）

[^3576]: 层叠 - The Cascading, 「[Cloudflare Workers 及其子域名 (\*.\*.workers.dev) 在中国大陆（至少）部分地区被 DNS 污染及连接重置。](https://t.me/s/outvivid/3576)」, Telegram, 2022-05-09.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220509141722/https://t.me/s/outvivid/3576)）

[^1013938]: emptysuns, 《[「补图」pages之后workers.dev也被dns污染了](https://hostloc.com/thread-1013938-1-1.html)》, 全球主机交流论坛, 2022-05-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220509031615/https://hostloc.com/thread-1013938-1-1.html)）

[^896616]: yaott2020, 《[移动做的真的绝，直接屏蔽到 HK Cloudflare IP](https://www.v2ex.com/t/896616)》, V2EX, 2022-11-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20221120232112/https://www.v2ex.com/t/896616)）

[^2057]: 董德多, 《[假墙（伪墙）攻击解决方法大全（烈马团队攻击网站敲诈勒索解决方案）](https://www.02405.com/archives/2057)》, 零五网, 2021-08-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20231208132855/https://www.02405.com/archives/2057)）

[^18658]: 《[网站如何应对假墙攻击](https://zhujib.com/18658.html)》, 主机吧, 2021-11-29.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220121171833/https://zhujib.com/18658.html)）

[^53537]: 《[Google六一新功能:请注意在中国大陆搜索XX很可能导致用户与谷歌的连接暂时被阻断](https://www.chinagfw.org/2012/05/googlexx.html)》, GFW BLOG（功夫网与翻墙）, 2012-06-01.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20230927153537/https://www.chinagfw.org/2012/05/googlexx.html)）

[^05361]: hanshe, 《[本人宣布对CloudFlare官网被墙负责](https://hostloc.com/thread-805361-1-1.html)》, 全球主机交流论坛, 2021-02-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20230823005742/https://hostloc.com/thread-805361-1-1.html)）

[^49599]: lizhiqing, 《[罪大恶极我能 99%几率让使用 CloudFlare 的网站从中国大陆三网受屏蔽](https://v2ex.com/t/949599)》, V2EX, 2023-06-17.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20230618000902/https://v2ex.com/t/949599)）

[^50591]: lns103, 《[很多正常网站的 cloudflare cdn ipv4 被墙](https://www.v2ex.com/t/950591)》, V2EX, 2023-06-21.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240304063558/https://www.v2ex.com/t/950591)）

[^e060e]: 「[speed.cloudflare.com GET 测试结果](https://17ce.com/site/http/20240403_8d2167f0f1b711ee87ce53f1533e060e:1.html)」, 17CE, 2024-04-03.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240403124435/https://17ce.com/site/http/20240403_8d2167f0f1b711ee87ce53f1533e060e:1.html)）

[^f1cc1]: 「[speed.cloudflare.com GET 测试结果](https://17ce.com/site/http/20240405_f1cc1160f2fb11ee87ce53f1533e060e:1.html)」, 17CE, 2024-04-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240405032604/https://17ce.com/site/http/20240405_f1cc1160f2fb11ee87ce53f1533e060e:1.html)）

[^30632]: 「[CloudFlare吧](https://tieba.baidu.com/f?kw=cloudflare)」, 百度贴吧, 2024-06-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240608130632/https://tieba.baidu.com/f?kw=cloudflare)）

[^L5gp0]: 《[最近WARP连接不上，是何原因？大家来讨论一下！](https://www.youtube.com/watch?v=D5qlh8L5gp0)》, YouTube, 2024-06-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240608052231/https://www.youtube.com/watch?v=D5qlh8L5gp0)）

[^23918]: Leslie Alexander’s channel, 「[Cloudflare WARP/WARP+/Zero Trust六四全面被墙，无法连接，大抵是因为WireGuard协议特征太明显了，一个重放攻击就GG了](https://t.me/s/LeslieDiary/94)」, Telegram, 2024-06-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240608123918/https://t.me/s/LeslieDiary/94)）

[^xsw]: 「[WARP 墙 - 搜尋](<https://x.com/search?q=WARP 墙>)」, X, 2024-06-08.（参照 2024-06-08）

[^logo]: *[File:Cloudflare Logo.svg](https://commons.wikimedia.org/wiki/File:Cloudflare_Logo.svg)*, Wikimedia Commons, 2025-11-14.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261121202641/https://commons.wikimedia.org/wiki/File:Cloudflare_Logo.svg)）
