---
title: 品读RSS
description: "iOS 上的中文 RSS 阅读器，因违反规则被苹果从 App Store 大陆区下架。作者称为争取重新上架才加入内容过滤，它会审查煎蛋、纽约时报中文网、BBC 等来源，2021年1月 移除了审查。"
date: "2026-12-30T13:18:37"
tags:
- rss
search_aliases: [Pindoo RSS]
dateCreated: "2021-01-25T14:48:05"
banner:
  scene: full-pindoo-rss
---

## 简介

> [!summary inline end]+ 品读RSS
>
> <div markdown=1 class="infobox">
>
> | 名称 | 品读RSS<br>Pindoo RSS |
> | --- | --- |
> | 平台 | :material-apple-ios: iOS |
> | 类型 | RSS 阅读器 |
> | 大陆状态 | 2021-01-25 前从 App Store 大陆区下架 |
> | App Store | 大陆、香港、台湾、美国区搜不到[^store] |
>
> </div>

品读RSS 是一款 iOS 端的 RSS 阅读器，专注于中文阅读，[^mail] 可以离线阅读全文，也能同步 [Inoreader](inoreader.md) 账号的订阅。[^eader]

## 从 App Store 下架

2021年1月23日，作者在 Reddit 上介绍这款软件。1月24日，有用户贴图询问，作者次日回答说，它已经被苹果从大陆区下架：

> [!quote]+ 作者 Away-Clerk-7941[^eader]
>
> This app got removed from the China App Store by Apple, and they warned me the app must comforms with all local laws.
>
> <hr>
>
> 这款应用被苹果从中国区 App Store 下架了，他们警告我，应用必须遵守当地的所有法律。

它因为违反规则而下架，不过当时只限于大陆区，美国区仍有上架。[^mail]

## 封锁文章

据作者说，下架之后，为了争取重新在大陆区上架，才在软件里加了内容过滤。[^mail]
被审查的来源不能订阅，文章也打不开，只会弹出「温馨提示」，说「该订阅源暂不可用」。[^shot]
软件里有一页「特别说明」解释了原因：

> [!quote]+ 关于订阅源可用性说明[^shot]
>
> 如果在使用过程中，遇到「该订阅源暂不可用」提示，比如在输入订阅源网址时或打开订阅源文章，则代表该订阅源包含或可能包含不合法规的内容，品读 RSS 目前不支持此类订阅源的订阅，如果你已订阅过此类订阅源，则无法更新和查看文章。
>
> 不便之处，敬请原谅！
>
> 品读 RSS

### Lia 的测试

据 Lia 不完全的测试，直接在软件里订阅时，似乎会审查的来源有：[^test]

+   阮一峰的网络日志
+   NOW電玩
+   Google 新闻 RSS
+   中国数字时代
+   BBC News

通过第三方 Inoreader 账号订阅时，[煎蛋](../website/jandan.md)、纽约时报中文网、路透中文、FT 中文网等媒体的文章全部被审查，端传媒没有被审查。
点击被审查的文章卡片会弹出温馨提示，不过标题、正文开头的几个字和第一张配图仍能看到。[^test]

> [!info]+ 相关截图
>
> ![订阅 BBC 的 RSS 网址时，弹出「温馨提示：该订阅源暂不可用」，按钮是「查看原因」和「好的」](https://media.gledos.science/ggame/photo/Pindoo_RSS/bbc_b.jxl){ width="150" data-footnote="shot" }
> ![在煎蛋的文章列表里点开文章，弹出同样的提示，背后仍能看到文章的标题](https://media.gledos.science/ggame/photo/Pindoo_RSS/jd_b.jxl){ width="150" data-footnote="shot" }
> ![在纽约时报中文网「国际纵览」的文章列表里点开文章，弹出同样的提示](https://media.gledos.science/ggame/photo/Pindoo_RSS/nyt_b.jxl){ width="150" data-footnote="shot" }
> ![软件里的「特别说明」页面，标题是「关于订阅源可用性说明」](https://media.gledos.science/ggame/photo/Pindoo_RSS/Q&A.jxl){ width="150" data-footnote="shot" }
> {: align=center }

Lia 还导入了一份中文独立博客列表，由 yzqzss（[一座桥在水上](https://blog.othing.xyz)）制作，其中至少有 14091 篇文章，品读RSS 只显示了 10500 多篇。
不过软件可能有性能问题，第一次启动时只有 4000 篇，重启后才会增加，最后停在 10500 篇左右，所以这项测试的参考性不大。[^test]

### 用户的反映

品读RSS 的用户指出，被审查的还有南方周末，以及标题中含有 [YouTube](../company/Google/Youtube.md) 的内容，通过 Inoreader 订阅的内容同样会被审查。

### 移除审查

2021年1月27日 左右，作者回信给反映问题的用户，说内容过滤已经去掉了，手机上还有提示的话，要关掉应用重新打开。[^mail]
当时最新的更新已经移除了阅读和订阅的审查。
作者还说，苹果的审核团队没有认可这项过滤，自己已彻底放弃在大陆区重新上架，还有人因为它在美国区给了恶意评论。[^mail]
如今在 App Store 的大陆、香港、台湾和美国区都搜不到品读RSS。[^store]

> [!email]- 作者的回信[^mail]
>
> **回复: 品读RSS用户反馈**
>
> 你好！
>
> 应用的内容过滤已经去掉了，如果在手机上还有提示的话，需要后台关掉应用重新再打开。
>
> 内容过滤的起因是，Apple 审核团队将应用从国区 App Store 下架了，这个应用的初衷是为了给中文社区做一个符合中文排版的 RSS 订阅工具，所以为了想得到一个重新在国区 App Store 上架的机会，才加了这样一个我自己也非常讨厌的东西（这个一点都不符合 RSS 理念）。
>
> 现在我已彻底放弃了在国区 App Store 重新上架的念头，Apple 审核团队没有认同这个东西；同时也有人因为这个东西在美区 App Store 给了恶意评论，让我心里真的很不是滋味，我可以接受 1 星评分，也很接受对应用提出 bug 和合理的建议，这是大家的自由。
>
> 因 Apple 开发者会员快到期，需要重新续费去维持应用上架。我不太确定后续还要不要再去维持和维护一个吃力不讨好的项目，目前国区还有一个优秀和免费的 RSS 应用：NetNewsWire，推荐使用。
>
> 再次感谢你对品读 RSS 的支持！
>
> ![手机上的邮件截图，标题是「回复: 品读RSS用户反馈」，作者说内容过滤已经去掉](https://media.gledos.science/ggame/photo/Pindoo_RSS/message.jpg.jxl){ width="240" data-footnote="mail" }
> {: align=center }

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Feedly](Feedly.md)
> +   [RSS Reader Prime](RSS_Reader_Prime.md)

[^store]: 用 iTunes Search API 在 App Store 的大陆、香港、台湾和美国区搜索「品读RSS」和「Pindoo RSS」。（参照 2026-12-29）

[^eader]: Away-Clerk-7941, *[Try this RSS Reader](https://old.reddit.com/r/rss/comments/l33e0n/try_this_rss_reader/)*, Reddit, 2021-01-23.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210125092406/https://old.reddit.com/r/rss/comments/l33e0n/try_this_rss_reader/)）

[^mail]: 品读RSS 作者, 《回复: 品读RSS用户反馈》, 电子邮件, 2021-01.

[^shot]: Lia 的截图，2021-01.

[^test]: Lia 的测试，2021-01.
