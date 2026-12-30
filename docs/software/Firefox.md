---
title: Firefox
description: "Firefox 是 Mozilla 开发的浏览器，大陆版由谋智火狐运营到 2025年9月，同步功能和主页与国际版不同。2022年3月 起，扩展网站限制大陆用户安装 uBlock Origin 等去广告扩展。"
date: "2026-12-27T23:16:17"
dateCreated: "2021-12-07T22:46:02"
banner:
  scene: full-firefox
---

## 简介

> [!summary inline end]+ Firefox
>
> ![Firefox 标志](https://media.gledos.science/ggame/software/Firefox/logo.svg){ id="fnref:logo" width="128" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Firefox<br>火狐 |
> | --- | --- |
> | 类型 | 浏览器 |
> | 开发者 | Mozilla |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux<br>:material-android: Android<br>:material-apple-ios: iOS |
> | 首次发布 | 2004-11-09 |
> | 官网 | [firefox.com](https://www.firefox.com) |
> | 大陆状态 | 2022-03 限制安装部分去广告扩展 |
> | | 2025-09-29 谋智火狐停止运营 |
>
> </div>

Firefox 是 Mozilla 开发的开源浏览器，2004年11月9日 发布正式版。[^wiki]

## 谋智火狐

<span id="智谋"></span>
北京谋智火狐信息技术有限公司（旧称北京谋智网络技术有限公司，简称谋智网络，英语为 Mozilla Online Ltd. 或 Mozilla Firefox Ltd.）是一家曾负责 Mozilla 基金会产品在大陆本地化和推广的公司。[^mz]

谋智火狐停止运营之前，访问 mozilla.org 有时会跳转到谋智的火狐网页 firefox.com.cn，跳转的条件前后不同。
2018年10月，只要 IP 是大陆就会跳转。[^307140] 使用新加坡以外的简体中文语言访问，也会跳转。
2021年12月，只有中文语言才会跳转。

谋智版火狐当时与国际版不同，同步功能「Firefox Sync」被替换为「火狐通行证」，两者数据不互通。
谋智版当时还限制打开某些网址，并捆绑预装了一些扩展。[^13549785] 主页也被定制，带有广告。[^linux]

2013年11月，谋智开发的「定制主页及快速拨号页」扩展被发现会修改用户的快捷方式。
用户在主页添加京东的快捷方式后，会被指向一个返利链接，源代码里还有一句注解「do some evil here」。[^37355]

### 国际版的主页

国际版如果使用简体中文，主页以前有时也会变成谋智的主页，手机上的国际版也可能出现这种情况。

2018年10月，有 V2EX 用户从 mozilla.org 下载 Firefox 后，发现默认主页上有疑似推广的链接。发帖人说，从 Mozilla 的 FTP 下载的安装包也是一样，只有安装其他语言的版本，再装中文语言包，才能恢复默认主页。[^500423]

2021年9月，有用户发现 iOS 版的主页变成了谋智的主页。[^802450]

2021年11月，又有多名用户说，国际版从 93 升级到 94 后，自己设置的主页被改成了谋智的主页，也有不少用户没有遇到。
有回帖者猜测，是某种 bug 把主页重置成了默认值，而简体中文语言包的默认主页就是 start.firefoxchina.cn。[^813358]
一个公众号的文章说，这种情况似乎不是当年才有，每年双十一期间都会来一次。[^linux]

## 去广告扩展的诉讼

2017年3月3日，法院对芒果TV 和酷6网的经营公司起诉谋智火狐的两起案件立案。两家公司称，火狐浏览器屏蔽了视频网站的广告。
谋智火狐辩称，uBlock Origin 由第三方开发，上传在 mozilla.org，默认没有安装，屏蔽广告是用户自己的选择。[^pj1][^pj2]

2017年11月24日，北京市东城区人民法院认为，浏览器的附加组件管理器推荐了 uBlock Origin 并提供下载，构成不正当竞争，判决谋智火狐停止该行为，向两家公司各赔偿 50 万元，另付合理支出各 3 万元。[^pj1][^pj2]

2019年5月28日，北京知识产权法院驳回谋智火狐的上诉。判决提到，谋智火狐已经停止推荐这款扩展。[^pj3][^pj4]

## 限制去广告的扩展

2022年3月，Firefox 开始偷偷限制大陆用户安装去广告的扩展。扩展网站 addons.mozilla.org 检测到大陆 IP 后，就会在 uBlock Origin、AdGuard AdBlocker、AdBlock For Firefox、AdNauseam 这几款扩展的页面返回 451 状态码，显示「此页面在您的地区不可用」。
限制来自扩展网站，所以任何版本的客户端都受影响，包括谋智版和国际版。
根据 GreatFire 的 Blocky 测试记录，限制开始的时间不早于 3月8日，不晚于 3月19日。[^6773]
Android 版在应用内也无法安装 uBlock Origin 和 AdGuard。[^841567]

3月24日，Mozilla 支持论坛的版主转达了 Mozilla 员工的答复：

> [!quote]+ Mozilla 员工的答复（论坛版主转达）[^sumo]
>
> Mozilla has geo-restricted certain content blocking add-ons for users in China because adblockers are illegal in China.
>
> Mozilla did participate in litigation in 2018 arguing for the position that adblockers shouldn't be banned under China’s anticompetition law, but Mozilla lost that litigation.

答复说，Mozilla 按地区限制这些扩展，是因为去广告软件在大陆违法，并提到 2018 年参与的诉讼败诉。

2025年12月20日，仍有用户在论坛上说，在 addons.mozilla.org 安装这类扩展时提示所在地区不可用。[^sumo25]

> [!abstract]+ 相关链接
>
> +   ground_cat, *[Firefox now blocks Ad-filtering add-ons (uBlock Origin, AdBlock) in China](https://news.ycombinator.com/item?id=30740366)*, Hacker News, 2022-03-20.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20220320052216/https://news.ycombinator.com/item?id=30740366)）

## 谋智火狐停止运营

2025年7月27日，谋智火狐公告说，已在 5月8日 与 Mozilla 达成一致，不再运营 Firefox 浏览器和任何与 Firefox 有关的大陆业务。
从公告当天起，中文官网不再提供下载，火狐通行证和火狐社区停止注册。
9月29日 24:00 起，中文官网、火狐社区、火狐通行证和火狐主页停止运营，通行证里的同步信息随后删除。[^end]

公告说，Firefox 浏览器在大陆可以继续使用和更新，之后由 Mozilla 自行或通过授权的第三方运营。[^end]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [判断帐号的属地](../theme/判断帐号的地区.md)

[^wiki]: 《[Firefox](https://zh.wikipedia.org/wiki/Firefox)》, 维基百科.（参照 2026-12-27）

[^mz]: 《[谋智网络](https://zh.wikipedia.org/wiki/谋智网络)》, 维基百科.（参照 2026-12-27）

[^307140]: Sukka, 《[我为什么不用 Firefox](https://blog.skk.moe/post/why-not-use-firefox/)》, Sukka's Blog, 2018-10-23.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20210307140152/https://blog.skk.moe/post/why-not-use-firefox/)）

[^13549785]: 《[国内特供版软件防不胜防？还有这些靠谱的选择](https://pcedu.pconline.com.cn/1354/13549785.html)》, 太平洋电脑网.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20201030170141/https://pcedu.pconline.com.cn/1354/13549785.html)）

[^linux]: Linux就该这么学, 《[FireFox 浏览器国际版被曝篡改主页，给国内用户塞广告](https://posts.careerengine.us/p/6187195848a01b473858640b)》, CareerEngine, 2021-11-07.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20211115043129/https://posts.careerengine.us/p/6187195848a01b473858640b)）

[^37355]: WinterIsComing, 《[谋智中国被发现“do some evil”](https://www.solidot.org/story?sid=37355)》, Solidot, 2013-11-24.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20200903045651/https://www.solidot.org/story?sid=37355)）

[^500423]: g531956119, 《[火狐搜索起始页开始加入广告](https://www.v2ex.com/t/500423)》, V2EX, 2018-10-23.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20211115072527/https://www.v2ex.com/t/500423)）

[^802450]: byaiu, 《[Firefox 正在失去它最后的拥趸](https://www.v2ex.com/t/802450)》, V2EX, 2021-09.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20211115072526/https://www.v2ex.com/t/802450)）

[^813358]: hwdef, 《[火狐也开始摆烂了](https://v2ex.com/t/813358)》, V2EX, 2021-11.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20211207160732/https://v2ex.com/t/813358)）

[^pj1]: 《[湖南快乐阳光互动娱乐传媒有限公司与北京谋智火狐信息技术有限公司不正当竞争纠纷一审民事判决书](https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882017%EF%BC%89%E4%BA%AC0101%E6%B0%91%E5%88%9D4609%E5%8F%B7.png)》, （2017）京0101民初4609号, 北京市东城区人民法院, 2017-11-24.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20230113124509/https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882017%EF%BC%89%E4%BA%AC0101%E6%B0%91%E5%88%9D4609%E5%8F%B7.png)）附言：裁判文书库的网页截图。

[^pj2]: 《[酷溜网（北京）信息技术有限公司与北京谋智火狐信息技术有限公司不正当竞争纠纷一审民事判决书](https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882017%EF%BC%89%E4%BA%AC0101%E6%B0%91%E5%88%9D4608%E5%8F%B7.png)》, （2017）京0101民初4608号, 北京市东城区人民法院, 2017-11-24.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20230113124548/https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882017%EF%BC%89%E4%BA%AC0101%E6%B0%91%E5%88%9D4608%E5%8F%B7.png)）附言：裁判文书库的网页截图。

[^pj3]: 《[北京谋智火狐信息技术有限公司与湖南快乐阳光互动娱乐传媒有限公司不正当竞争纠纷二审民事判决书](https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882018%EF%BC%89%E4%BA%AC73%E6%B0%91%E7%BB%88433%E5%8F%B7.png)》, （2018）京73民终433号, 北京知识产权法院, 2019-05-28.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20230113124612/https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882018%EF%BC%89%E4%BA%AC73%E6%B0%91%E7%BB%88433%E5%8F%B7.png)）附言：裁判文书库的网页截图。

[^pj4]: 《[北京谋智火狐信息技术有限公司与酷溜网（北京）信息技术有限公司不正当竞争纠纷二审民事判决书](https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882018%EF%BC%89%E4%BA%AC73%E6%B0%91%E7%BB%88397%E5%8F%B7.png)》, （2018）京73民终397号, 北京知识产权法院, 2019-05-28.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20230113124507/https://files.bgme.me/misc/firefox-con-cn/%EF%BC%882018%EF%BC%89%E4%BA%AC73%E6%B0%91%E7%BB%88397%E5%8F%B7.png)）附言：裁判文书库的网页截图。

[^6773]: 土间被活埋, 《[Mozilla限制中国大陆用户访问安装部分广告过滤插件](https://bgme.me/@bgme/107986773834355287)》, BGME, 2022-03-20.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20220320070854/https://bgme.me/@bgme/107986773834355287)）

[^841567]: Osk, 《[警告(希望是误报): Mozilla 在搞事儿, 部分地区 Android 上无法安装广告屏蔽扩展!](https://www.v2ex.com/t/841567)》, V2EX, 2022-03-20.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20220320065407/https://www.v2ex.com/t/841567)）

[^sumo]: Johnny Yao, *[Ad-filtering Firefox add-ons (uBlock Origin, AdBlock, etc.) are blocked in China on addons.mozilla.org](https://support.mozilla.org/en-US/questions/1371612)*, Mozilla Support, 2022-03-19.（参照 2026-12-27, [Internet Archive](https://web.archive.org/web/20220325103407/https://support.mozilla.org/en-US/questions/1371612)）

[^sumo25]: rw k, *[Please allow Chinese users to install AD Blocker extensions](https://support.mozilla.org/en-US/questions/1556092)*, Mozilla Support, 2025-12-20.（参照 2026-12-27, [Archive Today](https://archive.today/2026.12.27-144745/https://support.mozilla.org/en-US/questions/1556092 "https://archive.today/LYAtv")）

[^end]: 漾仔, 《[北京火狐发布〈关于 Firefox 在中国持续运营但北京火狐关闭及 Firefox 账户服务终止的重要公告〉](https://www.ithome.com/0/871/110.htm)》, IT之家, 2025-07-27.（参照 2026-12-27, [Archive Today](https://archive.today/2026.12.27-143604/https://www.ithome.com/0/871/110.htm "https://archive.today/dAwzI")）

[^logo]: 《[File:Firefox logo, 2019.svg](https://commons.wikimedia.org/wiki/File:Firefox_logo%2C_2019.svg)》, Wikimedia Commons.（参照 2026-12-27）
