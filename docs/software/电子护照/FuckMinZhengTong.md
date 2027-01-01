---
title: Fuck闽政通
description: "快速生成福建省八闽健康码的 Android 应用。2021年1月，网友举报健康码演示时也附上了它的 GitHub 仓库。作者称得知有人尝试滥用后删除了仓库，随后发布道歉公告，并请求重新上传代码的人删除。"
teaser: "生成福建省八闽健康码的应用，2021年1月 作者删除仓库并道歉。"
date: "2026-12-30T13:18:37"
search_aliases: [FuckMinZhengTong, FuckMZT, 八闽健康码]
tags:
- github
dateCreated: "2021-01-16T15:21:15"
banner:
  scene: full-fuck-minzhengtong
---

## 简介

> [!summary inline end]+ Fuck闽政通
>
> ![Fuck闽政通的图标](https://media.gledos.science/ggame/software/电子护照/FuckMinZhengTong/logo.jxl){ id="fnref:logo" width="120" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Fuck闽政通<br>FuckMinZhengTong<br>FuckMZT |
> | --- | --- |
> | 类型 | 健康码模拟器 |
> | 开发者 | ShirosakiMieru |
> | 平台 | :material-android: Android<br>网页 |
> | 首次发布 | 2020-10-19[^readme] |
> | 源代码 | 作者已从 GitHub 删除[^hcd_fmzt] |
>
> </div>

Fuck闽政通是一款 Android 应用，2020年10月19日 发布 1.0.0 版，用来快速生成福建省的八闽健康码，另有网页版。
姓名和身份证号由用户自己填写，生成的健康码不支持扫描。应用的数据都存在本机，网页版则要把姓名和身份证号填进网址。[^readme]

软件说明写道，福建省强制推行闽政通 APP，用来验证省内的健康码，不认支付宝等全国健康码。
说明还说，闽政通启动慢，索求大量权限，又经常掉登录，需要健康码时要重新登录，造成人群拥堵。[^readme]
作者后来在公告里说，这款软件只是个静态页面，一开始只是想吐槽闽政通启动缓慢，主要还是方便自己展示健康码。[^hcd_fmzt]

## 作者删除仓库并道歉

2021年1月11日，[健康码演示](Health_Code_Demo.md) 被网友举报。当晚豆瓣小组的举报帖也附上了 Fuck闽政通 的 GitHub 仓库，说是「伪造 闽政通APP 的项目地址」。[^db]
1月12日 早上，仓库还列在作者的 GitHub 主页上，[^hcd_fmzt_d] 随后由作者删除，作者说是因为得知有人尝试滥用。[^hcd_fmzt]

2021年1月13日，作者 ShirosakiMieru 在原来的网址上放了一份公告：

> [!quote]+ 作者的公告[^hcd_fmzt]
>
> 我是FuckMZT的作者
>
> 很抱歉没有在第一时间出面说明，在得知有人尝试滥用后，我第一时间就删除了仓库，以避免更严重的后果。但仓库内容已经被部分用户下载出去并重新上传了，我也只能尽量联系他们进行删除。
>
> 这个软件一开始只是想吐槽闽政通APP启动缓慢，福建省部分地区不认全国的健康码，
>
> 因为我自己也是绿码，每次开健康码的软件速度很慢，于是我就自己开发了这个软件，主要还是方便自己展示，毕竟一堆人挤在一起开健康码也是有安全隐患。我并没有任何想要对抗国家防疫措施的意思。
>
> 这个项目也没有什么人气，所以下载量基本是0。
>
> 但当时实在过于天真，没有考虑到会被滥用的情况。
>
> 目前在其他地方出现的一些不合适的言论均不是本人发布，也不代表我的意愿。我本人非常支持国家抗疫举措，如果公安机关需要调查，本人必全力配合。
>
> 也希望复制本项目的用户尽快删除。
>
> 如果是闽政通的开发人员，麻烦您将首页换个样式就好了，这个软件只是个静态页面，不具备更新的功能。
>
> 最后很抱歉给大家带来这么多的麻烦，也向各位在疫情一线进行抗疫的英雄们深深的鞠一个躬。

为了防止把事情闹大，作者请求备份、分发代码的人将其移除。
2021年1月14日，作者向另外两个复刻了代码的仓库提交 Pull Request，标题是「我是FuckMZT的作者，希望您能删除此仓库」。[^c51125][^c51116]
其中 kimjongum 在 1月22日 关闭了请求，没有删除仓库。[^c51125] 给 ZenithNUC 的请求，到 2022年4月22日 仍没有处理。[^c51116]

不过，作者发布公告后还是关闭了 Twitter 账号和个人网站，GitHub 上也不再公开仓库。
GitHub 主页在 2021年1月12日 早上显示有 23 个仓库，[^hcd_fmzt_d] 如今账号仍可打开，但已没有公开的仓库。[^now]

## 对作者的指控

2021年1月11日 的豆瓣帖说，有人在 GitHub 上传「伪造健康码的APP」，「还有人star做了一个福建版的」，随后列出健康码演示和 Fuck闽政通 两个仓库。[^db]
微信公众号「程序员的那些事」转述一份 2020年10月 的帖子截图，说有人在健康码演示的基础上开发了另一个「福建版」应用，已经打不开了，没有写出它的名字。[^mde]

2021年1月13日，一名 Twitter 用户说，把软件编译发布到应用市场的不是原作者本人，但一些人却恶意地指控作者。
据这名用户所说，原作者已经删除代码、发布声明，却仍在知乎被人肉搜索，还有人「强行加上自己的很多恶意臆测」。[^hcd_fmzt_k]

作者在 1月14日 的请求中附上了另一份公告，说自己没有在其他地方发布过软件：「另一个在谷歌市场上 上传的作者并不是我，另外那个健康码生成的软件也不是我开发的，我也不认识他」。[^files]
对于这款软件是不是伪造健康码、会不会躲过检查，作者在公告里回答「可能算是」：只是随便看一眼的检查确实可能躲过，但遇到扫描就没有办法。
作者还说，它没有技术含量，「只是把健康码页面保存以后，套一个webview上去」。[^files]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [电子护照](index.md)
> +   [健康码演示](Health_Code_Demo.md)

[^readme]: ShirosakiMieru, *[FuckMinZhengTong/readme.md](https://github.com/kimjongum/FuckMinZhengTong/blob/master/readme.md)*, GitHub, 2020-12-28.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210116123508/https://github.com/kimjongum/FuckMinZhengTong/blob/master/readme.md)）

[^hcd_fmzt]: ShirosakiMieru, *[FuckMinZhengTong](https://github.com/ShirosakiMieru/FuckMinZhengTong/)*, GitHub, 2021-01-13.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210113154030/https://github.com/ShirosakiMieru/FuckMinZhengTong/)）

[^db]: 衬里, 《[Github上有人上传伪造健康码的APP，希望大家帮忙举报](https://www.douban.com/group/topic/207950201/)》, 豆瓣小组, 2021-01-11.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210114032549/https://www.douban.com/group/topic/207950201/)）

[^hcd_fmzt_d]: *[ShirosakiMieru](https://github.com/ShirosakiMieru)*, GitHub.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210111224414/https://github.com/ShirosakiMieru)）

[^c51125]: ShirosakiMieru, 《[我是FuckMZT的作者，希望您能删除此仓库 Pull Request #1 · kimjongum/FuckMinZhengTong](https://github.com/kimjongum/FuckMinZhengTong/pull/1)》, GitHub, 2021-01-14.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220422051125/https://github.com/kimjongum/FuckMinZhengTong/pull/1)）

[^c51116]: ShirosakiMieru, 《[我是FuckMZT的作者，希望您能删除此仓库 Pull Request #1 · ZenithNUC/FuckMinZhengTong](https://github.com/ZenithNUC/FuckMinZhengTong/pull/1)》, GitHub, 2021-01-14.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220422051116/https://github.com/ZenithNUC/FuckMinZhengTong/pull/1)）

[^now]: *[ShirosakiMieru Repositories](https://github.com/ShirosakiMieru?tab=repositories)*, GitHub.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043119/https://github.com/ShirosakiMieru?tab=repositories)）

[^mde]: 程序员的那些事, 《[程序员中的败类！“健康码演示”App开发者被抓](https://www.mdeditor.tw/pl/g60J)》, MdEditor, 2021-01-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210116115426/https://www.mdeditor.tw/pl/g60J)）附言：这是转载页，日期是转载的日期。

[^hcd_fmzt_k]: phoenixlzx, 「[关于前段时间伪造健康码的事情有一些隐情。将 app 编译发布到应用市场的并非原作者本人……](https://twitter.com/phoenixlzx/status/1349380521290125313)」, Twitter, 2021-01-13.（参照 2026-12-29, [Archive Today](https://archive.today/2021.01.16-120515/https://webcache.googleusercontent.com/search?q=cache:qN0klY1h3y8J:https://twitter.com/FLYEMOJ1#25% "https://archive.today/9N8Jv")）

[^files]: ShirosakiMieru, 《[我是FuckMZT的作者，希望您能删除此仓库 Pull Request #1 Files changed](https://github.com/kimjongum/FuckMinZhengTong/pull/1/files)》, GitHub, 2021-01-14.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043122/https://github.com/kimjongum/FuckMinZhengTong/pull/1/files)）

[^logo]: *[ic_launcher-playstore.png](https://github.com/kimjongum/FuckMinZhengTong/blob/master/app/src/main/ic_launcher-playstore.png)*, GitHub.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230043130/https://github.com/kimjongum/FuckMinZhengTong/blob/master/app/src/main/ic_launcher-playstore.png)）

<!--
### 其他网站

+   [伪造健康码的又是个二刺螈程序员-美国VPS综合讨论-全球主机交流论坛 - Powered by Discuz!](https://archive.is/FJcF7)
+   [/综合版1/ - (　^ω^)还敢冲塔，又有新的假健康码生产软件出现了https://github.com/kimjongum/FuckMinZhengTong](https://web.archive.org/web/20210116114526/https://kukuku.uk/综合版1/res/57778.html)
-->
