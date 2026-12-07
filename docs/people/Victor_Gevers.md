---
title: Victor Gevers
description: "安全研究员 Victor Gevers 在 2019 年披露了 SenseNets 的个人信息暴露事件。条目收录他的公开记录，以及有关校园数据和社交网络监控的后续发现。"
published: true
date: "2022-11-04T07:04:40"
特殊标签标记: #无标签
editor: markdown
dateCreated: "2022-11-04T07:04:40"
---

## 简介

Victor Gevers 是荷兰黑客、安全研究人员，擅长披露漏洞，是隶属于非营利组织 <ruby>GDI 基金会<rp>(</rp><rt>GDI.foundation</rt><rp>)</rp></ruby>的研究员。

## SenseNets

2019年2月13日，Victor Gevers 在推特上披露了 SenseNets 的一个 MongoDB 数据库没有密码的暴露在网络上，而此数据库含有 256 万 5724 人的姓名、身份证号码、身份证签发日期、身份证到期日期、性别、国籍、家庭住址、出生日期、照片、雇主和 GPS 座标信息。而其中汉族占 54.9%，维吾尔族占 28.3% 所以 Victor Gevers 认为这个数据库所对应的用途是侧重于少数民族的。[^40451]

[^40451]: Victor Gevers, 「[These are the trackers which are connected the SenseNets database……](https://web.archive.org/web/20221016155839/https://twitter.com/0xDUDE/status/1096788937492840451?ref_src=twsrc^tfw)」, Twitter, 2019-02-13. (参照 2022-11-04).

备注：2015 年，少数民族占总人口的 8.5%。

## 智能学校相关

详情可以阅读 [智能学校](/unclear/智能学校.md#人脸识别) 条目。

## China PRISM

2022年3月3日，Victor Gevers 在推特上表示自己发现了一个社交网络的监控程序，看起来像是<ruby>美国国家安全局<rp>(</rp><rt>National Security Agency</rt><rp>)</rp></ruby>的<ruby>棱镜计划<rp>(</rp><rt>PRISM</rt><rp>)</rp></ruby>的复制品。它从六个社交平台上监控消息，并提取姓名、身份证号码、身份证照片、GPS 位置和网络信息，导入到一个在线的大型数据库。[^80192][^20190304] 六个社交平台分别是：

| 数据库名称 | 软件名称                                                 |
| ---------- | -------------------------------------------------------- |
| imsg       | IS语音 (iSpeak)                                          |
| qg         | 未知，有人认为是 [学习强国](/software/Xuexi_Qiangguo.md) |
| qqmesg     | [腾讯 QQ](/company/腾讯/QQ.md)                           |
| wwmsg      | 阿里旺旺                                                 |
| wxmsg      | [腾讯微信](/company/腾讯/微信.md)                        |
| yymsg      | YY                                                       |

[^80192]: Victor Gevers, 《[Can anyone (from China) identify these Messaging services?](https://web.archive.org/web/20221020040322/https://twitter.com/0xDUDE/status/1101909112131080192)》, Twitter, 2019-03-03. (参照 2022-11-04).

[^20190304]: 端小二, 《[黑客揭露中國大陸社交媒體信息被全面監控，自由聊天為何那麼難？](https://web.archive.org/web/20210629082011/https://theinitium.com/roundtable/20190304-roundtable-zh-haker-OxDUDE/)》, 端傳媒 Initium Media, 2019-03-04. (参照 2022-11-04).

## BreedReady

2022年3月10日，Victor Gevers 在推特上表示自己发现了一个奇怪的数据库，其中含有超过 180 万名女性，包括电话号码、地址、教育、位置、身份证号码、婚姻状况、少量 URL 是 fbcdn.net 的图片或者视频，以及一个名为 BreedReady 的信息。[^51616]

[^51616]: Victor Gevers, 「[In China, they have a shortage of women……](https://web.archive.org/web/20190311042142/https://twitter.com/0xDUDE/status/1104482014202351616)」, Twitter, 2019-03-10. (参照 2022-11-04).

之后 Victor Gevers 透露的截图显示了「镇登记」的字样。BreedReady = 1 的年龄是 18 ~ 39 岁，尚不明确其含义，而数据库被托管在山东一所大学。

备注：Breed 有孕育（动词）的意思。
