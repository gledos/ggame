---
title: AirDrop
description: "苹果设备的近距离文件传输功能。2022年11月 起，大陆 iPhone 的「所有人」接收选项限时 10 分钟，次月起随 iOS 16.2 推广到全球；大陆的取证机构能从接收者的手机里查出发送者的手机号，协助警方找人。"
teaser: "大陆先把「所有人」限时 10 分钟，取证机构还能查出发送者的手机号。"
date: "2026-12-31T14:18:49"
dateCreated: "2022-10-21T10:13:05"
search_aliases: [隔空投送]
banner:
  scene: full-airdrop
---

## 简介

> [!summary inline end]+ AirDrop
>
> ![AirDrop 的标志，一圈圈蓝色的圆弧，下方是三角形缺口](https://media.gledos.science/ggame/company/Apple/AirDrop/logo.svg){ id="fnref:logo" width="120" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | AirDrop<br>隔空投送 |
> | --- | --- |
> | 开发者 | [Apple](index.md) |
> | 平台 | iOS、iPadOS、macOS |
> | 首次发布 | 2011-07（OS X 10.7）[^pStore]<br>2013（iOS 7）[^iOS7] |
> | 类型 | 文件传输 |
> | 使用说明 | [Apple 支持](https://support.apple.com/zh-cn/119857) |
> | 大陆状态 | 接收「所有人」限时 10 分钟，与其他地区相同[^19857][^aeli162] |
>
> </div>

AirDrop（隔空投送）是苹果设备的文件传输功能，用蓝牙和 Wi-Fi 在附近的设备之间直接传送文件，[^china] 不用连接网络，[^iOS7] 也可以传给陌生人。[^35720]
它最先用于 OS X 10.7，后来加入 iOS 7。[^pStore][^iOS7]

## 查找匿名发送者 { #安全问题 }

### 手机号的哈希值

AirDrop 默认只显示通讯录里的联系人。[^tegithubio] AirDrop 有一些便利，双方是联系人时，会显示联系人的名称。
为了判断双方是不是联系人，AirDrop 的分享方会广播自己手机号和电子邮箱的部分 SHA-256 哈希值，由接收方的设备与通讯录比对。
手机号的组合有限，哈希值很容易被破解。[^edoit]

2019年5月，德国达姆施塔特工业大学的研究者把这个问题告诉苹果公司，2020年10月 又提供了保护隐私的开源替代方案 PrivateDrop。[^tegithubio]
2021年4月 对外公开时，苹果公司既没有承认问题，也没有表示正在修复。[^edoit][^tegithubio] 论文在同年 8 月的 USENIX Security 上发表。[^PrivateDrop]
2024年1月，达姆施塔特工业大学发文称，苹果公司曾告诉研究者，漏洞会随 2022 年的 iOS 16 修复，但到这时仍未实现。[^crossing]

2022年2月24日，研究者 Brandon Epstein、Benjamin Klein 和 Derek Feuerstein 发表论文，介绍怎样从运行 iOS 15 的接收方 iPhone 里，读取系统诊断日志（sysdiagnose），找到发送者手机号的部分哈希值，再按可能的美国区号穷举出完整号码。
研究者同时发布了 Python 程序，填入哈希值前后各 5 位，以及美国或加拿大的区号，就能得到几乎唯一的结果。[^15022]

2022年9月23日，微信公众号「数据安全与取证」发表了这篇论文的译文，[^7hJde] 后来译文被发布者删除。[^060677]

> [!note]- 原创研究：手机号的破解难度
>
> 美国的电话号码格式是 +(1)(425) 555-0100，除去国际电话区号 +1，由三位区号和 7 位号码组成，确定区号后剩下 1000 万种组合，优先穷举当地的区号，用研究者的 Python 程序不到一分钟就能找到。
> 大陆的手机号由 3 位网络识别号、地区编码和用户号码组成，手机也是据此显示归属地和运营商。确定前三位后剩下 1 亿种组合，难度可能稍高，但应该不会高出太多。
> 这个程序只用于测试，没有适配多核，效率也不一定是最好的，改进之后，理论上可以在个人电脑上算出大陆的手机号。
>
> 使用显卡计算会更快，GTX 1080 Ti 用 hashcat 每秒能算大约 44 亿次 SHA-256。不过 hashcat 似乎不支持只有首尾片段的哈希值，没有实际测试。
>
> 下文的盘古石在演示里给出了示例手机号和哈希值，在手机号前加上国际区号「86」再计算 SHA-256，结果与它给出的首尾各 5 位一致。

### 大陆的取证工具

2022年10月20日，奇安信旗下的取证团队盘古石宣布，自家的手机取证软件已经支持 AirDrop 溯源：先提取接收方 iPhone 的数据，再用软件工具箱里的转换工具，把哈希值还原成发送者的手机号。iOS 9.0～15.4.1 可以直接提取，其他设备也有手工获取哈希值的办法，几乎支持全部设备和版本。
从转载的内容来看，Lia 推测，这个工具可能是在本地运行的。
盘古石称，AirDrop 被人用来在公共场合向他人发送非法图片，难以调查取证。这个团队的客户包括公安、党政机关、司法机关和行政执法部门。[^1361437]

2024年1月8日，北京市司法局的微信公众号「京司观澜」发文，介绍北京网神洞鉴司法鉴定所受公安机关委托，为 AirDrop 溯源的案例。
有人在北京地铁里收到「带有不当言论的视频」后报案，鉴定所从收件人的 iPhone 日志里找到发送者的设备名，以及手机号和邮箱的部分哈希值，
再制作「彩虹表」还原，帮助警方确定了多名涉案嫌疑人。[^35720]

## 接收「所有人」限时 10 分钟 { #限制 }

AirDrop 的接收范围原本有「接收关闭」「仅限联系人」「所有人」三项，选「所有人」后一直有效。[^aeli162][^eoad]

2015年8月，英国广播公司报道，Lorraine Crighton-Smith 在伦敦的火车上，收到陌生人用 AirDrop 发来的阴茎照片，随后报警。这类骚扰称为 [Cyberflashing](https://en.wikipedia.org/wiki/Cyberflashing)。
英国交通警察称，有专门的网络犯罪部门可以分析手机，追查发送者的设备。不过她当时拒绝了照片，警方调查后称没有技术证据可用，只作为情报记录。
网络安全顾问 Ken Munro 建议，AirDrop 闲置 10 分钟左右就应恢复默认的「仅限联系人」。苹果公司的发言人拒绝置评。[^89225]

2022年11月10日，iOS 16.1.1 发布，更新日志只写了修正错误和安全性更新，没有提到大陆 iPhone 的 AirDrop 会受到限制。[^eoad] 此前几周，有人在大陆用 AirDrop 分享政治敏感内容。[^china]
9to5Mac 的读者发现，在大陆购买的 iPhone 选择「所有人」后，只能维持 10 分钟，同时发布的 iOS 16.2 第二个测试版也有这项限制。读者还指出，限制按硬件型号判断，其他地区购买的 iPhone 不受影响。
有人猜测，这是大陆监管部门的要求，为了防止有人匿名传播有害内容和反政府的内容。[^eoad]
苹果公司称，此举是为了减少不请自来的文件，来年会推广到全球。[^china]

2022年12月8日，iOS 16.2 的测试版把限制推广到所有地区，「所有人」改为「所有人（10 分钟）」，到时间后恢复成「仅限联系人」。[^aeli162][^900954][^imits]
苹果公司称，当初增加限制，是为了减少商场、机场等拥挤场所的垃圾内容。[^aeli162]

Lia 认为，这显然与垃圾内容无关，因为 Cyberflashing 早在 2015年8月 就已经出现了，当时苹果公司的发言人拒绝置评。

2025年12月，iOS 26.2 增加了隔空投送代码，陌生人之间输入代码后，30 天内可以互相投送，「所有人（10 分钟）」仍然保留。[^works][^19857]

## 监管规定的征求意见稿

2023年6月6日，国家互联网信息办公室公布 [近距离自组网信息服务管理规定](../../rule/国家互联网信息办公室/近距离自组网信息服务管理规定.md) 的征求意见稿，
要求用蓝牙、Wi-Fi 传送信息的服务默认关闭接收，接收要限定时长，到时自动关闭，每次配对都要双方确认，未经接收者同意不得显示缩略图。[^98029]
征求意见稿没有点名 AirDrop。[^02907] 《华尔街日报》认为，这是针对 AirDrop 以及类似技术的限制，近年来在大陆和香港的抗议活动中用过的 AirDrop 及类似程序，将面临更严格的控制。[^2bda3][^02907]

到 2026年12月，没有查到这份规定正式公布的消息。[^search]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [MIUI](../小米/MIUI.md)

[^logo]: *[File:AirDrop logo.svg](https://commons.wikimedia.org/wiki/File:AirDrop_logo.svg)*, Wikimedia Commons.（参照 2026-12-30）

[^pStore]: *[Mac OS X Lion Available Today From the Mac App Store](https://www.apple.com/newsroom/2011/07/20Mac-OS-X-Lion-Available-Today-From-the-Mac-App-Store/)*, Apple, 2011-07-20.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20171009212338/https://www.apple.com/newsroom/2011/07/20Mac-OS-X-Lion-Available-Today-From-the-Mac-App-Store/)）

[^iOS7]: *[Apple Unveils iOS 7](https://www.apple.com/newsroom/2013/06/10Apple-Unveils-iOS-7/)*, Apple, 2013-06-10.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20170717033336/https://www.apple.com/newsroom/2013/06/10Apple-Unveils-iOS-7/)）

[^19857]: 《[在 iPhone 或 iPad 上隔空投送的使用方法](https://support.apple.com/zh-cn/119857)》, Apple 支持.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261014104525/https://support.apple.com/zh-cn/119857)）

[^china]: Rita Liao, Catherine Shu, *[Apple limits AirDrop ‘Everyone’ option to 10 minutes in China](https://techcrunch.com/2022/11/09/apple-limits-airdrop-everyone-option-to-10-minutes-in-china/)*, TechCrunch, 2022-11-09.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20260915152938/https://techcrunch.com/2022/11/09/apple-limits-airdrop-everyone-option-to-10-minutes-in-china/)）

[^edoit]: Dan Goodin, 《[Apple’s AirDrop leaks users’ PII, and there’s not much they can do about it](https://web.archive.org/web/20220827001611/https://arstechnica.com/gadgets/2021/04/apples-airdrop-leaks-users-pii-and-theres-not-much-they-can-do-about-it/)》, Ars Technica, 2021-04-24. (参照 2022-10-21).

[^tegithubio]: *[Breaking and Fixing Apple AirDrop](https://privatedrop.github.io/)*, PrivateDrop.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20260511134320/https://privatedrop.github.io/)）

[^PrivateDrop]: Alexander Heinrich, Matthias Hollick, Thomas Schneider, Milan Stute 与 Christian Weinert, *[PrivateDrop: Practical Privacy-Preserving Authentication for Apple AirDrop](https://www.usenix.org/conference/usenixsecurity21/presentation/heinrich)*, 30th USENIX Security Symposium, 2021-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211128120228/https://www.usenix.org/conference/usenixsecurity21/presentation/heinrich)）

[^crossing]: Daniela Fleckenstein, *[Failing to act: Apple’s AirDrop leaves activists vulnerable](https://www.crossing.tu-darmstadt.de/news_events/crossing_details_294784.en.jsp)*, TU Darmstadt, 2024-01-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20240223212654/https://www.crossing.tu-darmstadt.de/news_events/crossing_details_294784.en.jsp)）

[^15022]: Brandon Epstein, Benjamin Klein 与 Derek Feuerstein, [Analysis of sysdiagnose in iOS 15 to identify the sending phone number of AirDrop data](http://doi.org/10.1111/1556-4029.15022), _Journal of Forensic Sciences_, vol. 67, no. 4, 页码 1704–1707, 2022年2月24日, doi: 10.1111/1556-4029.15022.

[^7hJde]: 石冀, 《[通过分析iOS 15中的sysdiagnose日志确定AirDrop数据的发送电话号码](https://archive.ph/7hJde "https://mp.weixin.qq.com/s?__biz=MzIyNzU0NjIyMg==&mid=2247486982&idx=1&sn=de4a3bc40565ef4b9de8ed9e79c95095&chksm=e85ecb07df294211d6af9c4b29c32a5aed6feadac70a938f8414170debc2cbfe6fcf04460677")》, 数据安全与取证, 2022-09-23. (参照 2022-10-21).

[^060677]: 打开 [译文的原网址](https://mp.weixin.qq.com/s?__biz=MzIyNzU0NjIyMg==&mid=2247486982&idx=1&sn=de4a3bc40565ef4b9de8ed9e79c95095&chksm=e85ecb07df294211d6af9c4b29c32a5aed6feadac70a938f8414170debc2cbfe6fcf04460677)，提示「该内容已被发布者删除」。（参照 2026-12-30）

[^1361437]: 《[AirDrop取证、投递设备手机号溯源，现已发布](https://web.archive.org/web/20221020201549/https://cn-sec.com/archives/1361437.html)》, CN-SEC 中文网, 2022-10-20. (参照 2022-10-21).附言：转载自微信公众号「盘古石取证」。

[^35720]: 蒋子文, 《[快速锁定苹果手机“隔空投送”不当信息发送源，司法鉴定所突破技术难题](https://m.thepaper.cn/newsDetail_forward_25935720)》, 澎湃新闻, 2024-01-08.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20240205194446/https://m.thepaper.cn/newsDetail_forward_25935720)）

[^89225]: Sarah Bell, 《[Police investigate 「first cyber-flashing」 case](https://web.archive.org/web/20221125173311/https://www.bbc.com/news/technology-33889225)》, BBC News, 2015-08-13. 参照: 2022-12-09. [Online].

[^eoad]: Filipe Espósito, 《[Apple to restrict ‘Everyone’ option in AirDrop to 10 minutes in China with iOS 16.1.1 [U]](https://web.archive.org/web/20221109212240/https://9to5mac.com/2022/11/09/everyone-option-airdrop-10-minutes-china/)》, 9to5Mac, 2022-11-09. (参照 2022-11-10).

[^aeli162]: Juli Clover, 《[Apple Expanding 10-Minute 「Everyone」 AirDrop Limit to All Users With iOS 16.2](https://web.archive.org/web/20221208130750/https://www.macrumors.com/2022/12/07/airdrop-everyone-limit-ios-16-2/)》, MacRumors, 2022-12-07. (参照 2022-12-09).

[^900954]: Aowuwu, 《[中国不再独占"Everyone for 10 mins"的 AirDrop](https://web.archive.org/web/20221209001947/https://v2ex.com/t/900954)》, V2EX, 2022-12-08. (参照 2022-12-09).

[^imits]: Sarah Perez, *[Apple changes AirDrop security for all with iOS 16.2 after backlash over restrictions in China](https://techcrunch.com/2022/12/07/apple-changes-airdrop-security-for-all-with-ios-16-2-after-backlash-over-restrictions-in-china/)*, TechCrunch, 2022-12-07.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20260814213858/https://techcrunch.com/2022/12/07/apple-changes-airdrop-security-for-all-with-ios-16-2-after-backlash-over-restrictions-in-china/)）

[^works]: Ryan Christoffel, *[iOS 26.2 adds new ‘AirDrop codes’ feature, here’s how it works](https://9to5mac.com/2025/12/12/ios-26-2-adds-new-airdrop-codes-feature-heres-how-it-works/)*, 9to5Mac, 2025-12-12.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20251212203105/https://9to5mac.com/2025/12/12/ios-26-2-adds-new-airdrop-codes-feature-heres-how-it-works/)）附言：原网页在 2026-01-14 更新，标题已改。

[^98029]: 问舟, 《[隔空投送默认关闭，网信办就《近距离自组网信息服务管理规定（征求意见稿）》公开征求意见](https://www.ithome.com/0/698/029.htm)》, IT之家, 2023-06-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230606132838/https://www.ithome.com/0/698/029.htm)）

[^2bda3]: Yoko Kubota, 《[中国国家安全整治行动盯上苹果AirDrop类服务](https://web.archive.org/web/20230610185345/https://cn.wsj.com/articles/中国国家安全整治行动瞄准苹果公司airdrop文件共享程序-d232bda3)》, 华尔街日报中文网, 2023-06-10. (参照 2023-09-23).

[^02907]: 早报, 《[美媒：中国国家安全整治行动盯上苹果AirDrop类服务](https://web.archive.org/web/20230610065006/https://www.zaobao.com.sg/realtime/china/story20230610-1402907)》, 早报, 2023-06-10. (参照 2023-09-23).

[^search]: 在搜索引擎搜「近距离自组网信息服务管理规定」，只找到征求意见稿和当时的报道。（参照 2026-12-29）
