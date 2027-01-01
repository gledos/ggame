---
title: Microsoft Edge
description: "微软的浏览器。大陆版的新标签页带有无法清除的「增值电信业务经营许可证」链接，2021年8月24日 又出现无法关闭的广告，当天下午恢复了关闭开关。"
teaser: "大陆版的新标签页有去不掉的许可证链接，还出现过关不掉的广告。"
date: "2026-12-31T14:51:54"
search_aliases: [EDGE, 微软浏览器]
dateCreated: "2021-08-25T12:32:02"
banner:
  scene: full-edge
---

## 简介

> [!summary inline end]+ Microsoft Edge
>
> ![Edge 标志，蓝绿色的波浪](https://media.gledos.science/ggame/company/Microsoft/EDGE/logo.svg){ id="fnref:logo" width="128" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Microsoft Edge |
> | --- | --- |
> | 类型 | 浏览器 |
> | 开发者 | [微软](index.md) |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux<br>:material-android: Android<br>:material-apple-ios: iOS |
> | 首次发布 | 2015 旧版<br>2020-01-15 新版 |
> | 官网 | [microsoft.com/edge](https://www.microsoft.com/edge/) |
>
> </div>

Microsoft Edge 是微软的浏览器，2015 年推出，2020年1月15日 换成使用 Chromium 内核的新版，支持 Windows、macOS、Linux、Android 和 iOS。[^enedge]

<span id="无法清除的字段"></span>

## 无法清除的许可证链接

大陆版 EDGE 的新标签页带有「增值电信业务经营许可证：合字B2-20090007」的字样，无法清除。[^pcbeta]

2020年1月21日，远景论坛用户 wispier 发帖说，新安装的 Edge 打开新标签页时，左下角都有这个链接，点开是 `beian.miit.gov.cn`，也就是工业和信息化部的备案网站。
正义羊 回复「此链接不可清除」，理由是大陆有一定规模的网站基本都会写这类信息，而新标签页也已经做成了网页。[^pcbeta]

2020年11月5日，V2EX 用户 johnsonshu 查了这个许可证，说持有者是「微软移动联新互联网服务有限公司」。[^722075]

2023年2月9日，个人博客 Lou's Blog 写下去掉它的办法：用第三方工具或 PowerShell 卸载系统自带的 Edge，改装 <ruby>商业版<rt>Edge business</rt></ruby>，把系统区域设为香港或其他地区，再在 Edge 的设置里改掉区域。[^bangumi]

<span id="无法关闭广告"></span>

## 新标签页的广告

2020年11月5日，V2EX 用户 johnsonshu 在查许可证的那个帖子里说，Linux 版 Edge 的新标签页在搜索框下面就是广告。有人回复说那是微软提供的资讯，johnsonshu 随后在自定义设置里找到了「内容关闭」的选项。[^722075]

2021年8月24日，大陆版的新标签页出现了无法关闭的广告。12:23 起，微软中文社区收到大量用户报告。[^4ee5] 广告的代码里带有「China」字样，[^ifeng] 把浏览器的语言改成英语或日语后，广告就不见了。[^leikeji]
微软中文社区的社区领袖、志愿审阅人 <ruby>高楷修<rt>Ling Gao</rt></ruby> 当天发布说明，称 12:58 向 Edge 的美国工程团队提交了反馈，14:04 又报给中国工程团队。中国团队 14:10 确认收到，14:42 给出答复。说明还称，微软正在调查处理，预计 24 小时内恢复正常。[^4ee5]
IT之家当天报道时测试，广告已经消失，但左下角的许可证仍为广告留着空白。IT之家认为，广告原本属于新标签页的「内容」版块，选「内容关闭」就能关掉，应该是开发者把广告的位置写错了。[^ifeng]

8月31日，雷科技报道，24 日 下午微软已经把关闭广告的开关加了回来，之前设为关闭的用户看不到广告了，但手动打开「内容」后，广告仍会和资讯一起出现。雷科技还说，微软还没有对这些广告做出官方解释。[^leikeji]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [微软](index.md)
> +   [Windows](Windows.md)，其中的 [微软电脑管家](Windows.md#微软电脑管家) 曾由 Edge 下载安装

[^logo]: *[File:Microsoft Edge logo (2019).svg](https://commons.wikimedia.org/wiki/File:Microsoft_Edge_logo_(2019).svg)*, Wikimedia Commons.（参照 2026-12-30）

[^enedge]: *[Microsoft Edge](https://en.wikipedia.org/wiki/Microsoft_Edge)*, Wikipedia.（参照 2026-12-30）

[^pcbeta]: wispier, 《[新安装的Edge空白页面下一直有个“增值电信业务经营许可证”的链接是什么鬼？](https://bbs.pcbeta.com/viewthread-1841056-1-1.html)》, 远景论坛, 2020-01-21.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20200216082219/http://bbs.pcbeta.com:80/viewthread-1841056-1-1.html)）

[^722075]: johnsonshu, 《[Linux 的 Edge 为什么有广告啊](https://www.v2ex.com/t/722075)》, V2EX, 2020-11-05.（参照 2026-12-30）

[^bangumi]: 《[去除Edge新标签页备案号](https://bangumi.dev/p/去除edge新标签页备案号/)》, Lou's Blog, 2023-02-09.（参照 2026-12-30）

[^4ee5]: 高楷修(Ling Gao), 《[「突发 & 紧急」关于 “Microsoft Edge 浏览器新标签页底部出现无法关闭的广告” 问题的说明](https://answers.microsoft.com/zh-hans/microsoftedge/forum/all/突发/7324bc7c-58ec-4ee5-b01b-7bca795ca7a8)》, Microsoft Community, 2021-08-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210825035010/https://answers.microsoft.com/zh-hans/microsoftedge/forum/all/突发/7324bc7c-58ec-4ee5-b01b-7bca795ca7a8)）

[^ifeng]: 《[Edge浏览器出现无法关闭广告 官方回应：将于24小时内恢复正常](https://tech.ifeng.com/c/88yKyKFaUuN)》, IT之家, 2021-08-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230085615/https://tech.ifeng.com/c/88yKyKFaUuN)）附言：凤凰网转载。

[^leikeji]: 《[无法关闭的广告还是中国特供，Edge浏览器飘了？](https://news.qq.com/rain/a/20210831A08VT700)》, 雷科技, 2021-08-31.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230093126/https://news.qq.com/rain/a/20210831A08VT700)）
