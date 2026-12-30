---
title: Zoom
description: "Zoom 是美国的视频会议软件，2019年9月 在大陆被封锁，2019年11月 恢复。2020 年，公民实验室发现部分会议密钥经大陆服务器分发，Zoom 又应大陆政府要求关闭三场六四纪念会议，8 月停止大陆直销。"
date: "2026-12-28T00:00:18"
dateCreated: "2023-01-30T12:40:50"
banner:
  scene: full-zoom
---

## 简介

> [!summary inline end]+ Zoom
>
> ![Zoom 标志](https://media.gledos.science/ggame/ShareX/software_Zoom_Logo_2022.svg){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Zoom |
> | --- | --- |
> | 类型 | 视频会议软件 |
> | 开发者 | Zoom Video Communications |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux<br>:material-android: Android<br>:material-apple-ios: iOS |
> | 官网 | [zoom.us](https://zoom.us) |
> | 大陆访问 | 2019-09-09 封锁 |
> | | B(2019-11-17)-> 恢复 |
> | 大陆直销 | 2020-08-23 停止 |
> | GFW 状态 | [](https://en.greatfire.org/https/zoom.us "GreatFire，2026-12-27 查询"){.gfw-ok} not blocked |
>
> </div>

Zoom Meetings 是 Zoom Video Communications 开发的专有视频会议软件。免费方案最多 100 人同时参与，每场限时 40 分钟；付费的最高级方案最多 1000 人同时参与，会议可长达 30 小时。[^wiki]

2019冠状病毒病疫情期间，远程工作、远程教育和在线社交的需求大增，Zoom 成为 2020 年全球下载量第五的手机应用，达 4 亿 7730 万次。[^wiki]

## 2019 年的封锁

2019年9月8日，大陆用户开始反映无法使用 Zoom，第二天早上 Zoom 被封锁。[^tn]
9月10日（美国时间），Zoom 确认官网、会议和网络研讨会在大陆无法访问，原因是无法连接大陆当地的 DNS。[^status]

据 Zoom 事后的说明，这次关停没有预警。为了恢复服务，Zoom 的 CEO 等人 10 月在大陆会见政府部门，提出了一份「整改计划」，内容包括执行大陆的实名制和数据本地化要求，并在大陆设立法律实体。
计划里也写到，Zoom 此前已经按照大陆法律关闭了某些政治、宗教和色情会议。另有一些措施没有执行，例如与大陆的合作伙伴开发分析会议内容的技术，用来识别、举报和关闭违法会议。
2019年11月17日，Zoom 恢复访问。[^dec]

GreatFire 在 2026年12月27日 的检测显示，Zoom 首页 https://zoom.us 在大陆可以访问，近期 11 次有效检测都正常。同域名测试过的 120 个网址情况不一，107 个时通时断，9 个可以访问，1 个被封锁，3 个没有结论。[^gf]

## 使用大陆服务器

2020年4月3日，「公民实验室」发布了对 Zoom 通讯的研究，认为 Zoom 自创的加密方案有明显的弱点：[^mfryo]

1.  Zoom 的文档称使用 AES-256 加密，实际上每场会议只使用一个 AES-128 密钥，并采用 ECB 模式。

    ECB (Electronic codebook) 加密会保留原文中的规律，存在明显的漏洞。

2.  即使所有的会议参与者都在大陆之外，Zoom 的加密密钥有时还是会从大陆的服务器分发出去。
    在一次美国和加拿大用户之间的测试中，密钥来自一台似乎位于北京的服务器。

    这令人担忧，因为 Zoom 在法律上可能有义务向大陆当局披露这些密钥。

    报告还说，Zoom 把数据移交给政府时会不会告知用户，目前未知。[^mfryo]

大陆的《[国家情报法](../rule/普通法律/中华人民共和国国家情报法.md)》第七条规定，任何组织和公民都应当依法支持、协助和配合国家情报工作，「保守所知悉的国家情报工作秘密」。[^qbf]
当时施行的 2014 年版《[反间谍法](../rule/普通法律/中华人民共和国反间谍法.md)》规定，国家安全机关调查间谍行为、收集证据时，有关组织应当如实提供，不得拒绝；任何公民和组织都应当「保守所知悉的有关反间谍工作的国家秘密」，泄露的处十五日以下行政拘留，构成犯罪的追究刑事责任。[^fjd14]
因此，如果 Zoom 按这些法律披露了密钥，可能不能向外界告知自己的披露行为。

Zoom 在 4月3日 当天回应说，疫情期间紧急扩容时，误把两个大陆数据中心加入了备用服务器的白名单，境外用户在极有限的情况下可能连接到那里，现已移除。Zoom 也承认加密设计可以做得更好。[^resp]

## 禁止大陆用户使用

### 关闭六四纪念会议

2020年5月31日，六四事件的学生领袖周锋锁用 Zoom 举办六四 31 周年纪念会议，约 250 人参加。6月7日，他使用的账号显示已被关闭。李卓人的账号也在 5 月下旬被关闭。[^axios]

6月11日，Zoom 发布声明说，5 月和 6 月 月初收到大陆政府的通知，有人要用 Zoom 举办四场大型、公开的六四纪念会议。大陆政府称活动在大陆违法，要求 Zoom 终止这些会议和主持人账号。[^iopaw]

Zoom 没有干预其中一场，因为没有来自大陆的参会者。有两场，Zoom 通过元数据（比如 IP 地址）证实有大量参会者来自大陆。第四场还没有举办，但该账号之前的会议有大陆参会者。
当时 Zoom 无法只屏蔽某个地区的参会者，因此决定结束后三场会议，并暂停或终止了相关的主持人账号。
这几个账号一个在香港，两个在美国，声明发布时已经解封。声明提到的当事人是李卓人、王丹和周锋锁。[^iopaw]

Zoom 表示：「未来，Zoom 将避免来自中国政府的请求影响到中国大陆以外的任何用户。」同时，Zoom 准备开发按地理位置移除或阻止参会者的技术，用来执行当地政府的要求。[^iopaw]

之后 Zoom 受到了调查。2020年6月，Zoom 收到纽约东区联邦检察官办公室的大陪审团传票，内容涉及 Zoom 与大陆政府的往来，以及对六四纪念会议的处理。7 月，加州北区联邦检察官办公室和美国证券交易委员会也发出传票，要求提供安全和隐私方面的资料，包括 Zoom 的加密、相关声明，以及使用量数据的计算和披露。其中加州北区的传票还问到 Zoom 员工与大陆政府代表的接触，以及外国政府对美国用户相关政策的影响。[^dec]

### 美国指控大陆员工

2020年12月18日，美国司法部公布了对大陆人员 Xinjiang Jin（又名 Julien Jin）的指控，罪名是合谋实施跨州骚扰，以及非法合谋转移身份识别信息。司法部称，Jin 负责与大陆执法和情报部门联络，与他人合谋终止了至少四场六四纪念会议。[^doj]
新闻稿没有写出公司的名字，只称「Company-1」。Zoom 当天承认，被指控的是自己在大陆的前员工。[^dec]

指控书说，同谋者冒用他人名义注册账号，伪造会议涉及恐怖主义、煽动暴力和儿童色情的证据，Jin 再用这些证据说服美国的高管关闭会议和账号。
Jin 还被指向大陆政府提供境外用户的 IP 地址、姓名和邮箱。公布指控时，Jin 未被美国羁押。司法部注明，这些都是指控，定罪之前应推定无罪。[^doj]

Zoom 当天说，已经解雇这名员工。Zoom 在 6 月的声明里说「我们并未向中国政府提供任何用户信息或会议内容」，这时改称该员工向大陆当局提供过少量个人用户的数据，还可能提供过一场六四纪念会议的信息。除了不到十名个人用户，Zoom 不认为还有大陆以外的用户数据交给了大陆政府，但调查尚未结束。[^iopaw][^dec]

### 停止直销

2020年5月，Zoom 在大陆只允许企业客户注册，免费用户不能主持会议，但可以加入企业客户发起的会议。
8 月，Zoom 宣布从 8月23日 起停止在大陆直接销售，只通过合作伙伴销售。大陆用户仍然可以参加 Zoom 会议。[^jm]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Keybase](../serviceprovider/Keybase.md)

[^wiki]: 《[Zoom](https://zh.wikipedia.org/wiki/Zoom_(軟體))》, 维基百科.（参照 2026-12-27）

[^tn]: Emma Lee, *[China blocks US video-conferencing tool Zoom](https://technode.com/2019/09/09/china-blocks-us-video-conferencing-tool-zoom/)*, TechNode, 2019-09-09.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227143050/https://technode.com/2019/09/09/china-blocks-us-video-conferencing-tool-zoom/)）

[^status]: *[Issues starting/joining meetings and visiting the Zoom website in China](https://status.zoom.us/incidents/xbmxyfpnv4jq)*, Zoom Status, 2019-11-17.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227143115/https://www.zoomstatus.com/incidents/xbmxyfpnv4jq)）

[^dec]: *[Our Perspective on the DOJ Complaint](https://blog.zoom.us/our-perspective-on-the-doj-complaint/)*, Zoom Blog, 2020-12-18.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20220114202417/https://blog.zoom.us/our-perspective-on-the-doj-complaint/)）

[^gf]: *[Is https://zoom.us blocked in mainland China?](https://en.greatfire.org/https/zoom.us)*, GreatFire, 2026-12-27.（参照 2026-12-27）

[^mfryo]: Bill Marczak, John Scott-Railton, *[Move Fast and Roll Your Own Crypto: A Quick Look at the Confidentiality of Zoom Meetings](https://citizenlab.ca/2020/04/move-fast-roll-your-own-crypto-a-quick-look-at-the-confidentiality-of-zoom-meetings/)*, Citizen Lab Research Report No. 126, University of Toronto, 2020-04-03.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20230118185220/https://citizenlab.ca/2020/04/move-fast-roll-your-own-crypto-a-quick-look-at-the-confidentiality-of-zoom-meetings/)）

[^qbf]: 《[中华人民共和国国家情报法](http://www.npc.gov.cn/zgrdw/npc/xinwen/2018-06/12/content_2055873.htm)》, 中国人大网, 2018-06-12.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227154647/http://www.npc.gov.cn/zgrdw/npc/xinwen/2018-06/12/content_2055873.htm)）

[^fjd14]: 新华社, 《[中华人民共和国反间谍法（主席令第十六号）](https://www.gov.cn/zhengce/2014-11/01/content_2775484.htm)》, 中国政府网, 2014-11-01.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20261227154657/https://www.gov.cn/zhengce/2014-11/01/content_2775484.htm)）

[^resp]: Eric S. Yuan, *[Response to Research From University of Toronto’s Citizen Lab](https://blog.zoom.us/response-to-research-from-university-of-torontos-citizen-lab/)*, Zoom Blog, 2020-04-03.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20210105130231/https://blog.zoom.us/response-to-research-from-university-of-torontos-citizen-lab/)）

[^axios]: Bethany Allen-Ebrahimian, *[Zoom closed account of U.S.-based Chinese activist “to comply with local law”](https://www.axios.com/zoom-closes-chinese-user-account-tiananmen-square-f218fed1-69af-4bdd-aac4-7eaf67f34084.html)*, Axios, 2020-06-10.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201231175229/https://www.axios.com/zoom-closes-chinese-user-account-tiananmen-square-f218fed1-69af-4bdd-aac4-7eaf67f34084.html)）

[^iopaw]: Zoom, 《[完善我们的政策，继续实现全球协作](https://blog.zoom.us/zh/improving-our-policies-as-we-continue-to-enable-global-collaboration/)》, Zoom Blog, 2020-06-11.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200809105730/https://blog.zoom.us/zh/improving-our-policies-as-we-continue-to-enable-global-collaboration/)）

[^doj]: *[China-Based Executive at U.S. Telecommunications Company Charged with Disrupting Video Meetings Commemorating Tiananmen Square Massacre](https://www.justice.gov/opa/pr/china-based-executive-us-telecommunications-company-charged-disrupting-video-meetings)*, U.S. Department of Justice, 2020-12-18.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20250119120014/https://www.justice.gov/opa/pr/china-based-executive-us-telecommunications-company-charged-disrupting-video-meetings)）

[^jm]: 林北辰, 《[Zoom在中国暂停直销，转由第三方提供服务](https://m.jiemian.com/article/4773522.html)》, 界面新闻.（参照 2026-12-27, [Archive Today](https://archive.today/2026.12.27-143804/https://m.jiemian.com/article/4773522.html "https://archive.today/Y7KdD")）

[^logo]: 《[File:Zoom_Logo_2022.svg](https://commons.wikimedia.org/wiki/File:Zoom_Logo_2022.svg)》, Wikimedia Commons.（参照 2026-12-27）
