---
title: "7-Zip"
description: "开源压缩软件 7-Zip 的官网被 GFW 封锁，时通时断，2019 年起就有干扰记录。2023年8月，百度搜索把官网标记为恶意网站，提示它「可能受到黑客攻击」，报道此事的 IT之家文章随后被撤下。"
date: "2026-12-30T13:09:53"
tags:
- gfw
dateCreated: "2022-02-18T21:12:51"
banner:
  scene: full-7-zip
---

## 简介

> [!summary inline end]+ 7-Zip
>
> ![7-Zip 标志，左边是黑底白字的 7，右边是白底黑字的 ZIP](https://media.gledos.science/ggame/software/7-Zip/logo.jxl){ id="fnref:logo" width="110" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | 7-Zip |
> | --- | --- |
> | 开发者 | Igor Pavlov |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS（命令行版）<br>:simple-linux: Linux（命令行版）[^hist] |
> | 首次发布 | 1999-01-02（测试版）[^hist] |
> | 类型 | 压缩软件 |
> | 官网 | <https://www.7-zip.org/> |
> | GFW 状态 | [](https://en.greatfire.org/https/www.7-zip.org "GreatFire，2026-12-30 查询"){.gfw-partial} intermittent |
>
> </div>

7-Zip 是 Igor Pavlov 开发的知名开源压缩软件，可以免费使用，大部分代码以 GNU LGPL 许可证发布。
它能压缩和解压 7z、ZIP、GZIP、TAR 等格式，另有 RAR、ISO 等许多格式只能解压。它的特色是支持自己开源的 `.7z` 格式，压缩率较高。[^s7]

## 官网被封锁

7-Zip 的官网 www.7-zip.org 被 [GFW](../censorship/技术/GFW.md) 封锁，但不是一直打不开。[^sv9a7i][^gf] 开始封锁的时间不明。
GreatFire 在 2019 年首次检测这个网站，从 6月10日 起记录到大陆的访问受到干扰。2026年12月 的结论仍是时通时断，最近 3 次有效检测都受到干扰。[^gf]

2022年2月18日，有人在 Reddit 发帖问，7-Zip 的官网是不是被墙了，为什么 7-Zip 在阿里云盘也无法分享。发帖人说，自己用移动和联通的网络都打不开官网。
回复者中，有华东地区的移动用户可以直接打开，这名用户还猜测，阿里云盘不让分享部分后缀的文件。另有人说自己也打不开，有人说官网「貌似19年就被ban了」。[^sv9a7i]

同一天下午用 17CE 检测官网，大陆的 170 个监测点只有 2 个能打开。境外的 13 个监测点也有 9 个连接失败。[^17ce]

## 被百度标记为恶意网站

2023年8月14日，IT之家报道，有网友说，[百度搜索](../company/百度/百度搜索.md)拦截了 7-Zip 的官网，认定它是恶意网站。
IT之家查证后看到，在百度搜索 7-Zip，官网排在第六个，前面的结果里有三个竞价排名的同类软件广告和一个第三方下载站。
官网的搜索结果带有提示：

> [!quote]+ 百度网址安全中心的提示[^s8QLV]
>
> 百度网址安全中心提醒您：该站点可能受到黑客攻击，部分页面已被非法篡改！

点击这条结果，会先转到百度网址安全中心的页面，上面也是这句提示。再点击查看详情，检测网页却称「该网站为安全」，没有风险记录。[^s8QLV]

IT之家发邮件询问百度网址安全中心，截至发稿没有收到回复。
有网友认为，原因是官网使用「http」而不是「https」，也有网友认为是没有备案。IT之家说，究竟是什么原因，还不得而知。[^s8QLV]

之后这篇报道被撤下，当时打开原网址，会转到 IT之家的首页。[^s8QLV]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Notepad++](notepad_plus_plus.md)：另一款官网被封锁的 Windows 软件，下载页曾被大陆的浏览器屏蔽。

[^logo]: *[7ziplogo.png](https://www.7-zip.org/7ziplogo.png)*, 7-Zip.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20041204200043/http://www.7-zip.org:80/7ziplogo.png)）

[^hist]: *[history.txt](https://www.7-zip.org/history.txt)*, 7-Zip.（参照 2026-12-30, [Archive Today](https://archive.today/2017.12.11-060335/http://www.7-zip.org/history.txt "https://archive.today/FNyZi")）

[^s7]: *[7-Zip](https://www.7-zip.org/)*.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261107142300/https://www.7-zip.org/)）

[^gf]: *[Is https://www.7-zip.org blocked in mainland China?](https://en.greatfire.org/https/www.7-zip.org)*, GreatFire, 2026-12-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230045447/https://en.greatfire.org/https/www.7-zip.org)）

[^sv9a7i]: Visual_Studio_2022, 《[7-Zip官网被墙？阿里云盘也无法分享？到底是为什么？](https://www.reddit.com/r/China_irl/comments/sv9a7i/7zip官网被墙阿里云盘也无法分享到底是为什么/)》, r/China_irl, 2022-02-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220326051837/https://www.reddit.com/r/China_irl/comments/sv9a7i/7zip官网被墙阿里云盘也无法分享到底是为什么/)）

[^17ce]: 《[www.7-zip.org GET测试结果](http://www.17ce.com/site/http/20220218_ce7b5690909111ec89545fe60f9332a6:1.html)》, 17CE, 2022-02-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220218080955/http://www.17ce.com/site/http/20220218_ce7b5690909111ec89545fe60f9332a6:1.html)）

[^s8QLV]: 漾仔, 《[百度拦截 7-Zip 压缩软件官网，认定其为恶意网站](https://www.ithome.com/0/712/320.htm)》, IT之家, 2023-08-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230814142643/https://webcache.googleusercontent.com/search?q=cache:https://www.ithome.com/0/712/320.htm), [Archive Today](https://archive.today/2023.08.14-142202/https://webcache.googleusercontent.com/search?q=cache:https://www.ithome.com/0/712/320.htm "https://archive.is/s8QLV")）附言：2023-08-15 打开原网址会转到 IT之家首页，现在返回 404。存档保存的是 Google 缓存的网页。
