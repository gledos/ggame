---
title: GFWatch
description: "记录多伦多公民实验室等机构的研究员创建GFWatch平台测量中国防火长城的DNS审查情况，9个月内测试5.34亿域名，发现31.1万个被审查域名及首次观察到的基于地理位置的封锁行为。"
published: true
date: "2022-06-13T13:48:45"
tags:
- gfw
editor: markdown
dateCreated: "2021-11-03T17:19:28"
---

## 简介

> 加拿大多伦多公民实验室、纽约 Stony Brook、加州伯克利等研究机构的研究员[创建了一个大规模测量平台 GFWatch（PDF）](https://web.archive.org/web/20210927132854/https://www.usenix.org/system/files/sec21-hoang.pdf) 去测量 Great Firewall。在 9 个月内，他们平均每天扫描 411M 的域名，共测试了 534M 个域名，探测到了 311K 个被审查的域名，在逆向工程防火墙使用的正则表达式之后研究人员认为有 41K 个域名是被误杀的。研究人员还发现了 1,781 个 IPv4 和 1,799 IPv6 地址被用于伪造 DNS 响应，首次观察到了基于地理位置的封锁行为。[^GFWatch]

[^GFWatch]: [测量 Great Firewall - 奇客Solidot](https://web.archive.org/web/20210927132854/https://www.solidot.org/story?sid=69067)

## 全文

+ [How Great is the Great Firewall? Measuring China’s DNS Censorship](/src/anti-censorship/GFWatch/sec21-hoang.pdf)

> [!abstract]+ 相关链接
> + [4所大學團隊每日測試4億個網域研究「防火長城」，發現有31萬網域被擋下、部分的封鎖只是「意外」 - The News Lens 關鍵評論網](https://web.archive.org/web/20210713174731/https://www.thenewslens.com/article/153597)
