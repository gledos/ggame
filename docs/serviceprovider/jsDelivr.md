---
title: jsDelivr
description: "免费的公共 CDN。2016 年在大陆备案，2020 年加入针对大陆的内容限制，2021年12月 失去 ICP 许可后撤出大陆节点，2022 年 cdn.jsdelivr.net 两次遭到 DNS 污染，6 月解除。"
date: "2026-12-26T19:32:09"
search_aliases: [cdn.jsdelivr.net, jsd, 网宿科技, 公共CDN, DNS污染]
dateCreated: "2022-05-28T22:40:46"
banner:
  scene: full-jsdelivr
  aliases: [cdn.jsdelivr.net, jsd]
---

## 简介

> [!summary inline end]+ jsDelivr
>
> ![jsDelivr 标志](https://media.gledos.science/ggame/serviceprovider/jsDelivr/logo.svg#only-light){ width="200" data-footnote="logo" }
> ![jsDelivr 标志](https://media.gledos.science/ggame/serviceprovider/jsDelivr/logo-white.svg#only-dark){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | jsDelivr |
> | --- | --- |
> | 类型 | 公共 CDN |
> | 运营 | Prospect One |
> | 大陆服务 | 2016-12[^6295] 完成 ICP 备案 |
> |        | 2019-10[^6295] 暂停大陆节点，约一个月后恢复 |
> |        | <-2021-12-20[^18348][^5652] 失去 ICP 许可，停用大陆节点 |
> | 网址 | [jsdelivr.com](https://www.jsdelivr.com/) |
> | 状态 | 运营中 |
>
> </div>

jsDelivr 是免费的公共 CDN，能直接分发 npm 和 GitHub 上的文件，不需要任何配置，个人和商业使用都不收费。[^18247]
许多网站、博客主题和浏览器插件都从它加载文件，所以它一旦在大陆无法访问，受影响的网页很多。[^6295]

本页很多内容参考了 Luminous 的《【杂谈】jsDelivr域名遭到DNS污染》，特此鸣谢。[^6295]

## 在大陆取得备案

2016年12月，在 CDN 服务商网宿科技的协助下，jsDelivr 以上海幻文信息科技有限公司的名义完成 ICP 备案，开始使用大陆的节点。[^6295]

2019年10月，备案信息需要更新，而新规定要求把域名转到大陆的注册商。jsDelivr 认为没有安全的办法能在不中断服务时转移域名，就暂时关闭了大陆节点，约一个月后恢复。[^6295]

## 添加额外的大陆审查规则

2020年8月15日，jsDelivr 公布《可接受使用政策》，其中有一节专门针对大陆：

> [!quote]+ Additional Restrictions in China[^18247]
>
> To keep this license and allow our Chinese users to benefit from the performance improvements it provides, any content served via our Chinese network must conform to Chinese policies. Content potentially violating Chinese policies may be blocked in China without warning.
>
> <hr>
>
> 为了保住这项许可，让大陆用户继续享受它带来的速度，经由我们大陆网络提供的内容都必须符合中国的政策。可能违反中国政策的内容，会在大陆被屏蔽，不另行通知。

此后，jsDelivr 在网宿的节点上屏蔽了一批不符合大陆法律的项目。[^6295]

## 失去 ICP 资格

2021年12月20日，jsDelivr 在大陆和台湾长时间无法访问。jsDelivr 意外失去了大陆的 ICP 许可，大陆的 CDN 因此停用了它的账户。[^18348][^5652]
失去许可和网宿停止服务的具体时间未知，先后顺序尚不明确：Luminous 的文章写的是网宿先关闭了 CDN，几个小时后备案才被注销。[^6295]

台湾不需要 ICP 许可，但那里的节点也由同一家服务商经营，账户停用后一起中断。[^1710]
随后，jsDelivr 把大陆和台湾的流量改由附近的 Fastly CDN 节点提供。[^18348][^2525][^6295] 加载速度大幅下降，但这也是唯一的办法。[^6295]

官方没有说明失去许可的原因。有内部人士称，网安部门发现有人用 jsDelivr 的链接传播邪教内容，但无从考证。[^6295]

## DNS 污染

2022年4月28日，`cdn.jsdelivr.net` 遭到 DNS 污染，大量地区的 DNS 把它解析到 Google、Twitter 和 Facebook 的 IP 地址，官网等其他域名还正常。[^849894][^18392]
jsDelivr 的维护者在 GitHub 上说，自己不熟悉中国的法律，希望知道怎样申诉的人联系他们。[^18392]

## 撤销 DNS 污染

2022年4月29日，绝大部分地区的 DNS 污染已经撤销。[^850128][^18392]

## 再次被污染

2022年5月16日，`cdn.jsdelivr.net` 再次被封锁。有的地方把它解析到 Google、Twitter 和 Facebook 的 IP 地址，有的地方解析正确，却在 TLS 握手时被重置连接。[^18397]
百度开源的图表库 ECharts，官网也因此在部分地区打不开。[^18396]

维护者说，他们一直维护着一份专门针对中国的屏蔽清单，「但显然还是不够」，也不清楚被封锁的确切原因和解除的办法。[^18396]

5月21日 仍有用户打不开。[^854324]
5月28日 的测试显示，大多数地区仍受污染。[^18397]

起初，封锁只针对 `cdn.jsdelivr.net`，下面这些域名还能使用。[^6295] 截至 2022年5月29日，它们都没有受到审查，但数日后也遭到封锁。

> [!abstract]+ 域名清单
>
> +   CloudFlare：`test1.jsdelivr.net`
> +   CloudFlare：`testingcf.jsdelivr.net`
> +   Fastly：`fastly.jsdelivr.net`
> +   GCORE：`gcore.jsdelivr.net`
> +   Purge：`purge.jsdelivr.net`

## 解除封锁

2022年6月10日 左右，`cdn.jsdelivr.net` 已经解封，大多数地区的 DNS 测试也显示恢复了正常。[^3c91][^1032441]

此后仍不稳定：截至 2026年11月18日，GreatFire 最近 4 次有结论的测试里，有 25% 显示受到干扰。[^gf]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [防火长城](/censorship/技术/GFW.md)
> +   97571522, 《[jsdelivr被墙导致插件失效 · Issue \#203 · MotooriKashin/Bilibili-Old](https://github.com/MotooriKashin/Bilibili-Old/issues/203)》, GitHub, 2021-12-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220528144809/https://github.com/MotooriKashin/Bilibili-Old/issues/203)）
> +   《[jsDelivr Status](https://status.jsdelivr.com/?start=20211220&end=20211221)》, Uptime.com, 2021-12-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220528230627/https://status.jsdelivr.com/?start=20211220&end=20211221)）
> +   「[www.jsdelivr.com GET 测试结果](http://17ce.com/site/http/20220428_23041930c6ee11ecabdac77ea2bc38de:1.html)」, 17CE, 2022-04-28.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220428122735/http://17ce.com/site/http/20220428_23041930c6ee11ecabdac77ea2bc38de:1.html)）
> +   「[www.jsdelivr.com GET 测试结果](http://17ce.com/site/http/20220429_7d059100c7a911eca6c6f3822089be12:1.html)」, 17CE, 2022-04-29.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220429105014/http://17ce.com/site/http/20220429_7d059100c7a911eca6c6f3822089be12:1.html)）
> +   「[www.jsdelivr.com GET 测试结果](http://17ce.com/site/http/20220430_0f787ac0c82211eca6c6f3822089be12:1.html)」, 17CE, 2022-04-30.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220430011034/http://17ce.com/site/http/20220430_0f787ac0c82211eca6c6f3822089be12:1.html)）
> +   「[cdn.jsdelivr.net DNS检测](https://zijian.aliyun.com/detect/dns/DNS_PING-91433b39aff9db99decd9d9d89eb4e2c-1653748680516)」, 阿里云网站运维检测平台, 2022-05-28.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220528143905/https://zijian.aliyun.com/detect/dns/DNS_PING-91433b39aff9db99decd9d9d89eb4e2c-1653748680516)）

[^18247]: MartinKolarik, 《[Create Acceptable Use Policy - jsdelivr.net.md (\#18247)](https://github.com/jsdelivr/jsdelivr/commit/47a9984457d37ca0c46904fe2bd5d827ee6fee96)》, GitHub, 2020-08-15.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210909094725/https://github.com/jsdelivr/jsdelivr/commit/47a9984457d37ca0c46904fe2bd5d827ee6fee96)）

[^6295]: Luminous, 《[【杂谈】jsDelivr域名遭到DNS污染](https://luotianyi.vc/6295.html)》, Luminous’ Home, 2022-04-29.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220429013214/https://luotianyi.vc/6295.html)）

[^18348]: StackExplode, 《[CDN error in China · Issue \#18348](https://github.com/jsdelivr/jsdelivr/issues/18348)》, GitHub, 2021-12-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220528144603/https://github.com/jsdelivr/jsdelivr/issues/18348)）

[^5652]: jsDelivr CDN, 《[Unfortunately today jsDelivr unexpectedly lost its ICP license in China ……](https://twitter.com/jsDelivr/status/1472870623051456522)》, Twitter, 2021-12-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220519203611/https://twitter.com/jsDelivr/status/1472870623051456522)）

[^1710]: jsDelivr CDN, 《[To clarify, Taiwan doesn’t require an ICP license ……](https://twitter.com/jsDelivr/status/1472992488080171015)》, Twitter, 2021-12-21.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20211220181420/https://twitter.com/jsDelivr/status/1472992488080171015)）

[^2525]: jsDelivr CDN, 《[We understand how difficult it was for our users to experience this unique situation ……](https://twitter.com/jsDelivr/status/1472870625257660418)》, Twitter, 2021-12-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20211220101002/https://twitter.com/jsDelivr/status/1472870625257660418)）

[^849894]: XIU2, 《[刚刚发现 cdn.jsdelivr.net 已经被 DNS 污 染 了。。。](https://www.v2ex.com/t/849894)》, V2EX, 2022-04-28.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220524030010/https://www.v2ex.com/t/849894)）

[^18392]: hifocus, 《[cdn.jsdelivr.net Partially Censored in China · Issue \#18392](https://github.com/jsdelivr/jsdelivr/issues/18392)》, GitHub, 2022-04-28.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220507055537/https://github.com/jsdelivr/jsdelivr/issues/18392)）

[^850128]: Silently, 《[jsDelivr 被 GFW 释放了](https://www.v2ex.com/t/850128)》, V2EX／[水深火热](/website/V2EX.md#水深火热), 2022-04-29.（参照 2022-05-29）

[^18397]: DreamOfIce, 《[Jsdelivr has been DNS pollution again in China. It was pointed to google, twitter and facebook IPs. · Issue \#18397](https://github.com/jsdelivr/jsdelivr/issues/18397)》, GitHub, 2022-05-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220529083156/https://github.com/jsdelivr/jsdelivr/issues/18397)）

[^18396]: Sinclair8023, 《[CDN resources cannot be accessed in China · Issue \#18396](https://github.com/jsdelivr/jsdelivr/issues/18396)》, GitHub, 2022-05-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220529083155/https://github.com/jsdelivr/jsdelivr/issues/18396)）

[^854324]: jaggle, 《[jsdelivr 挂了么？](https://www.v2ex.com/t/854324)》, V2EX, 2022-05-21.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220522055244/https://www.v2ex.com/t/854324)）

[^3c91]: 「[cdn.jsdelivr.net DNS 检测](https://zijian.aliyun.com/detect/dns/DNS_PING-8b566904aff9db99decd9d9d3c914f6b-1654926779971)」, 阿里云网站运维检测平台, 2022-06-11.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220611055420/https://zijian.aliyun.com/detect/dns/DNS_PING-8b566904aff9db99decd9d9d3c914f6b-1654926779971)）

[^1032441]: h3cie, 《[jsdelivr已经恢复正常了！](https://hostloc.com/thread-1032441-1-1.html)》, 全球主机交流论坛, 2022-06-14.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220614034857/https://hostloc.com/thread-1032441-1-1.html)）

[^gf]: *[Is https://cdn.jsdelivr.net blocked in mainland China?](https://en.greatfire.org/https/cdn.jsdelivr.net)*, GreatFire Analyzer, 2026-11-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222094942/https://en.greatfire.org/https/cdn.jsdelivr.net)）

[^logo]: *[File:JsDelivr Logo.svg](https://commons.wikimedia.org/wiki/File:JsDelivr_Logo.svg)*, Wikimedia Commons, 2022-06-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261105214822/https://commons.wikimedia.org/wiki/File:JsDelivr_Logo.svg)）
