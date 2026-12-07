---
title: TCPioneer
description: "TCPioneer 是 Macronut 制作的 Windows TCP 保护程序，通过特制报文绕过 GFW 审查，2022年初更名为 GhosTCP。2022年9月 Fork 版本维护者 850710247liu 删除了 GitHub 帐号。"
published: true
date: "2022-09-07T09:36:02"
特殊标签标记: #无标签
editor: markdown
dateCreated: "2022-09-07T09:36:02"
---

## 简介

TCPioneer 是 Macronut 制作的适用于 Windows 的保护 TCP 连接不受干扰的程序，[^Macronut_TCPioneer] 之后在 2022 年的年初更名为 GhosTCP，[^macronut_ghostcp] TCPioneer 这个名称可能就被 850710247liu 创建的 Fork 版本使用了。[^850710247liu_TCPioneer]

[^Macronut_TCPioneer]: Macronut, 《[TCPioneer](https://web.archive.org/web/20200915135543/https://github.com/Macronut/TCPioneer)》, GitHub, 2020-09-15. (参照 2022-09-07).

[^macronut_ghostcp]: Macronut, 《[ghostcp](https://web.archive.org/web/20220424044513/https://github.com/macronut/ghostcp)》, GitHub, 2022-04-24. (参照 2022-09-07).

[^850710247liu_TCPioneer]: 850710247liu, 《[TCPioneer](https://web.archive.org/web/20220829130731/https://github.com/850710247liu/TCPioneer)》, GitHub, 2022-08-29. (参照 2022-09-07).

原理是构建不同寻常的 TCP/IP 数据包，即发出特制报文，从而绕过 GFW 的审查，[^Your_State_is_Not_Mine_zh_CN] 算是延续了西厢计划思想的后继技术。

[^Your_State_is_Not_Mine_zh_CN]: 《[# 你的状态不是我的](https://web.archive.org/web/20220806091341/https://rentry.co/Your_State_is_Not_Mine_zh_CN)》, 2017-11-01. (参照 2022-09-07). 论文原文：《[Your state is not mine: a closer look at evading stateful internet censorship](https://dl.acm.org/doi/10.1145/3131365.3131374)》

然后就能够直连 Google(hk)、YouTube(hk)、推特、电报(web)、Github、维基百科、H萌娘、Discord(web)、Pixiv、E-hentai、K岛(表.里.wiki)、伪基百科(cn.tw.hk)、Steam、Niconico 和 Mega 这些网站了。

## 删除帐号

2022年7月27日，Telegram 频道「风向旗参考快讯」发布了《SymTCP：规避全状态深度包检测与自动差异发现》这样的文章，最后提到了 850710247liu 创建的开箱即用的 TCPioneer。[^xhqcankao]

[^xhqcankao]: 风向旗参考快讯, 《[SymTCP：规避全状态深度包检测与自动差异发现](https://web.archive.org/web/20220907033917/https://t.me/s/xhqcankao/3316)》, Telegram, 2022-07-27. (参照 2022-09-07).

2022年9月1日 左右，[H萌娘无法访问](/website/萌娘百科.md#相关网站h萌娘无法访问) 事件发生了，一并发生的还有「H萌娘」管理员 850710247liu（悠远的苍穹）删除了 GitHub 帐号，后续的内容请查看 [H萌娘](/website/H萌娘.md) 条目。
