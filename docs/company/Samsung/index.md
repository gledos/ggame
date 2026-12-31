---
title: 三星
description: "韩国电子产品公司。2020 年香港版三星手机被发现会自动使用大陆的 114DNS，并反复查询腾讯域名，后来更新固件修正。另记 2019 年张艺兴因官网国家列表解约、2022 年部分国家的折叠屏手机去掉「Z」。"
date: "2026-12-31T14:18:49"
search_aliases: [Samsung, 三星电子, 三星手机, Galaxy, 114DNS, 张艺兴 三星]
tags:
- dns
dateCreated: "2024-12-04T16:18:43"
banner:
  scene: full-samsung
---

## 简介

> [!summary inline end]+ 三星
>
> ![三星标志，字样 SAMSUNG](https://media.gledos.science/ggame/company/Samsung/logo.svg#only-light){ width="200" data-footnote="logo" }
> ![三星标志，字样 SAMSUNG](https://media.gledos.science/ggame/company/Samsung/logo-white.svg#only-dark){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | 三星电子<br>Samsung Electronics<br>삼성전자 |
> | --- | --- |
> | 类型 | 电子产品和半导体公司 |
> | 成立时间 | 1969-01-13 |
> | 总部 | 韩国水原 |
> | 业务 | 手机、存储芯片、显示屏、家电 |
> | 官网 | [samsung.com](https://www.samsung.com/) |
>
> </div>

三星电子是韩国三星集团旗下的电子产品和半导体公司，1969年1月13日 成立，总部在水原，生产手机、存储芯片、显示屏和家电。[^wiki]

## 张艺兴因官网的国家列表解约

2019年8月13日，张艺兴工作室在微博发布声明，宣布与三星手机解约。声明说，三星电子全球官网「迄今仍存在着国家定义不清的情况」，「模糊中国主权领土完整的行为已经严重伤害了中国同胞的民族感情」。[^sput]
起因是有大陆网民发现，三星官网分别提供香港、大陆和台湾的版本，三者都列在「国家」选项里。[^afp]

张艺兴从 2018年12月 起担任三星在大陆的代言人。[^afp] 解约声明发出后 20 小时内被浏览 8.4 亿次，相关话题在微博走红。法新社询问时，三星不予置评。[^afp]
同一周，施华洛世奇因为在官网把香港列为国家道歉，范思哲、蔻驰和纪梵希因为 T 恤上把香港、台湾列为国家道歉。[^afp]

## <span id="手机"></span><span id="dns-问题"></span>港版手机使用大陆的 DNS

<!--
    合并来源:    \company\Samsung\HK_Phone.md
    date:        "2022-06-13T14:09:24"
    dateCreated: "2021-01-15T14:21:58"
-->

一些在香港使用港版三星的用户发现，手机会把大陆知名的 114DNS 设为备用 DNS，并且每分钟会请求 `qq.com` 之类的域名，但手机没有腾讯的软件。

### 自动加入 114DNS

2020年10月3日，HKEPC 论坛用户 dingwinslow209 发帖说，自己的香港版三星手机没有 Root，装的是最新的原版固件，连接 Wi-Fi 后会多出一个 DNS 服务器 `114.114.114.114`。[^86830][^hd1]
DNS 手动填写还是自动获取都一样，用 VPN 或移动网络时才没有。[^hd1]

DNS 负责把域名换成 IP 地址，经手的服务器能知道用户打开了哪些网站。[^16867] `114.114.114.114` 是南京信风经营的公共 DNS，俗称 114DNS，在大陆较常用，香港用户因此担心上网记录「送中」。[^77BF4]
2020年10月8日，ePrice 拿香港行货的 Note 20 和 S10 Plus 验证，说「真有其事」，手机会不定期自动连接 114DNS，并说测到的服务器属于 Cogent Communications，实际在美国，数据由南京信风控制；[^16867] ezone 用另外两款三星手机测试，也都经过 114DNS，换成 Sony Xperia 1 II 就没有。[^72252]

香港来电拦截软件「小鸭干线」的开发者 Headuck 反编译了 Galaxy Note 10+ 香港版 2020年9月 的固件，从 10月12日 起发表系列追踪分析。三星自己加入安卓系统的代码按手机所连移动网络的地区判断，把香港（`hk`）、澳门（`mo`）和大陆（`cn`）一律当作大陆；没有移动网络时，看固件的地区设置。符合条件的手机一连上 Wi-Fi，就会加入 114DNS，似乎没有选项可以关闭。[^hd1]
Headuck 说，据报近期多款三星手机都有这个问题，在别处买的手机到香港使用时也一样。[^hd1]

### 反复查询 qq.com

有连登用户抓包发现，三星手机没有安装腾讯的软件，也会查询 `qq.com`；另有人说，屏幕亮着时大约每分钟一次，把这项查询屏蔽后，手机会显示 Wi-Fi 没有联网。[^hd1]

Headuck 分析，这是手机在检测 Wi-Fi 能不能上网，每 20 到 60 秒向所有 DNS 服务器查询一次。[^hd2]
没有被当作在大陆的三星手机，查询的是 `www.google.com`。[^hd2]
这项查询直接走 Wi-Fi，不经过手机设置的 VPN 和私人 DNS。[^hd2]
检测 Wi-Fi 是否需要登录时，被当作在大陆的手机还可能连接三星大陆的服务器 `connectivity.samsung.com.cn`，以及 `www.qq.com`、`www.baidu.com`、`m.taobao.com`、`m.hao123.com` 中的两个。其它三星手机用的通常是 Google 的网址。[^hd2][^hd4]
按国际惯例，这类检测本来会用 Google 的验证服务器，标准的安卓系统默认也是 Google 的网址。[^hd4]
只能连 Wi-Fi 的三星平板，不管在哪个国家，附近来自大陆、香港或澳门的无线接入点够多时，也可能被判断为身在大陆。[^hd4]

### 三星的回应和更新

2020年10月8日，有连登用户贴出三星的回复，说客人手机上的资料「都是保密存放的」，一般不会出现所说的情况。[^hd3]
10月10日，《苹果日报》报道，三星没有正面回答是否给所有 Galaxy 手机预设了 114DNS，只说非常重视客户的私隐，手机连接 Wi-Fi 时，「DNS只會傳送網站的IP地址，並不會儲存任何客戶的個人資料，也不會追蹤用戶所瀏覽的網站或收集瀏覽的內容」。[^77BF4]
香港互联网协会的杨和生对该报说，问题「幾嚴重」，三星预设了网络设定却没有通知客户，最大的隐忧是用户的网络痕迹外泄，但一般应用程序都会加密，资料「被送中」的机会不大；香港资讯科技商会荣誉会长方保侨认为是技术上的小错误，相信用户资料不会外泄。[^77BF4]

2020年10月 中旬，三星推送新固件，香港版手机不再加入 114DNS，更新说明没有提到这件事。[^hd3][^65835]
`qq.com` 的查询这时还在：dingwinslow209 在 10月16日 更新后说，「QQ 每分鐘連線還有」。[^86830]
10月23日，香港版又有新固件。Headuck 检查了 Galaxy Note20 Ultra 5G 的版本：香港和澳门不再被当作大陆，手机在香港不会再自动查询或连接 `qq.com` 等网站。Headuck 说，三星始终没有正面回应，没有承认，也没有否认。[^hd5]
大陆版手机、连接大陆网络的手机仍照旧查询和连接上述网站，附近大陆接入点较多的 Wi-Fi 平板也可能受影响。[^hd4][^hd5]

## <span id="修改-z-系列名称"></span>部分国家的折叠屏手机去掉「Z」

<!--
    合并来源:    \company\Samsung\三星_Galaxy_Z_系列.md
    date:        "2022-03-30T00:03:59"
    dateCreated: "2022-03-30T00:03:59"
-->

俄军车辆上涂有字母「Z」，俄罗斯入侵乌克兰后，这个字母成了支持战争的标志。[^erman]
2022年3月26日，德国的巴伐利亚州和下萨克森州开始禁止公开展示「Z」符号，理由是该符号表示支持普京的战争政策。[^erman]
NPR 转述 The Local 的报道说，在公开集会上展示「Z」，或把它涂在汽车、建筑上，可处罚款或最高三年监禁。[^erman]
NPR 又引乌克兰国家通讯社（Ukrinform）的报道，巴伐利亚州司法部长说，针对的是公开赞同侵略战争的人。[^erman]

2022年3月29日，爆料者 Ishan Agarwal 等人发现三星在立陶宛、拉脱维亚和爱沙尼亚的官网去掉了折叠屏手机名称里的「Z」，Galaxy Z Fold3 和 Galaxy Z Flip3 改称 Galaxy Fold3 和 Galaxy Flip3，页面上的图片也换了。包装盒也在重新生产：9to5Google 说正在印新包装，Agarwal 的推文说已经印好。[^9to5][^212668][^44831]
三星在俄罗斯和乌克兰的官网当时没有改名。[^212668]
三国都与俄罗斯接壤，报道猜测改名与战争有关，三星没有立即回应询问。[^9to5]

立陶宛和爱沙尼亚官网上，后来的机型也不带「Z」，2026年12月 的名称是 Galaxy Fold7、Galaxy Fold8。[^lt][^ee]

## 相关内容

> [!abstract]+ 相关条目
>
> +   [MIUI](../小米/MIUI.md#自动添加-dns)：小米手机自动添加 DNS。

> [!abstract]- 连登的讨论（2）
>
> +   [SAMSUNG 港行 會連大陸DNS? 114.114.114.114 第1页 - LIHKG](https://web.archive.org/web/20201009134340if_/https://lihkg.com/thread/2228654/page/1)
> +   [SAMSUNG 港行 會連大陸DNS? 114.114.114.114 第31页- LIHKG](https://web.archive.org/web/20210115134244if_/https://lihkg.com/thread/2228654/page/31)

[^wiki]: *[Samsung Electronics](https://en.wikipedia.org/wiki/Samsung_Electronics)*, Wikipedia.（参照 2026-12-30）

[^sput]: 《[张艺兴与三星手机解约：模糊中国领土主权不能容忍](https://sputniknews.cn/20190814/1029287238.html)》, 俄罗斯卫星通讯社, 2019-08-14.（参照 2026-12-30）

[^afp]: AFP, *[Samsung embroiled in 'One China' row after K-pop star pulls out](https://www.spacewar.com/reports/Samsung_embroiled_in_One_China_row_after_K-pop_star_pulls_out_999.html)*, Terra Daily, 2019-08-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260119215528/https://www.spacewar.com/reports/Samsung_embroiled_in_One_China_row_after_K-pop_star_pulls_out_999.html)）

[^86830]: dingwinslow209, 《[+QQ解決法 \*\*\*港行上網記錄送 _ !? 詳細分析by headuck \*報已上\*](https://www.hkepc.com/forum/viewthread.php?fid=168&tid=2586830)》, HKEPC, 2020-10-03.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201031161642/https://www.hkepc.com/forum/viewthread.php?fid=168&tid=2586830)）

[^hd1]: Headuck, *[How Samsung phones force Mainland China DNS service upon Hong Kong WiFi users (Part 1)](https://blog.headuck.com/2020/10/12/samsung-phones-force-mainland-china-dns-service-upon-hong-kong-wifi-users/)*, HeaDuck研究所, 2020-10-12.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201101111926/https://blog.headuck.com/2020/10/12/samsung-phones-force-mainland-china-dns-service-upon-hong-kong-wifi-users/)）

[^16867]: keithyim, 《[網傳 Samsung 手機「資料送中」？上網行蹤直上 114DNS](https://www.eprice.com.hk/mobile/talk/4523/216867/1/)》, ePrice.HK, 2020-10-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201021015807/https://www.eprice.com.hk/mobile/talk/4523/216867/1/)）

[^77BF4]: 《[Samsung Galaxy手機爆安全漏洞 Wifi自動連接中資伺服器 公司未否認：不儲存個人資訊](https://hk.appledaily.com/finance/20201010/XK6CO4JETFGYLCUHUSFRO77BF4/)》, 蘋果日報, 2020-10-10.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201030112806/https://hk.appledaily.com/finance/20201010/XK6CO4JETFGYLCUHUSFRO77BF4/)）

[^72252]: 周傳禮, 《[危險！網指 Samsung 港行電話愛用中國 DNS 連綫](https://ezone.ulifestyle.com.hk/article/2772252/危險！網指%20Samsung%20港行電話愛用中國%20DNS%20連綫)》, ezone.hk, 2020-10-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201031172234/https://ezone.ulifestyle.com.hk/article/2772252/危險！網指%20Samsung%20港行電話愛用中國%20DNS%20連綫)）

[^hd2]: Headuck, *[How Samsung phones force Mainland China DNS service upon Hong Kong WiFi users (Part 2)](http://blog.headuck.com/2020/10/15/samsung-phones-force-mainland-china-dns-service-upon-hong-kong-wifi-users-2/)*, HeaDuck研究所, 2020-10-15.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201129011559/http://blog.headuck.com/2020/10/15/samsung-phones-force-mainland-china-dns-service-upon-hong-kong-wifi-users-2/)）

[^hd4]: Headuck, *[How Samsung devices connect WiFi users in Hong Kong and possibly Worldwide to Tencent, Baidu, Taobao and Hao123](http://blog.headuck.com/2020/10/23/how-samsung-devices-connect-qq-baidu-taobao-hao123/)*, HeaDuck研究所, 2020-10-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201129021948/http://blog.headuck.com/2020/10/23/how-samsung-devices-connect-qq-baidu-taobao-hao123/)）

[^hd3]: Headuck, 《[三星如何回應在港版手機加入南京信風 DNS 伺服器事件](http://blog.headuck.com/2020/10/17/how-samsung-addressed-the-114-dns-issue-in-october-2020-firmware-update/)》, HeaDuck研究所, 2020-10-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201129020640/http://blog.headuck.com/2020/10/17/how-samsung-addressed-the-114-dns-issue-in-october-2020-firmware-update/)）

[^65835]: 《[三星手机让香港澳门用户使用中国大陆的 DNS 服务](https://www.solidot.org/story?sid=65835)》, 奇客Solidot, 2020-10-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201101073847/https://www.solidot.org/story?sid=65835)）

[^hd5]: Headuck, 《[三星新版 firmware 已解決將 HK 視為 isChineseIso() 的問題](http://blog.headuck.com/2020/10/23/三星新版-firmware-已解決將-hk-視為-ischineseiso-的問題/)》, HeaDuck研究所, 2020-10-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201129013557/http://blog.headuck.com/2020/10/23/三星新版-firmware-已解決將-hk-視為-ischineseiso-的問題/)）

[^erman]: Rachel Treisman, *[German states outlaw displays of the letter 'Z,' a symbol of Russia's war in Ukraine](https://www.npr.org/2022/03/28/1089229499/german-states-outlaw-z)*, NPR, 2022-03-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220329073940/https://www.npr.org/2022/03/28/1089229499/german-states-outlaw-z)）

[^9to5]: Ben Schoon, *[Samsung appears to have dropped ‘Z’ branding from Galaxy Fold 3 and Flip 3 in parts of Europe](https://9to5google.com/2022/03/29/samsung-appears-to-have-dropped-z-branding-from-galaxy-fold-3-and-flip-3-in-parts-of-europe/)*, 9to5Google, 2022-03-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220329212842/https://9to5google.com/2022/03/29/samsung-appears-to-have-dropped-z-branding-from-galaxy-fold-3-and-flip-3-in-parts-of-europe/)）

[^212668]: Vinícius Moschen, *[Samsung remove “Z” dos Galaxy Z Fold 3 e Z Flip 3 em países da Europa](https://canaltech.com.br/smartphone/samsung-remove-z-dos-galaxy-z-fold-e-z-flip-em-paises-da-europa-212668/)*, Canaltech, 2022-03-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220329133223/https://canaltech.com.br/smartphone/samsung-remove-z-dos-galaxy-z-fold-e-z-flip-em-paises-da-europa-212668/)）

[^44831]: Anthony, 「[In Lithuania, Latvia, and Estonia Samsung has removed the Z branding from their foldables](https://twitter.com/TheGalox_/status/1508604944831631362)」, Twitter, 2022-03-29.（参照 2022-03-30, [Internet Archive](https://web.archive.org/web/20220329165534/https://twitter.com/TheGalox_/status/1508604944831631362)）

[^lt]: 《[Pirkti dabar Galaxy Fold 7](https://www.samsung.com/lt/smartphones/galaxy-fold7/buy/)》, 三星立陶宛官网.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20251103173130/https://www.samsung.com/lt/smartphones/galaxy-fold7/buy/)）

[^ee]: 《[Tehnilised andmed: Samsung Galaxy Fold 7](https://www.samsung.com/ee/smartphones/galaxy-fold7/specs/)》, 三星爱沙尼亚官网.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260911025254/https://www.samsung.com/ee/smartphones/galaxy-fold7/specs/)）

[^logo]: [Samsung wordmark.svg](https://commons.wikimedia.org/wiki/File:Samsung_wordmark.svg), Wikimedia Commons.（参照 2026-12-30）
