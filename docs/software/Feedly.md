---
title: Feedly
description: "RSS 阅读器 Feedly 从 2013 年起有大陆用户反映无法访问，2014年7月 有博客称 443 端口被屏蔽，2017年10月 应用从 App Store 大陆区下架，2020年4月 起的检测一直显示网站被屏蔽。"
date: "2026-12-30T13:09:53"
tags:
- rss
- gfw
dateCreated: "2020-10-06T14:59:10"
banner:
  scene: full-feedly
---

## 简介

> [!summary inline end]+ Feedly
>
> ![Feedly 标志](https://media.gledos.science/ggame/software/Feedly/logo.svg){ id="fnref:logo" data-footnote="logo" }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Feedly |
> | ---- | ---- |
> | 类型 | RSS 阅读器 |
> | 平台 | 网页<br>:material-apple-ios: iOS<br>:material-android: Android |
> | 官网 | [feedly.com](https://feedly.com) |
> | 大陆状态 | 2017-10 从 App Store 大陆区下架 |
> | GFW 状态 | [](https://en.greatfire.org/https/feedly.com "GreatFire，2026-12-29 查询"){.gfw-blocked} blocked |
>
> </div>

Feedly 是一款 RSS 阅读器，Google Reader 在 2013 年关闭后，成为它的替代品之一。[^19332]

## 无法访问

Feedly 从什么时候起受到 DNS 污染，没有确切的时间，可能是从 2013 年开始。2013年6月26日，有豆瓣用户说，Feedly 前一天还能打开，当天就必须翻墙了。7 月有人回帖说，一直都要翻墙才能打开。[^43868]

2013年12月～2014年5月，GreatFire 对 `https://feedly.com` 的检测没有发现封锁，6月21日 和 7月 上旬检测到被屏蔽。7月 下旬和 8 月，检测结果互相矛盾，2014年9月～2020年2月 大多没有检测到封锁。[^feedly]

2014年7月6日，月光博客说，Feedly 的 443 端口被屏蔽：

> [!quote]+ 月光博客《阅读器Feedly被屏蔽》[^19332]
>
> 经过测试，该服务的443端口被屏蔽，使其无法通过https的方式进行访问了。

同月，也有用户在 Google Code 上反映，访问 Feedly 时连接超时。处理反馈的人起初说自己能正常访问，7月17日 又说防火长城在干扰 `s3.feedly.com`，时断时续。[^11702]
有知乎用户在 hosts 文件里指定了这个域名的 IP 地址，7月8日 测试时用 HTTPS 可以正常打开。[^61652]
8 月，又有用户说，原因可能是 `s3.feedly.com` 用了 Google 的 ghs 服务，而 ghs 是被屏蔽的。
12 月，处理反馈的人说好像恢复正常了，次年 4 月、5 月又有用户说这个域名被屏蔽。[^11702]

2018年11月23日，有 GitHub 用户说，Feedly 的主页还能直接打开，其他子域名却已无法访问，用 [Reeder](index.md#reeder-和-fiery-feeds) 也不能同步内容。
11月29日，另一人说官网也不能直接打开了。12月13日，仓库的作者说，自己测试时网页版不翻墙仍能正常阅读，但还是按大家的反馈，把规则改成了走代理。[^13202]

2020年4月3日 起，GreatFire 对 `https://feedly.com` 的检测结果一直是被屏蔽。[^feedly]
10月6日，GreatFire 的检测页面显示，`https://www.feedly.com` 最近 90 天在大陆「100% 被封锁」，不过这段时间只测过 1 次，是在 9月30日。[^eedly]

## 从 App Store 下架

2017年10月24日，据 Solidot 报道，Apple 正在从 App Store 大陆区下架 RSS 应用，Feedly 与 [Inoreader](inoreader.md)、Pocket 等都在其中。[^54239]

## 相关内容

> [!abstract]+ 相关链接
>
> +   《[Reeder2貌似被墙了， 有解决办法吗？](https://www.zhihu.com/question/24402398)》, 知乎, 2014-07-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006144012/https://www.zhihu.com/question/24402398)）

[^19332]: 月光博客, 《[阅读器Feedly被屏蔽](https://www.williamlong.info/weibo/archives/1933.html)》, 月光微博客, 2014-07-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006145949/https://www.williamlong.info/weibo/archives/1933.html)）

[^43868]: 阿郎笑, 《[Feedly今天好像被墙了……](https://www.douban.com/group/topic/40743868/)》, 豆瓣小组, 2013-06-26.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006143826/https://www.douban.com/group/topic/40743868/)）

[^11702]: 《[Feedly 有可能被墙 · Issue #117](https://github.com/dongxie/autoproxy-gfwlist/issues/117)》, GitHub, 2014-07-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006143824/https://github.com/dongxie/autoproxy-gfwlist/issues/117)）附言：原帖发在 Google Code，2015-07-02 迁到 GitHub。

[^61652]: 《[为什么在家中打开 Feedly 是一片空白，什么都没有，而且 ping 不通？](https://www.zhihu.com/question/21461652)》, 知乎, 2014-07-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006143757/https://www.zhihu.com/question/21461652)）

[^13202]: 《[feedly 已被墙 · Issue #132](https://github.com/h2y/Shadowrocket-ADBlock-Rules/issues/132)》, GitHub, 2018-11-23.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201006144036/https://github.com/h2y/Shadowrocket-ADBlock-Rules/issues/132)）

[^feedly]: *[Is https://feedly.com blocked in mainland China?](https://en.greatfire.org/https/feedly.com)*, GreatFire, 2026-09-12.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230044503/https://en.greatfire.org/https/feedly.com)）附言：日期是最近一次检测的时间（UTC）。

[^eedly]: *[https://www.feedly.com is 100% blocked in China](https://en.greatfire.org/https/www.feedly.com)*, GreatFire, 2020-09-30.（参照 2026-12-22, [Archive Today](https://archive.today/2020.10.06-142718/https://en.greatfire.org/https/www.feedly.com "https://archive.today/wLKwC")）

[^54239]: 《[苹果从中国区应用商店下架 RSS 类应用](https://www.solidot.org/story?sid=54239)》, Solidot, 2017-10-24.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20171212000434/https://www.solidot.org/story?sid=54239)）

[^logo]: *[File:Feedly Logo.svg](https://commons.wikimedia.org/wiki/File:Feedly_Logo.svg)*, Wikimedia Commons.（参照 2026-12-22）
