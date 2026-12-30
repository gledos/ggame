---
title: "Unity"
description: "跨平台游戏引擎。大陆长期只能下载带「c1」后缀的中国版，2023年 起改为「团结引擎」。2025年，Unity 6 在大陆和港澳下架；2026年，全球版资源商店和大部分在线服务也对三地关闭。"
date: "2026-12-26T19:32:09"
search_aliases: [团结引擎, Tuanjie, Unity 中国, Unity 6]
dateCreated: "2023-01-02T23:08:21"
banner:
  scene: full-unity
---

## 简介

> [!summary inline end]+ Unity
>
> ![Unity 的标志：立方体图案和 Unity 字样](https://media.gledos.science/ggame/game/游戏引擎/Unity/logo.svg#only-light){ width="220" data-footnote="logo" }
> ![Unity 的标志：立方体图案和 Unity 字样](https://media.gledos.science/ggame/game/游戏引擎/Unity/logo-white.svg#only-dark){ width="220" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Unity |
> | --- | --- |
> | 类型 | 跨平台游戏引擎 |
> | 开发者 | Unity Technologies<br>Unity 中国（团结引擎） |
> | 首次发布 | 2005-06 |
> | 大陆版本 | 2019[^67cec] 中国版（后缀「c1」）[^be795] |
> |        | 2023-08-23[^nvz8n] 团结引擎 |
>
> </div>

Unity 是跨平台游戏引擎，2005年6月 首次发布，独立游戏和手机游戏常用它开发，例如《纪念碑谷》《[明日方舟](/game/明日方舟.md)》《OPUS：靈魂之橋》。[^wiki]

Unity 在大陆一直另有一套版本。最初只是在全球版上增加本地功能，版本号末尾带「c1」；2023年 改名为「团结引擎」单独发展。
2025年 起，大陆、香港和澳门不再提供全球版的 Unity 6；2026年，全球版的资源商店和大部分在线服务也对三地关闭。

## 「c1」中国版

2019年，Unity 推出中国版编辑器。[^67cec] 它的版本号末尾多出「c1」，例如「2020.3.30f1c1」，带「c1」的就是中国版。[^be795]
大陆用户即使用全球版的下载工具 Unity Hub，只要不使用大陆以外的 IP 地址，装到的仍然是中国版。[^230413]
整理全球版下载地址的 GitHub 项目「Unity, 我告诉你」提醒，安装时全程不要使用「特殊地区」的 IP，在软件里设置代理也没有用。[^230413]
要让全球版 Unity Hub 走代理，过程并不简单，例如自己写一个设置代理环境变量的启动脚本。[^L0xFv]

不少人担心中国版夹带「私货」。2020年6月，Unity 大中华区总裁张俊波答复说，中国版除了加入本土化功能，其他内容「都跟全球版一模一样」，项目也能在两个版本之间通用。[^67cec]
他说，另做一个版本，是因为国外的云平台在大陆没有落地、付款不方便，而且大陆的资源包容易被破解，需要单独的加密方案；中国版还有防沉迷工具。[^67cec]

## 团结引擎

2022年8月9日，Unity 宣布成立合资公司「Unity 中国」，负责整个大中华地区的运营，投资方有阿里巴巴、中国移动、米哈游和抖音集团等。[^61516]
Unity 保留多数股权和控制权，Unity 中国则制作产品的本地定制版本，并独家经销 Unity 的产品。[^61516]

2023年8月23日，Unity 中国发布「团结引擎」，它以 Unity 2022 LTS 为基础，主要面向小游戏和智能汽车。[^nvz8n]
除了 Windows、Android、iOS 等平台，它还能导出微信小游戏，并计划支持 [OpenHarmony](/company/华为/HarmonyOS.md) 和 AliOS。[^nvz8n]

### 水印和收费

2025年2月 左右，有个人开发者发现团结引擎导出的游戏带有水印，在 Unity 中国的问答论坛发问：是不是真的要花「大几万」才能去除水印，而且官网「根本就没提过有水印的事」。[^d9e99]
同年 4月，Unity 官方商店里专业版的年费是 18170.4 元。[^90344]

4月8日，Unity 中国公布 6月 起实行的新定价：财务规模高于 20 万美元的公司要买专业版，低于的可以免费使用个人版。[^2d485]
个人版要先通过资质认证，新用户没有认证就打包，项目从第 3 天起会显示水印。[^2d485]
全球版的 Unity 只看最近 12 个月的财务规模，[^70527] 团结引擎的公告没有写期限。

## Unity 6 在大陆和港澳下架

2025年2月16日，有用户在 V2EX 发现，大陆已经不能下载 Unity 6。[^11772]
4月7日，Unity 中国证实，Unity 6 已在大陆和港澳下架，后续版本也不再提供，由团结引擎承接。[^ec5e3]
Unity 2022 LTS 和更早的版本仍由 Unity 中国维护，进行中和已发布的项目不受影响。[^ec5e3]

Unity 中国说会「持续升级完善Unity 6的部分功能特性」，但没有说其余功能怎么办。有开发者担心，两个引擎的差距会越来越大，插件不再通用，
在大陆用 Unity 6 开发游戏也可能被追究。[^y6Z5A] Unity 论坛上也有人发文反对「强制」推广团结引擎，说团结引擎的项目无法再用标准版 Unity 打开。[^rej]

## 资源商店和在线服务关闭

2026年2月，彭博社报道，Unity 正在考虑出售 Unity 中国，目标估值超过 10 亿美元，当时还没有达成交易。[^technode]

3月，Unity 以「区域许可、分发及合规政策的更新」为由宣布，3月31日 起，大陆和港澳发行商的资源停止在全球版资源商店销售。[^disc] 受影响的资源超过 3000 个。[^lv]
三地的组织也不能再使用这个商店，连已购买的资源都无法访问，只能提前下载保存。[^disc][^u4g]

6月30日，Unity 又对三地关闭了大部分游戏在线服务，包括云存档、排行榜、多人联机、语音聊天和版本管理；广告、应用内购买和用户认证照常提供。[^unwire]
Unity 建议开发者迁移到团结引擎，但不提供自动迁移工具。[^unwire]

> [!note]+ 与蒸汽平台的比较
>
> [Steam](/game/数字分发平台/Steam.md) 的大陆特供版「蒸汽平台」刚推出时，玩家也担心，大陆账号以后只能使用蒸汽平台。
> 多年过去，它看起来可能只是为了让《CS2》《Dota 2》的完美世界服务器合规。（也可能是玩家比开发者多得多吧）

[^wiki]: *[Unity (game engine)](https://en.wikipedia.org/wiki/Unity_(game_engine))*, Wikipedia.（参照 2026-12-23）

[^67cec]: Unity China, 《[中国Unity给开发者社区的一封信 (关于登录、文档、中国版...)](https://developer.unity.cn/projects/5ef2c2a8edbc2a0020967cec)》, 中国Unity官方开发者社区, 2020-06-24.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20250412082912/https://developer.unity.cn/projects/5ef2c2a8edbc2a0020967cec)）

[^be795]: qiansumiao, 《[unity的版本号中带c1有什么不一样？](https://developer.unity.cn/ask/question/627b725cedbc2a0090ebe795)》, 中国Unity官方开发者社区, 2022-.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20240415000542/https://developer.unity.cn/ask/question/627b725cedbc2a0090ebe795)）

[^230413]: 《[Unity,我告诉你](https://github.com/UnityITellYou/UnityITellYou.github.io)》, UnityITellYou, 2022-12-27.（参照 2023-01-02, [Internet Archive](https://web.archive.org/web/20211014230413/https://github.com/UnityITellYou/UnityITellYou.github.io)）

[^L0xFv]: 高维尘埃, 《[在国内通过谷歌服务登陆UnityHub](http://www.bilibili.com/read/cv15993283)》, 哔哩哔哩, 2022-04-05.（参照 2023-01-02, [Archive Today](https://archive.is/L0xFv)）

[^61516]: Luis Visoso, 《[全新合资公司「Unity 中国」正式成立](https://unity.com/cn/blog/news/unity-forms-new-venture-to-manage-china-operations)》, Unity, 2022-08-09.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20241009161516/https://unity.com/cn/blog/news/unity-forms-new-venture-to-manage-china-operations)）

[^nvz8n]: Unity官方平台, 《[Unity全球总裁访华，携中国团队共同发布团结引擎](https://mp.weixin.qq.com/s/CRkiHHgrbrqv0nXY5_Ytow)》, 微信公众号, 2023-08-23.（参照 2023-08-25, [Archive Today](https://archive.is/nvz8n), [Internet Archive](https://web.archive.org/web/20230825075009/https://mp.weixin.qq.com/s/CRkiHHgrbrqv0nXY5_Ytow)）

[^d9e99]: songmoonyue, 《[团结引擎收费标准对个人开发者合理吗](https://developer.unity.cn/ask/question/67b99449edbc2acaebcd9e99)》, 中国Unity官方开发者社区, 2025-.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20250412085558/https://developer.unity.cn/ask/question/67b99449edbc2acaebcd9e99)）

[^90344]: [购买Unity](https://store.unity.cn/license/unity-pro-2020), Unity官方商店.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20250412090344/https://store.unity.cn/license/unity-pro-2020)）

[^2d485]: Unity技术博客, 《[团结引擎定价政策更新公告](https://developer.unity.cn/projects/67f4fa33edbc2a001ec2d485)》, 中国Unity官方开发者社区, 2025-04-08.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20250410134654mp_/https://developer.unity.cn/projects/67f4fa33edbc2a001ec2d485)）

[^70527]: [Unity Licensing and Unity Editor Software Terms for Subscribers](https://unity.com/pages/license-compliance), Unity, 2022-08-15.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20220815070527/https://unity.com/pages/license-compliance)）

[^11772]: 《[Unity 6 现在国区不让下载了](https://v2ex.com/t/1111772)》, V2EX, 2025-02-16.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20250217063109/https://v2ex.com/t/1111772)）

[^ec5e3]: Unity技术博客, 《[情况说明](https://developer.unity.cn/projects/67ee5a4bedbc2a001e9ec5e3)》, 中国Unity官方开发者社区, 2025-04-07.（参照 2025-04-12, [Internet Archive](https://web.archive.org/web/20250411133612/https://developer.unity.cn/projects/67ee5a4bedbc2a001e9ec5e3)）

[^y6Z5A]: 《[【Lee哥】感谢团结，我们终于不能用Unity 6了！ | 游戏开发](https://www.youtube.com/watch?v=EH-xUfy6Z5A)》, YouTube, 2025-04-09.（参照 2025-04-12）

[^rej]: Yu Yang, *[Rejecting Forced Adoption: A Statement Against Unity's Mandatory Promotion of “Unity China” in Mainland China](https://discussions.unity.com/t/rejecting-forced-adoption-a-statement-against-unitys-mandatory-promotion-of-unity-china-in-mainland-china/1669863)*, Unity Discussions, 2025-07-22.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222170347/https://discussions.unity.com/t/rejecting-forced-adoption-a-statement-against-unitys-mandatory-promotion-of-unity-china-in-mainland-china/1669863)）

[^technode]: Jessie Wu, *[Unity considers sale of China business, target valuation over $1 billion](https://technode.com/2026/02/25/unity-considers-sale-of-china-business-target-valuation-over-1-billion/)*, TechNode, 2026-02-25.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222170826/https://technode.com/2026/02/25/unity-considers-sale-of-china-business-target-valuation-over-1-billion/)）

[^disc]: AuroreUnity, *[A notice for Asset Store assets from publishers in Greater China](https://discussions.unity.com/t/a-notice-for-asset-store-assets-from-publishers-in-greater-china/1711108)*, Unity Discussions, 2026-03-02.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222165945/https://discussions.unity.com/t/a-notice-for-asset-store-assets-from-publishers-in-greater-china/1711108)）

[^lv]: Amber Rutherford, *[Unity Asset Store To Delist Assets From Chinese Developers](https://80.lv/articles/unity-asset-store-to-remove-assets-from-greater-china-publishers)*, 80Lv, 2026-03-04.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222170523/https://80.lv/articles/unity-asset-store-to-remove-assets-from-greater-china-publishers)）

[^u4g]: 薯泥, 《[Unity加速切分中國市場 中港澳產Asset自4月起全球商店下架](https://www.4gamers.com.tw/news/detail/77413/unity-asset-store-drops-china-hong-kong-macau-publishers)》, 4Gamers 官方網站, 2026-03-04.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222170237/https://www.4gamers.com.tw/news/detail/77413/unity-asset-store-drops-china-hong-kong-macau-publishers)）

[^unwire]: Lawton, 《[Unity 終止中港澳遊戲服務 開發商須遷移至中國本土化團結引擎](https://unwire.hk/2026/06/30/unity-gaming-services-china-hong-kong-macau-shutdown/game-channel/)》, unwire.hk, 2026-06-30.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222170708/https://unwire.hk/2026/06/30/unity-gaming-services-china-hong-kong-macau-shutdown/game-channel/)）

[^logo]: 《[File:Unity 2021.svg](https://commons.wikimedia.org/wiki/File:Unity_2021.svg)》, Wikimedia Commons.（参照 2026-12-23）
