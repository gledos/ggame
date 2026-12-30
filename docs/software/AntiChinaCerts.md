---
title: AntiChinaCerts
description: "chengr28 开发的证书吊销工具，后改名 RevokeChinaCerts，可停用 CNNIC、沃通等大陆机构的根证书和伪造的网站证书。GitHub 仓库曾获 3,524 个 Star，2019 年下半年被作者移除。"
date: "2026-12-30T13:18:37"
tags:
- github
dateCreated: "2022-05-07T16:18:13"
banner:
  scene: full-antichinacerts
---

## 简介

> [!summary inline end]+ AntiChinaCerts
>
> <div markdown=1 class="infobox">
>
> | 名称 | AntiChinaCerts<br>RevokeChinaCerts<br>全自动可疑证书吊销工具 |
> | --- | --- |
> | 开发者 | [chengr28](../people/chengr28.md) |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux（实验性）<br>:material-android: Android[^gr] |
> | 首次发布 | 2014-09-26 或更早[^135921] |
> | 类型 | 证书管理工具 |
> | 官网 | <https://github.com/chengr28/RevokeChinaCerts><br>已删除 |
>
> </div>

AntiChinaCerts 是一款吊销可疑证书的工具，后来改名为 RevokeChinaCerts，[^135921][^gr] 作者是 [chengr28](../people/chengr28.md)。
在 Windows 上，它先删除 CNNIC 等大陆机构的根证书和伪造的网站证书，再把它们加入吊销列表，让系统不再信任这些证书。在 Android 上则不能完全禁用。[^v1]

> [!context]- 背景说明：根证书
>
> 网站的证书由证书颁发机构（CA）签发，浏览器会顺着证书链查到根证书，确认证书是否可信。
> 操作系统和浏览器通常各有一批受信任的根证书。[^le]

2014年9月26日，chengr28 在 V2EX 介绍了这款工具。据 chengr28 说，它写于发帖的几年前，当时 CNNIC 根证书正引起争议，此后一直放在 SkyDrive 上，发帖前不久有人提起，才发布到 GitHub。
当时仓库名是 AntiChinaCerts。[^135921]

2019年8月11日，仓库已有 3,524 个 Star、504 个复刻，提供 Windows、macOS、Linux 和 Android 的用法，其中 Linux 标为实验性。[^gr]

## 吊销的证书

工具分为 Base、Extended 和 All 三个版本，后一个版本包含前一个版本的名单。
名单多次变动，最初介绍时，Base 版只有 CNNIC 的两张证书，2014年10月3日 又加入了 Yahoo 中间人攻击中的假证书。[^135921]
下表来自标注为 2014年10月5日 的说明文件。[^v1]

| 证书 | 所属机构 |
| --- | --- |
| **Base** | |
| Fake GitHub.Com(2013-01-25) | 伪造的 GitHub 证书 |
| Fake Google.Com(2014-07-24) | 伪造的 Google 证书 |
| Fake Yahoo.Com(2014-09-23) | 伪造的 Yahoo 证书 |
| Fake Hotmai.Com(2014-10-02) | 伪造的 Microsoft 证书 |
| CNNIC ROOT | [CNNIC](../serviceprovider/CNNIC.md) |
| China Internet Network Information Center EV Certificates Root | [CNNIC](../serviceprovider/CNNIC.md) |
| **Extended** | |
| CFCA GT CA | 中国金融认证中心 |
| CFCA EV ROOT | 中国金融认证中心 |
| UCA Global Root | 上海市数字证书认证中心 |
| UCA Root | 上海市数字证书认证中心 |
| UCA EV Root | 上海市数字证书认证中心 |
| **All** | |
| ROOTCA | 国家商用密码管理办公室 |
| SRCA | 中铁数字证书认证中心 |
| Certification Authority of WoSign | 沃通CA |
| CA 沃通根证书 | 沃通CA |
| Class 1 Primary CA/WoSign 1999 | 沃通CA |
| China Trust Network(1) | 天威诚信数字认证中心 |
| China Trust Network(2) | 天威诚信数字认证中心 |
| China Trust Network(3) | 天威诚信数字认证中心 |

伪造的 GitHub 和 Google 证书，都是 [GFW](../censorship/技术/GFW.md) 对 [GitHub](../website/GitHub.md) 和 Google 发起中间人攻击时用的。[^v1][^gh_mitm]
其中 Google 的一次发生在 2014 年。据 GreatFire，从 8月28日 起，有教育网用户反映打开 Google 时收到证书无效的警告，GreatFire 判断是大陆当局发起了攻击。安全公司 Netresec 应 GreatFire 的请求分析网络数据，确认这是中间人攻击，而且来自大陆。[^gh_mitm]

2019年8月3日，名单最后一次更新。[^gr][^mq]
此时，网络连接用的证书名单里，三个版本的范围是：

+   **Base**：主要有 CNNIC 的证书、伪造的 GitHub、Google、Facebook、iCloud、Yahoo、Hotmail 证书，还新增了阿联酋 DarkMatter、哈萨克斯坦 Qaznet 等国外的证书。12306 使用的 SRCA 也移到了这里，另有百度、巨人网络和国家广播电视总局的证书。[^gr][^v2]
+   **Extended**：大陆的证书颁发机构，包括沃通、中国金融认证中心、上海市数字证书认证中心和广东的 GDCA。另有 StartCom。[^v2]
+   **All**：加入了台湾、香港和澳门的证书，例如中华电信、香港邮政和澳门邮政的证书，说明里标为实验版本。[^v2]

## 移除仓库

2019年8月11日 之后，2019年10月3日 之前的某个时间，作者 chengr28 移除了 GitHub 仓库。

8月11日，仓库还能打开。[^gr]
10月3日，有人在 V2EX 的介绍帖里问「作者还在吗?」。[^135921]
10月27日，[新·品葱](../website/新品葱.md)用户 vpxuz 发帖说，收藏的仓库「已经被删除了」，并分享了自己年初下载的备份。[^7130]
另一份[完整备份](https://github.com/masquey/RevokeChinaCerts)创建于 10月8日，最后一次提交就是 8月3日 的更新。[^mq]

2020年3月，Arch 用户软件仓库有留言说，据留言者所知，chengr28 删除了自己的全部项目，包括本地 DNS 服务器 Pcap_DNSProxy。[^aur]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [chengr28](../people/chengr28.md#删除账号)：作者删除仓库、清理个人信息的经过。
> +   [GitHub](../website/GitHub.md)：2013年1月 的中间人攻击。

[^135921]: chengr28, 《[AntiChinaCerts 小工具，全自动吊销天朝证书](https://www.v2ex.com/t/135921)》, V2EX, 2014-09-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220507082619/https://www.v2ex.com/t/135921)）

[^v1]: *[chengr28/AntiChinaCerts](https://github.com/chengr28/AntiChinaCerts)*, GitHub, 2014-10-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20141009161531/https://github.com/chengr28/AntiChinaCerts)）附言：日期是说明文件标注的更新日期。

[^le]: 《[术语表](https://letsencrypt.org/zh-cn/docs/glossary/)》, Let's Encrypt, 2026-10-04.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230060013/https://letsencrypt.org/zh-cn/docs/glossary/)）

[^gr]: *[chengr28/RevokeChinaCerts](https://github.com/chengr28/RevokeChinaCerts)*, GitHub, 2019-08-11.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20190811025104/https://github.com/chengr28/RevokeChinaCerts)）

[^gh_mitm]: Erik Hjelmvik, *[Analysis of Chinese MITM on Google](https://www.netresec.com/?page=Blog&month=2014-09&post=Analysis-of-Chinese-MITM-on-Google)*, Netresec, 2014-09-04.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220416003810/https://www.netresec.com/?page=Blog&month=2014-09&post=Analysis-of-Chinese-MITM-on-Google)）

[^mq]: *[GitHub - masquey/RevokeChinaCerts: A Full Backup from https://github.com/chengr28/RevokeChinaCerts](https://github.com/masquey/RevokeChinaCerts)*, GitHub, 2019-10-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20201028191127/https://github.com/masquey/RevokeChinaCerts)）

[^v2]: *[RevokeChinaCerts/Shared/Documents/ReadMe_Online.md](https://github.com/masquey/RevokeChinaCerts/blob/master/Shared/Documents/ReadMe_Online.md)*, GitHub, 2019-10-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230045613/https://github.com/masquey/RevokeChinaCerts/blob/master/Shared/Documents/ReadMe_Online.md)）附言：这是别人上传的完整备份。

[^7130]: vpxuz, 《[【Github项目备份】全自动可疑证书吊销工具（chengr28）](https://pincong.rocks/article/7130)》, 新·品葱, 2019-10-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20200323022252/https://pincong.rocks/article/7130)）

[^aur]: *[pcap-dnsproxy](https://aur.archlinux.org/packages/pcap-dnsproxy)*, Arch User Repository, 2020-09-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260216114731/https://aur.archlinux.org/packages/pcap-dnsproxy)）
