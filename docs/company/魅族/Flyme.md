---
title: Flyme
description: "Flyme 是魅族开发的手机操作系统。2017年5月，有用户发现 Flyme 6 的系统截图带有肉眼难以看出的全屏二维码水印，里面有 IP 地址、IMSI 和设备序列号，魅族称这是防止内测泄密的功能，因疏忽留在了稳定版。"
date: "2026-12-30T18:38:33"
search_aliases: [Flyme OS, 魅族, Meizu]
banner:
  scene: full-flyme
tags:
- 水印
dateCreated: "2022-02-19T15:51:06"
---

> [!summary inline end]+ Flyme
>
> ![Flyme 标志，黑色英文字母](https://media.gledos.science/ggame/company/魅族/Flyme/logo.svg#only-light){ width="200" data-footnote="logo" }
> ![Flyme 标志，白色英文字母](https://media.gledos.science/ggame/company/魅族/Flyme/logo-white.svg#only-dark){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Flyme |
> | --- | --- |
> | 类型 | 手机操作系统 |
> | 开发者 | 魅族科技 |
> | 基于 | Android |
> | 官网 | [flyme.com](https://www.flyme.com/) |
>
> </div>

## 简介

Flyme 是由魅族科技开发的，基于 Android 的手机操作系统。[^wiki]

2026年2月27日，魅族公告「暂停国内手机新产品自研硬件项目」，并称正在接洽第三方硬件合作伙伴，原有业务不受影响。[^49821]
派财经的文章称，魅族计划重点关注 Flyme 开放生态和 AI 服务。[^61020]

## 截图功能附带二维码的争议

> [!info]+ 相关主题
>
> 此章节被收录到了 [隐蔽的追踪水印主题](../../theme/隐蔽的追踪水印主题.md)。

2017年5月16日，魅族手机用户 Pandaria98 在简书发文说，用系统自带的截图功能截图时，图片会被加上全屏的二维码水印。[^47f3d]
2016年11月30日，魅族发布 Flyme 6。[^55013] Pandaria98 说，从正式版推出到 2017年5月 中旬，稳定版一直带有这个功能。测试手机是魅族 PRO 6，装的是当时官网上最新的稳定版 Flyme 6.0.2.0A。[^47f3d]
知乎上有人转述魅族的说法，称功能三个月前已经从全部机型去掉，后来的稳定版都没有。V2EX 用户随后用魅蓝 note2 和装有稳定版的 MX4 仍能复现。[^61719]

水印在手机上几乎看不出来，在电脑上可能完全看不见。截图发布到会压缩图片的网站以后，色块才变得明显。把压缩后的图片调整色阶、提高对比度再反色，就能得到可以识别的二维码。[^47f3d]

### 二维码

文章公开了三张截图的识别结果，其中「\*」是作者为了保护隐私替换的字符：[^47f3d]

`#192#168#0#115#,460013*****8248#A10ABN****3H#m1metal`

`#---#---#---#---#460011*****2453#95AQACQ****M7#MX6#`

`#---#---#---#---#460023*****9130,460009*****0563#80QBC***JFY#PRO6#`

内容依次是 IP 地址、SIM 卡的识别码 IMSI、设备序列号和手机型号。第一张截图里是内网 IP 地址，后两张的 IP 地址为空，作者推测第二张是断网时截的。
第三张来自作者自己的双卡手机，所以有两个 IMSI，与手机实际的 IMSI 吻合。[^47f3d]

### 测试

根据 [Pandaria98](https://github.com/Pandaria98) 的测试，背景颜色较深的系统截图会出现二维码，浅色背景的不会，用第三方软件 fooView 截图也没有水印。[^47f3d]
魅族则说所有截图都会加上水印，只是在特定的图片里比较明显。[^47f3d] Pandaria98 没有写明是否用取色器检查过浅色截图。

### 官方回应

2017年5月16日 晚上，Pandaria98 在文章里公布了与魅族官方人员的对话。魅族称，二维码水印是为了防止 Flyme 6 的信息在 2016年11月 的内测阶段泄露，
二维码只包含 IP 地址、IMEI 号、SIM 卡序列号、是否是量产机型、是否为移动用户的信息，不涉及电话号码和 Flyme 账号。[^47f3d]

> [!quote]+ 与魅族官方人员的对话[^47f3d]
>
> 1\. 内测版本存在的机制，为什么会被延续到稳定版本的固件并且持续至今？
>
> 主要原因还是由于工作疏漏。内测版和稳定版使用同一套代码，我们在内测结束后未及时移除该功能。但我们在最新体验版中已经移除相关代码。您现在可以到Flyme官网下载体验版即可解决了。
>
> 2\. 加水印是如何防止内测版本的信息被泄露？是根据二维码识别出来的设备，停止该设备的内测推送么？
>
> 水印包含有手机SN、IMEI等信息，对于参与内部测试人员，我们都有SN信息登记，如内测版本泄漏，我们可追溯到泄露者。
>
> 3\. 是所有的截图都会被加上水印么？根据我的测试，只有颜色较深的图片才会被加上水印，如果是为了防止泄露，为什么不对所有的图片加水印？
>
> 是所有截图都会加上水印的。并不是因为颜色深而加上的水印，只是在特定图片（例如像您遇到的这种场景）中会比较明显。（水印做的隐蔽是为了防泄密的保护手段）
>
> 4\. 对于设备信息被泄露不会导致用户信息被泄露的说法我无法信服
>
> 水印信息仅包含IMEI、SN、IMSI、IP地址和机型名称——以上设备信息。并不涉及其他信息，不会导致用户信息被泄露。
>
> 5\. 如果仅仅是为了识别用户，为什么要加入 IP 地址这个信息？
>
> 加入IP是为了区分泄漏机器处于公司内网还是外网。（内测阶段的安全管理，原则上内部测试机器是不允许带出公司的）

2017年5月17日，Pandaria98 要求魅族公开道歉，并希望在新的稳定版更新日志里说明此事。
魅族答复说，工程师在 2月27日 已经从体验版移除相关代码，但稳定版改为每季度发布，代码在那之前就已冻结，所以功能留在了稳定版。[^47f3d]

## 相关内容

> [!abstract]+ 相关链接
>
> +   《[如何评价魅族系统截图时添加二维码水印，泄露设备信息的行为？](https://www.zhihu.com/question/59919887)》, 知乎.（参照 2022-02-19, [Internet Archive](https://web.archive.org/web/20220219091853/https://www.zhihu.com/question/59919887)）

[^logo]: 《[File:Flyme logo (black).svg](https://commons.wikimedia.org/wiki/File:Flyme_logo_%28black%29.svg)》《[File:Flyme logo (white).svg](https://commons.wikimedia.org/wiki/File:Flyme_logo_%28white%29.svg)》, Wikimedia Commons.（参照 2026-12-30）

[^wiki]: 《[Flyme](https://zh.wikipedia.org/wiki/Flyme)》, 维基百科.（参照 2026-12-30）

[^49821]: 周玲, 《[魅族官宣战略转型：业务停摆不实，暂停国内手机新产品自研硬件项目](https://www.thepaper.cn/newsDetail_forward_32649821)》, 澎湃新闻, 2026-02-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260720163514/https://www.thepaper.cn/newsDetail_forward_32649821)）

[^61020]: 派财经, 《[魅族暂停国内新手机自研项目，试图以AI重构Flyme生态新棋局](https://www.jiemian.com/article/14061020.html)》, 界面新闻, 2026-03-03.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260616152811/https://www.jiemian.com/article/14061020.html)）

[^47f3d]: Pandaria98, 《[魅族系统截图被附上全屏二维码水印，其中包含设备信息](http://www.jianshu.com/p/a1119d547f3d)》, 简书, 2017-05-16.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20170922101101/http://www.jianshu.com/p/a1119d547f3d)）

[^55013]: 刘学文, 《[首发联发科 P20 不够，魅族这次还发了三星芯真旗舰 PRO6 Plus](https://www.ifanr.com/755013)》, 爱范儿, 2016-11-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20161130190607/http://www.ifanr.com:80/755013)）

[^61719]: zangev5, 《[听说魅族系统截图会被附上全屏二维码水印](https://www.v2ex.com/t/361719)》, V2EX, 2017-05-16.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220219093321/https://www.v2ex.com/t/361719)）
