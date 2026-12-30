---
title: 电子护照
description: "健康码、行程码等报告健康状况的电子凭证。收录健康码演示、Fuck闽政通、trip-card、爱上健康宝等第三方模拟器，以及模拟索引的 GitHub 账号被封锁、通信行程卡下线、粤康码停止部分服务等经过。"
date: "2026-12-30T13:18:37"
search_aliases: [健康码, 行程码, 行程卡, 粤康码]
dateCreated: "2022-10-09T11:41:32"
banner:
  scene: full-e-passport
---

这里的「电子护照」指「健康码」「行程码」等报告实时健康状况的电子凭证。

> [!context]- 背景说明：健康码
>
> 健康码是新冠疫情期间大陆使用的手机凭证，一般分绿、黄、红三种颜色，代表不同的疫情风险程度，进入公共场所要出示。[^c88162][^jm2]

## 条目清单

+   [健康码演示](Health_Code_Demo.md)：能模拟各地健康码的 Android 应用，2021年1月 被举报后下架，开发者被采取刑事强制措施。
+   [Fuck闽政通](FuckMinZhengTong.md)：生成福建省八闽健康码的 Android 应用，2021年1月 作者删除仓库并道歉。

## 各地健康码名称

2020年3月16日，知乎专栏作者「智慧收银」整理了当时各地健康码的名称：

> [!quote]- 各地健康码称呼（34）[^NNhP5]
>
> +   北京——北京健康宝
> +   天津——津心办天津健康码
> +   河北省——防疫健康信息码
> +   山西省——山西健康码
> +   内蒙古自治区——防疫健康信息码
> +   辽宁省——防疫健康信息码
> +   吉林省——防疫健康信息码
> +   黑龙江省——防疫健康信息码
> +   上海——随申码
> +   江苏省——苏康码（苏州：苏城码）
> +   浙江省——健康码（各市会在健康码前加城市名称，如：杭州健康码）
> +   安徽省——安康码
> +   福建省——防疫健康信息码
> +   江西省——赣通码
> +   山东省——山东电子健康通行卡
> +   河南省——河南健康码
> +   湖北省——湖北健康码
> +   湖南省——防疫健康信息码
> +   广东省——防疫健康信息码
> +   广西壮族自治区——广西健康码
> +   海南省——海南健康码
> +   重庆——渝康码
> +   四川省——四川健康码
> +   贵州省——贵州健康码
> +   云南省——云南健康码
> +   西藏自治区——防疫健康信息码
> +   陕西省——防疫健康信息码（西安：西安一码通，其他各市：防疫健康信息码）
> +   甘肃省——甘肃复工卡
> +   青海省——防疫健康信息码
> +   宁夏回族自治区——防疫健康信息码
> +   新疆维吾尔自治区——防疫健康信息码
> +   台湾省——防疫健康信息码
> +   香港特别行政区——防疫健康信息码
> +   澳门特别行政区——防疫健康信息码

## 第三方模拟器

除了官方的健康码，还有个人开发者用 Android 或网页技术制作模拟器。
不过这么做可能会被追究寻衅滋事罪，[健康码演示](Health_Code_Demo.md) 的开发者就因涉嫌这一罪名，被采取刑事强制措施。[^c88162]
所以 2022 年出现了通过 Telegram 或 ProtonMail 联系、用 USDT 交易的商业化模拟器。

2022年1月12日，杭州市西湖区警方通报了另一起案件：29 岁的李某某制作了一个网站，能显示高仿的杭州健康码。网站已关停，李某某被公安机关控制。[^nfzm]
1月24日，《南方周末》记者看到 GitHub 上仍有模拟北京、山东、福建、江苏等地健康码的程序。记者向 GitHub 投诉，截至发稿没有得到答复。[^nfzm]

### trip-card {: data-search-aliases="通信大数据行程卡模拟, 行程卡模拟" }

> [!summary inline end]+ trip-card
>
> <div markdown=1 class="infobox">
>
> | 名称 | trip-card<br>通信大数据行程卡模拟 |
> | --- | --- |
> | 类型 | 行程卡模拟器 |
> | 平台 | 网页 |
> | GitHub Pages | 2022-03-10 或更早被删除[^c4bc27] |
>
> </div>

trip-card 是 ilovexjp 制作的通信大数据行程卡模拟网页，手机号和途经地点都可以修改。[^gh]

2022年3月10日，作者在新建的 GitHub 仓库里写道：「原来的 GitHub Pages 被 GitHub 以违反 TOS 为理由删掉了」。[^c4bc27]
网页改由 Netlify 托管，备份放在仓库的 Release 里。[^c4bc27][^gh]
2022年7月17日，作者又加上了 Cloudflare 托管的网址。[^ca343]

2022年11月16日，作者的 GitHub 账号整体遭到封锁，[^gh_ilovexjp][^c689723] 经过见 [健康码模拟索引被 GitHub 封锁](#健康码模拟索引被-github-封锁)。
如今这个仓库已经打不开，[^c4bc27] Cloudflare 上的网页只显示「网页 Demo 已迁移」，请用户前往作者的索引页面。[^demo]

### 爱上健康宝 {: data-search-aliases="dc.android.covid19" }

> [!summary inline end]+ 爱上健康宝
>
> <div markdown=1 class="infobox">
>
> | 名称 | 爱上健康宝 |
> | --- | --- |
> | 类型 | 健康码模拟器 |
> | 平台 | :material-android: Android |
> | 包名 | dc.android.covid19 |
> | 源代码 | 作者已删除，复刻的仓库被 GitHub 禁用[^health] |
>
> </div>

爱上健康宝是一款模拟健康码的开源 Android 应用，包名为 dc.android.covid19。
作者删除了自己的仓库，时间不明，他人复刻的仓库也被 GitHub 以违反服务条款为由禁用。2022年10月9日 时，打开 ilovexjp/health 仓库只能看到下面的提示：

> [!quote]+ This repository has been disabled.[^health]
>
> Access to this repository has been disabled by GitHub Staff due to a violation of GitHub's terms of service. If you are the owner of the repository, you may reach out to GitHub Support for more information.

2022年11月16日，ilovexjp 的 GitHub 账号整体遭到封锁。[^gh_ilovexjp][^c689723] 如今这个仓库的页面也已经打不开。[^health]

## 健康码模拟索引被 GitHub 封锁

health-code-index 是 ilovexjp 制作的健康码、行程卡模拟索引网页，[^readme][^c689723] 收录了北京、广东、四川、河南、湖北、湖南等地的模拟健康码。[^c689723]
说明里写道：「GitHub 曾以违反 TOS（服务条款）为由删除我们的仓库及 GitHub Pages，所以目前源码只放在 Releases 中」。[^readme]

2022年11月16日，作者在 Telegram 频道说，项目的 GitHub 账号 ilovexjp 整体遭到封锁，GitHub 给出的理由是「a violation of our Terms of Service」（违反服务条款），当时还没有回应查询请求。[^gh_ilovexjp][^c689723]
次日，作者说，未压缩的代码已在 Codeberg 公开，还请使用 Netlify 版网页的人迁移到 Cloudflare 版。[^tg32]
11月21日，作者声明项目没有任何收费服务，只接受自愿捐赠，「收费提供本项目代码的都是骗子」。[^tg34]

## 官方服务停止

2022年12月7日，国务院联防联控机制综合组发布通知，除养老院、医疗机构、中小学等特殊场所外，不再查验健康码，也不再对跨地区流动人员查验健康码。[^gov]
重要机关、大型企业和一些特定场所，可以由属地自行确定防控措施。[^gov]

2022年12月12日 0时，「通信行程卡」的官方微信公众号发布了下线公告：[^ifeng]

> [!quote]+ 关于下线“通信行程卡”服务的公告[^YVr8g]
>
> 为深入贯彻党中央、国务院关于进一步优化新冠肺炎疫情防控措施，科学精准做好防控工作的决策部署，根据国务院联防联控机制综合组有关要求，12月13日0时起，正式下线“通信行程卡”服务。“通信行程卡”短信、网页、微信小程序、支付宝小程序、 APP等查询渠道将同步下线。
>
> 特此公告。

2023年2月 中旬，粤康码发布服务公告：

> [!quote]+ 粤康码服务公告[^c68898]
>
> 按照国家新冠病毒感染防控政策措施优化调整要求，抗原自测、老幼助查、健康申报、电子证照、防疫工作台服务将于 2023 年 2 月 16 日11 时起停止服务。自服务上线以来，我们按照《[中华人民共和国数据安全法](../../rule/普通法律/中华人民共和国数据安全法.md)》《[中华人民共和国个人信息保护法](../../rule/普通法律/中华人民共和国个人信息保护法.md)》等法律法规有关规定，采取严格的技术和管理措施，依法依规保障个人信息安全。停止以上服务后，我们将按照有关法律法规规定，彻底删除、销毁服务相关所有数据，切实保障个人信息安全。

据 2月16日 的报道，「码面」，即健康码本身，没有受到影响，仍然能够使用，核酸检测记录、疫苗接种信息查询等功能也将照常使用。
电子证照只是关闭了粤康码里的入口，在粤省事等平台上仍可使用。[^c80661]

据界面新闻 2023年2月20日 报道，记者咨询了 30 个省级行政区，绝大多数表示还不清楚会怎样处理健康码和其中的个人信息。
杭州市疫情防控指挥部有关人士说，浙江省有关部门正在起草停止服务的方案，但停止时间还没有确定。[^jm2]

## 绿码「重出江湖」的流言

2023年12月1日，正值呼吸道疾病高发，有网友发图称，下线近一年的「绿码」在个别城市重现，图中是四川天府健康通和广东的粤康码。[^LGKL9]
广州市长热线的工作人员说，自己查询时也能看到绿码，「(疫情)已经过去了，没有事」。[^LGKL9]

实际情况是一些地区的健康码一直没有下线。
2023年12月1日，广州有市民在粤省事里仍能查到粤康码的绿码，网友的图片里，天府健康通也显示绿码。[^LGKL9]
顶端新闻称，粤康码早在 2023年2月16日 就已下线。[^LGKL9] 但当时停止的是抗原自测、健康申报等部分服务，[^c68898] 码面尚未下线。[^c80661]
2023年2月，四川省防疫指挥部曾表示，暂时没有收到天府健康通是否停止使用的消息。[^jm2]
河南健康码则已经停用，在支付宝查询时会显示「您访问的应用河南健康码已停止服务」。[^LGKL9]

[^c88162]: 马剑, 《[假“健康码”背后藏了什么“鬼”？](http://www.xinhuanet.com/2021-01/15/c_1126988162.htm)》, 新华网, 2021-01-15.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220525125004/http://www.xinhuanet.com/2021-01/15/c_1126988162.htm)）

[^jm2]: 赵孟, 《[健康码何去何从？多省份调整使用功能，浙江正起草停止服务方案](https://www.jiemian.com/article/8935165.html)》, 界面新闻, 2023-02-20.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20230227040851/https://www.jiemian.com/article/8935165.html)）

[^NNhP5]: 智慧收银, 《[各地健康码称呼](https://zhuanlan.zhihu.com/p/113553181)》, 知乎专栏, 2020-03-16.（参照 2026-12-29, [Archive Today](https://archive.today/2022.10.09-035337/https://zhuanlan.zhihu.com/p/113553181 "https://archive.today/NNhP5")）

[^nfzm]: 海阳, 《[健康码伪造案再现杭州：危险的“炫技”](https://new.qq.com/omn/20220127/20220127A00F8X00.html)》, 南方周末／腾讯新闻, 2022-01-27.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220819202153/https://new.qq.com/omn/20220127/20220127A00F8X00.html)）

[^gh]: ilovexjp, 《[ilovexjp/trip-card: 通信大数据行程卡模拟](https://github.com/ilovexjp/trip-card)》, GitHub, 2022-03-10.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220525211655/https://github.com/ilovexjp/trip-card)）

[^c4bc27]: ilovexjp, *[Update README.md · kloudmuka/trash@5a4bc27](https://github.com/kloudmuka/trash/commit/5a4bc27)*, GitHub, 2022-03-10.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043805/https://github.com/kloudmuka/trash/commit/5a4bc27)）附言：原仓库 ilovexjp/trip-card 已打不开，这里链接的是同一个提交在复刻仓库里的页面。

[^ca343]: ilovexjp, *[Update README.md · kloudmuka/trash@65ca343](https://github.com/kloudmuka/trash/commit/65ca343)*, GitHub, 2022-07-17.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043806/https://github.com/kloudmuka/trash/commit/65ca343)）附言：原仓库 ilovexjp/trip-card 已打不开，这里链接的是同一个提交在复刻仓库里的页面。

[^demo]: 《[网页 Demo 已迁移](https://tripcard.pages.dev)》, ilovexjp.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043806/https://tripcard.pages.dev/)）

[^health]: *[ilovexjp/health](https://github.com/ilovexjp/health)*, GitHub.（参照 2022-10-09）附言：2026-12-29 查看时，页面已打不开。

[^readme]: *[health-code-index](https://github.com/Capedvilla/health-code-index)*, GitHub.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043918/https://github.com/Capedvilla/health-code-index)）附言：原仓库 ilovexjp/health-code-index 已打不开，这里链接的是 Capedvilla 账号下的复刻。

[^c689723]: 既要又要还要, 《[【立此存照】反抗极端防疫的“健康码模拟”项目遭Github官方封禁](https://chinadigitaltimes.net/chinese/689723.html)》, 中国数字时代, 2022-11-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20221117100427/https://chinadigitaltimes.net/chinese/689723.html)）

[^gh_ilovexjp]: ilovexjp, 「[早些时候，项目的 GitHub 账号 ilovexjp 整体遭到封锁……](https://t.me/gh_ilovexjp/31)」, Telegram, 2022-11-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20221116152328/https://t.me/s/gh_ilovexjp/31)）

[^tg32]: ilovexjp, 「[陕西一码通模拟 现在可用……](https://t.me/gh_ilovexjp/32)」, Telegram, 2022-11-17.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043849/https://t.me/gh_ilovexjp/32)）

[^tg34]: ilovexjp, 「[项目没有任何“收费服务”，只接受 自愿捐赠……](https://t.me/gh_ilovexjp/34)」, Telegram, 2022-11-21.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043930/https://t.me/gh_ilovexjp/34)）

[^gov]: 国务院应对新型冠状病毒肺炎疫情联防联控机制综合组, 《[关于进一步优化落实新冠肺炎疫情防控措施的通知](https://www.gov.cn/xinwen/2022-12/07/content_5730443.htm)》, 中国政府网, 2022-12-07.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20221208215717/http://www.gov.cn/xinwen/2022-12/07/content_5730443.htm)）

[^ifeng]: 《[别了！通信行程卡](https://news.ifeng.com/c/8LfSGDcfyjV)》, 中国新闻网／凤凰网, 2022-12-12.（参照 2026-12-30）

[^YVr8g]: 通信行程卡, 《[关于下线“通信行程卡”服务的公告](https://mp.weixin.qq.com/s/7F_RwN1Hmx9Rk4im_yNcyA)》, 微信公众号, 2022-12-12.（参照 2026-12-29, [Archive Today](https://archive.today/2022.12.11-162903/https://mp.weixin.qq.com/s/7F_RwN1Hmx9Rk4im_yNcyA "https://archive.today/YVr8g")）附言：存档页显示的「2022-12-11 16:00」是 UTC，合北京时间 12月12日 0时。

[^c68898]: 卢祥勇, 《[一省级健康码公告：多项服务将停止，数据彻底销毁](https://www.nbd.com.cn/articles/2023-02-14/2668898.html)》, 每经网, 2023-02-14.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20230214150359/https://www.nbd.com.cn/articles/2023-02-14/2668898.html)）附言：每经网分段引述公告，末句写作「粤康码将按照有关法律法规规定」。

[^c80661]: 张雯, 《[粤康码将关闭健康申报等服务入口 电子证照、核酸检测记录、疫苗接种信息查询等功能仍将正常使用](https://www.jiaoling.gov.cn/zzzs/bmdt/content/mpost_2480661.html)》, 蕉岭县人民政府门户网站, 2023-02-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20240202082136/https://www.jiaoling.gov.cn/zzzs/bmdt/content/mpost_2480661.html)）

[^LGKL9]: 张逸菲, 《[呼吸道传染高发期，有城市“绿码”被曝重出江湖？工作人员回应](https://www.guancha.cn/politics/2023_12_01_717627.shtml)》, 顶端新闻／观察者网, 2023-12-01.（参照 2026-12-29, [Archive Today](https://archive.today/2023.12.03-073015/https://www.guancha.cn/politics/2023_12_01_717627.shtml "https://archive.today/LGKL9")）
