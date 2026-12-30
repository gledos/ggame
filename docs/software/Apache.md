---
title: Apache
description: "2022年5月，Apache 软件基金会的 Maven 仓库域名 repo.maven.apache.org 被成都电信的 DNS 解析到 127.0.0.1 而无法访问，网友检测到当地联通和移动的 DNS 也是这样。"
date: "2026-12-30T12:21:35"
tags:
- dns
dateCreated: "2022-05-13T11:43:11"
banner:
  scene: full-apache
---

## 简介

> [!summary inline end]+ Apache 软件基金会
>
> ![Apache 软件基金会标志，橙红渐变到紫色的橡树叶和字母 THE ASF](https://media.gledos.science/ggame/software/Apache/logo.svg#only-light){ width="200" data-footnote="logo" }
> ![Apache 软件基金会标志，橙红渐变到紫色的橡树叶和字母 THE ASF](https://media.gledos.science/ggame/software/Apache/logo-white.svg#only-dark){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Apache 软件基金会<br>The Apache Software Foundation |
> | --- | --- |
> | 类型 | 开源软件组织 |
> | 官网 | <https://www.apache.org/> |
> | GFW 状态 | repo.maven.apache.org<br>[](https://en.greatfire.org/https/repo.maven.apache.org "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked |
>
> </div>

Apache 可以指 [Apache 软件基金会](https://zh.wikipedia.org/wiki/Apache软件基金会)、[Apache HTTP Server](https://zh.wikipedia.org/wiki/Apache_HTTP_Server) 或者 [Apache 许可证](https://zh.wikipedia.org/wiki/Apache许可证)。
Apache 软件基金会向公众提供软件，有许多开源项目。[^asf]
Maven 是其中一个项目，构建软件时默认从中央仓库下载依赖的软件包，仓库的域名是 repo.maven.apache.org。[^mvn]

## 成都运营商 DNS 封锁

2022年5月12日，V2EX 用户 johnniang 发现，成都电信的 DNS 服务器 `61.139.2.69` 把 repo.maven.apache.org 解析到 `127.0.0.1`，也就是用户自己的电脑，因此下载 Maven 依赖时总是报错。
同一时间，114DNS 和大陆一台云服务器都能得到正常的结果。[^852385]

当晚，另一名用户用阿里云的 DNS 检测工具查询，成都的电信、联通和移动三家运营商都解析到 `127.0.0.1`。[^852385][^4638]

发帖人修改 hosts 文件后恢复正常，也有回复者建议换用公共 DNS。[^852385]

有回复者猜测是当地网信或反诈部门所为，也有人猜测是无意中触发了某个策略。
还有人说，四川三大运营商的 DNS 也把 `*.cloudflare.com` 解析到 `127.0.0.1`。[^852385]

GreatFire 在 2026年12月 的结论是，这个域名的 HTTPS 网址没有被封锁，不加密的 HTTP 网址则时通时断。[^gf]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Cloudflare](../serviceprovider/Cloudflare.md#四川劫持官网域名)：官网域名从 2021 年起也被四川的运营商解析到 `127.0.0.1`。
> +   [GitHub](../website/GitHub.md)：2022年5月27日，有广东用户遇到同样的情况。

[^logo]: *[Project Logos](https://www.apache.org/logos/)*, The Apache Software Foundation.（参照 2026-12-30）

[^asf]: *[The Apache Software Foundation](https://www.apache.org/)*.（参照 2026-12-30）

[^mvn]: *[Introduction to Repositories](https://maven.apache.org/guides/introduction/introduction-to-repositories.html)*, Apache Maven.（参照 2026-12-30）

[^852385]: johnniang, 《[repo.maven.apache.org 域名被成都电信 DNS Server 解析成 127.0.0.1](https://www.v2ex.com/t/852385)》, V2EX, 2022-05-12.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220512071023/https://www.v2ex.com/t/852385)）

[^4638]: 《[repo.maven.apache.org DNS 检测](https://zijian.aliyun.com/detect/dns/DNS_PING-4d24ececaff9db99decd9d9d0b35203b-1652406274446)》, 阿里云网站运维检测平台, 2022-05-13.（参照 2022-05-13, [Internet Archive](https://web.archive.org/web/20220513014638/https://zijian.aliyun.com/detect/dns/DNS_PING-4d24ececaff9db99decd9d9d0b35203b-1652406274446)）附言：存档只保存了网页框架，看不到检测结果。

[^gf]: *[Is https://repo.maven.apache.org blocked in mainland China?](https://en.greatfire.org/https/repo.maven.apache.org)*, GreatFire, 2026-12-02.（参照 2026-12-30）
