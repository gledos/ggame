---
title: HarmonyOS
description: "华为开发的操作系统。本页记录纯净模式限制安装应用、2021年发布会的哔哩哔哩直播间被封、OPPO 公关吐槽鸿蒙后离职、Linux 内核补丁争议，以及 HarmonyOS NEXT 的网页组件上传网址并拦截 YouTube。"
teaser: "纯净模式限制安装应用，HarmonyOS NEXT 的网页组件会上传网址。"
date: "2026-12-23T12:49:25"
banner:
  scene: full-harmonyos
tags:
  - operating-system
dateCreated: "2021-06-04T05:20:27"
---

## 简介

> [!summary inline end]+ HarmonyOS
>
> ![HarmonyOS 标志，黑色字母，O 的下方有一条蓝色横线](https://media.gledos.science/ggame/company/华为/HarmonyOS/logo.svg#only-light){ width="220" data-footnote="logo" }
> ![HarmonyOS 标志，黑色字母，O 的下方有一条蓝色横线](https://media.gledos.science/ggame/company/华为/HarmonyOS/logo-white.svg#only-dark){ width="220" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | HarmonyOS<br>鸿蒙 |
> | --- | --- |
> | 类型 | 操作系统 |
> | 开发者 | [华为](index.md) |
> | 首次发布 | 2019-08-09 |
> | 相关项目 | OpenHarmony（开源鸿蒙） |
> | 官网 | <https://www.harmonyos.com/> |
>
> </div>

<ruby>鸿蒙<rt>HarmonyOS</rt></ruby>是华为开发的操作系统，2019年8月9日 首次发布，用于手机、平板电脑、智能电视等设备。
4.3 及以前的版本可以安装 Android 应用（APK）。[^wiki] HarmonyOS NEXT 里用来显示网页的框架叫 ArkWeb（方舟 Web）。[^43904]

## 限制安装应用

2021年6月 初，第一批手机可以升级鸿蒙系统。系统里的「纯净模式」默认开启，
开启后只能安装华为应用市场里的应用；关闭后，才能安装其他来源的应用。[^11947]

NGA 有网友称，关闭纯净模式后，仍然无法安装游戏《在阴暗的房间中和孤独的女孩子的物语》。
从截图看，系统把它标为「恶意应用」，理由是「该应用含不良信息」，界面上只有「查找类似应用」和「取消」。[^2gISZ]

![NGA 帖子里的截图：安装来源为 QQ，系统提示「发现恶意应用，该应用含不良信息，此应用未在华为应用市场发布」](https://media.gledos.science/ggame/在阴暗的房间中和孤独的女孩子的物语.webp){ data-footnote="2gISZ" }

## OPPO 公关离职

2021年5月，网名「芝士芒胖」的 OPPO 公关在微博和微信群里吐槽鸿蒙，
认为手机厂商如果适配鸿蒙，很多服务会掌握在华为手里，「没有厂商会傻到把自己的命脉掌握在别人手里」。
言论引发争议后，这位公关公开道歉，并说明言论只代表自己，不涉及就职的公司，
不久后离职。[^73397]
同年 6月6日 的存档显示，其微博主页提示「根据博主设置，以下内容不可见」。[^Ulbkn]

## 发布会直播被封

2021年6月2日 晚，华为举行鸿蒙发布会。哔哩哔哩上的华为官方直播间在直播时被封，
几乎所有转播发布会的第三方直播间也被封；
新华社旗下的「新华社快看」直播间播到大约三分之一时，同样被封。[^44223][^Tjpz9]
当晚的知乎热榜前五名里没有鸿蒙，次日热榜上也没有相关问题，[^Tjpz9][^cdfer] 而它当时在头条系的热搜榜排第一。[^Tjpz9]

原因尚不明确。有网友猜测是华为没有事先向哔哩哔哩报备，[^44223]
也有人猜测是华为自己要求降低热度，但说明这只是「脑洞」。[^cdfer]

## Linux 内核贡献争议

2021年4月，有自媒体文章称，华为向 Linux 5.10 内核提交的补丁数量占 8.9%，排名第一；修改的代码行数占 5.3%，排名第二。
文章以此说明鸿蒙与 Android 会越来越远。[^qq510]

2021年6月18日，内核开发者 Qu Wenruo 在邮件列表上批评使用华为邮箱的开发者，
指他们提交了大量价值不大的「清理」补丁和拼写修正，是在刷 KPI，
会损害公司的声誉。[^18153]
6月20日 和 6月21日，奇客Solidot 和 IT之家 先后作了报道。[^68077][^58456]

被点名的华为开发者回复，自己过去主要优化 ARM64 SMMU 驱动的性能，也开发过一些 ARM SoC 驱动，有余力时才做一些清理工作。
转述此事的 Red Hat 工程师认为，这是个人行为，不必扩大到圈子以外讨论。[^11598]
这次争议的讨论似乎没有受到限制。

## 系统组件屏蔽网站

2024年7月24日，有开发者发现，HarmonyOS NEXT 的 WebView 内置了网址检测功能。
WebView 是系统提供的网页显示组件，用它显示网页的第三方应用都会受到影响，包括没有自带内核的浏览器。[^51020]
用 WebView 打开 YouTube 时，网页会被拦截并显示为违规网站，[^51020][^76560] 提示如下：

> [!quote]+ 拦截页面的提示[^51020]
>
> 已停止访问此网页
>
> 根据法律法规要求以及投诉举报，此网页包含违法或违规内容，已停止访问。

这位开发者分析了华为浏览器的网络请求，发现它把要访问的网址原样发给服务器检测，
使用的接口是 `https://browsercfg-drcn.cloud.dbankcloud.cn/security/v1/securityurls`。
在模拟器所用的网络里屏蔽这个域名后，YouTube 就能在 HarmonyOS NEXT 里正常打开，
因此开发者推断 WebView 用的是同一个接口，并且当时没有本地黑名单。[^51020]
这意味着华为的服务器可以得知用户访问了哪些网站。Google 的 [Safe Browsing](/serviceprovider/Safe_Browsing.md) 也会检查网址，
但有先把网址换算成哈希值再比对的方式。

2024年8月12日，有 Telegram 频道发现，华为的开发文档写明，违规和诈骗网站的检查默认启用，应用不能通过 `enableSafeBrowsing` 接口关闭；
可以由应用开关的，只有默认关闭的风险网站检查。
文档称，前一种检查会把网址的哈希前缀和网站域名发给服务器，[^26711][^50054]
与上面抓到的完整网址不同，但服务器仍然能知道域名。

2026年12月 查看 OpenHarmony 的开发文档时，这个接口已经注明「不生效」：OpenHarmony 只提供拦截页面的界面，检测网址、显示拦截页面都由设备厂商实现。[^ohd]

## 相关内容

> [!abstract]- 发布会直播的讨论（2）
>
> +   [如何评价p站封了鸿蒙发布会【反二次元吧】](https://web.archive.org/web/20210611051022/https://tieba.baidu.com/p/7386621934)

> [!abstract]- Linux 内核贡献的讨论（3）
>
> +   [如何看待2017年linux内核 华为是仅次于英特尔和谷歌的贡献的大机构?](https://web.archive.org/web/20210622032426/https://www.zhihu.com/question/344289069)
> +   [如何看待华为安卓开源社区代码贡献度0.4%?](https://web.archive.org/web/20210622031259/https://www.zhihu.com/question/451640869)
> +   [原来 Linux 内核贡献第二是这么来的](https://web.archive.org/web/20210621101548/https://www.v2ex.com/t/784789)

[^wiki]: 《[鸿蒙操作系统](https://zh.wikipedia.org/wiki/鸿蒙操作系统)》, 维基百科.（参照 2026-12-23）

[^43904]: 《[ArkWeb简介-ArkWeb（方舟Web）](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides-V5/web-component-overview-V5)》, 华为开发者联盟／应用框架, 2024-08-03.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20240804143904/https://developer.huawei.com/consumer/cn/doc/harmonyos-guides-V5/web-component-overview-V5)）
    上面的存档没有显示正文，正文见官网 2026-11-13 更新的 [ArkWeb简介](https://developer.huawei.com/consumer/cn/doc/doccenter-capabilities/web-component-overview)（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261223040504/https://developer.huawei.com/consumer/cn/doc/doccenter-capabilities/web-component-overview)）

[^11947]: 《[鸿蒙纯净模式怎么开启，怎么关闭？鸿蒙纯净模式退不出去怎么办？](https://www.qqtn.com/article/article_311947_1.html)》, 腾牛网.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210604044029/https://www.qqtn.com/article/article_311947_1.html)）

[^2gISZ]: 《[鸿蒙不能下内种粉色APP吗](https://bbs.nga.cn/read.php?tid=27040410)》, NGA玩家社区.（参照 2026-12-23, [Archive Today](https://archive.is/2gISZ)）

[^73397]: 手机闲人说, 《[吐槽鸿蒙惹争议，OPPO公关道歉，最后离职了](https://www.sohu.com/a/469370616_773397)》, 搜狐, 2021-05-29.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210603002445/https://www.sohu.com/a/469370616_773397)）

[^Ulbkn]: 芝士芒胖, 「[芝士芒胖的微博](https://weibo.com/souhuxiaotao)」, 新浪微博.（参照 2026-12-23, [Archive Today](https://archive.md/Ulbkn)）

[^44223]: ssywtt, 《[昨晚，B站为什么要封禁华为鸿蒙发布会直播？](https://zhuanlan.zhihu.com/p/377544223)》, 知乎专栏／EETOP, 2021-06-03.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210607112204/https://zhuanlan.zhihu.com/p/377544223), [Archive Today](https://archive.is/asoDT)）

[^Tjpz9]: 《[如何看待 B 站华为鸿蒙系统发布会直播的前一两分钟被封？](https://www.zhihu.com/question/462807368)》, 知乎, 2021-06.（参照 2026-12-23, [Archive Today](https://archive.is/Tjpz9)）

[^cdfer]: 黑芒, 《[如何评价 6 月 2 日凌晨开源的 OpenHarmony 2.0 Canary?](https://www.zhihu.com/question/462685335/answer/1920115559)》, 知乎, 2021-06-03.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210603163144/https://www.zhihu.com/question/462685335/answer/1920115559)）

[^qq510]: 《[再次确认华为对Linux代码贡献最高，安卓系统套壳EMUI系统？](https://new.qq.com/omn/20210417/20210417A0BD9D00.html)》, 腾讯新闻, 2021-04-17.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210622020902/https://new.qq.com/omn/20210417/20210417A0BD9D00.html)）

[^18153]: Qu Wenruo, *[Please don't waste maintainers' time on your KPI grabbing patches (AKA, don't be a KPI jerk)](https://lkml.org/lkml/2021/6/18/153)*, LKML, 2021-06-18.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210621094038/https://lkml.org/lkml/2021/6/18/153)）

[^68077]: WinterIsComing, 《[华为开发者被批评在内核刷 KPI](https://www.solidot.org/story?sid=68077)》, 奇客Solidot, 2021-06-20.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210622032457/https://www.solidot.org/story?sid=68077)）

[^58456]: 姜戈, 《[华为 Linux 内核贡献者被质疑刷 KPI，邮件已排到热榜第一](https://www.ithome.com/0/558/456.htm)》, IT之家, 2021-06-21.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210621195555/https://www.ithome.com/0/558/456.htm)）

[^11598]: 醉卧沙场, 《[华为 Linux 内核贡献者被质疑刷 KPI，真实情况是怎样的？有哪些信息值得关注？](https://www.zhihu.com/question/466111598)》, 知乎.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20210622021358/https://www.zhihu.com/question/466111598)）

[^51020]: weixiansen574, 《[harmonyos next ， webview 内置网址检测（网址拦截）](https://shenlongbbs.com/thread-51020.htm)》, 神龙论坛／v2ex精选, 2024-07-24.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20241202145235/https://shenlongbbs.com/thread-51020.htm)）

[^76560]: 李老师不是你老师, 「[网友投稿 鸿蒙harmonyos next系统，webview内置网站屏蔽……](https://nitter.privacydev.net/whyyoutouzhele/status/1816770434508976560)」, X, 2024-07-26.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20240804142942/https://nitter.privacydev.net/whyyoutouzhele/status/1816770434508976560)）

[^26711]: 新闻在花频道📮投稿爆料, 《[华为HarmonyOS NEXT对Webview加入了风险网站检查API](https://t.me/s/zaihuanews/26711)》, Telegram, 2024-08-12.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20240819080417/https://t.me/s/zaihuanews/26711)）

[^50054]: 《[@ohos.web.webview (Webview)-ArkTS API-ArkWeb（方舟Web）](https://developer.huawei.com/consumer/cn/doc/harmonyos-references-V5/arkweb-api-V5)》, 华为HarmonyOS开发者／应用框架.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20240815050054/https://developer.huawei.com/consumer/cn/doc/harmonyos-references-V5/arkweb-api-V5)）
    这个网址只是目录页，正文在子页 [@ohos.web.webview (Webview)](https://developer.huawei.com/consumer/cn/doc/harmonyos-references-V5/js-apis-webview-V5)（2025-03-31 更新；参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20251013170327/https://developer.huawei.com/consumer/cn/doc/harmonyos-references-V5/js-apis-webview-V5)）

[^ohd]: OpenHarmony, *[Class (WebviewController)](https://raw.githubusercontent.com/openharmony/docs/master/zh-cn/application-dev/reference/apis-arkweb/arkts-apis-webview-WebviewController.md)*, OpenHarmony 开发文档.（参照 2026-12-23, [Internet Archive](https://web.archive.org/web/20261222181547/https://raw.githubusercontent.com/openharmony/docs/master/zh-cn/application-dev/reference/apis-arkweb/arkts-apis-webview-WebviewController.md)）

[^logo]: 《[File:HarmonyOS logo.svg](https://commons.wikimedia.org/wiki/File:HarmonyOS_logo.svg)》, Wikimedia Commons.（参照 2026-12-23）
