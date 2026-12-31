---
title: 黑客论坛 XSS
description: "XSS 是俄语网络犯罪论坛，前身是 DaMaGeLaB。2021年5月 禁止所有推广勒索软件的话题。2025年7月 疑似管理员在乌克兰被捕，域名 xss.is 被法国和乌克兰的执法机构查封。"
date: "2026-12-31T12:03:52"
banner:
  scene: full-xss-forum
tags:
- 论坛
dateCreated: "2021-05-17T14:18:41"
---

## 简介

> [!summary inline end]+ XSS
>
> <div markdown=1 class="infobox">
>
> | 名称 | XSS<br>DaMaGeLaB（前身） |
> | --- | --- |
> | 类型 | 俄语网络犯罪论坛 |
> | 网址 | xss.is |
> | 上线时间 | 2018<br>前身 2004～2017 |
> | 状态 | 域名曾被查封（2025-07）<br>现在能打开登录页 |
> | GFW 状态 | [](https://en.greatfire.org/https/xss.is "GreatFire，2026-12-30 查询"){.gfw-partial} intermittent |
>
> </div>

XSS 是俄语的黑客论坛，用来交流漏洞、漏洞利用、恶意软件和网络渗透的知识。[^bc21]
它的前身是 DaMaGeLaB，从 2004 年运营到 2017 年管理员被捕时；2018 年，用 DaMaGeLaB 的部分备份以 xss.is 重开。[^krebs]
2025年7月 的报道称它是网络犯罪论坛，注册用户超过 5 万人。有人在论坛上出售恶意软件和被入侵系统的访问权限，也有人推广勒索软件即服务（RaaS）平台。[^bc25]

## 禁止勒索软件话题

2021年5月13日，论坛的所有者「Admin」发帖，禁止推广勒索软件的话题，包括勒索软件的下线计划、出租和出售，已有的主题会被删除。
据 BleepingComputer 概括，理由是勒索软件给论坛带来了不必要的关注，「has become dangerous and toxic」（已经变得危险且有毒）。
帖子还说，新手只想着加密文件换钱，勒索软件的炒作太多。[^bc21]
随后，勒索软件团伙 REvil 的代表表示不满。[^bc21]

> [!quote]+ 俄语黑客论坛禁止讨论勒索软件[^67770]
>
> 非常受欢迎的俄语黑客论坛 XSS [禁止了所有勒索软件话题](https://web.archive.org/web/20210516023525/https://www.bleepingcomputer.com/news/security/popular-russian-hacking-forum-xss-bans-all-ransomware-topics/)，此举是为了防止不必要的关注。勒索软件即服务的黑帮如 REvil、LockBit、DarkSide、Netwalker 和 Nefilim 经常在 XSS 上招募下线。在 DarkSide 加密了 Colonial Pipeline 干扰了美国燃油管道运营之后，执法机构和安全研究员越来越多的开始搜寻勒索软件黑帮以及推广勒索软件的网站。XSS 论坛的管理员称，勒索软件主题危险且有毒。

## 域名被查封

法国当局的公告说，2021年7月2日，巴黎检察院的网络犯罪部门立案调查，后来监听了 Jabber 即时通讯服务器 thesecure.biz，
截获的消息显示了许多网络犯罪和勒索软件活动，这些活动获利至少 700 万美元。
据 BleepingComputer 报道，后来的另一次监听查出了疑似论坛管理员的人，2024年9月，办案人员前往实地调查。[^bc25]

2025年7月22日，应巴黎检察院的要求，乌克兰警方在欧洲刑警组织的协助下，在基辅[^krebs] 逮捕了疑似 XSS 管理员的人，法国警察在场。[^bc25]
当局称，这名嫌疑人还充当交易的担保人，调解网络罪犯之间的纠纷，多年来从佣金和广告中获利 700 多万欧元。[^heise]
7月23日，论坛用户发现无法在讨论此事的主题里回帖。随后 xss.is 显示查封通知：[^bc25]

> [!quote]+ xss.is 的查封通知[^bc25]
>
> This domain has been seized by la Brigade de Lutte Contre la Cybercriminalité with assistance of the SBU Cyber Department.
>
> （译文）本域名已由打击网络犯罪大队查封，乌克兰国家安全局网络部门协助。

打击网络犯罪大队属于巴黎警察局的司法警察部门。[^bc25]

论坛的 Tor 地址当天也离线，后来恢复。许多用户猜测，欧洲刑警组织已经接管论坛，正在监看。[^heise]

查封通知贴出后不久，论坛在新的 Tor 地址重开。原来的版主全部被免职，没有说明理由；旧用户的账户余额归零，要交押金才能在新论坛注册。
新的管理员说，已经和原来的所有者取得联系，这些变动是为了重建安全和信任。安全记者 Brian Krebs 在 2025年8月 写道，大多数老用户似乎仍与重开的论坛保持距离。[^krebs]

2026年12月，xss.is 能够打开，显示论坛的登录页。[^now]

[^bc21]: Lawrence Abrams, *[Popular Russian hacking forum XSS bans all ransomware topics](https://www.bleepingcomputer.com/news/security/popular-russian-hacking-forum-xss-bans-all-ransomware-topics/)*, BleepingComputer, 2021-05-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210516023525/https://www.bleepingcomputer.com/news/security/popular-russian-hacking-forum-xss-bans-all-ransomware-topics/)）

[^67770]: WinterIsComing, 《[俄语黑客论坛禁止讨论勒索软件](https://www.solidot.org/story?sid=67770)》, Solidot, 2021-05-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210517135946/https://www.solidot.org/story?sid=67770)）

[^krebs]: Brian Krebs, *[Who Got Arrested in the Raid on the XSS Crime Forum?](https://krebsonsecurity.com/2025/08/who-got-arrested-in-the-raid-on-the-xss-crime-forum/)*, Krebs on Security, 2025-08-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250806122510/https://krebsonsecurity.com/2025/08/who-got-arrested-in-the-raid-on-the-xss-crime-forum/)）

[^bc25]: Bill Toulas, *[Ukraine arrests suspected admin of XSS Russian hacking forum](https://www.bleepingcomputer.com/news/security/ukraine-arrests-suspected-admin-of-xss-russian-hacking-forum/)*, BleepingComputer, 2025-07-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230080021/https://www.bleepingcomputer.com/news/security/ukraine-arrests-suspected-admin-of-xss-russian-hacking-forum/)）附言：文中说论坛从 2013 年开始活动。

[^heise]: Christopher Kunz, *[Cybercrime hotspot XSS: Admin arrested, forum confiscated – or not?](https://heise.de/-10498359)*, heise online, 2025-07-24.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230084932/https://www.heise.de/en/news/Cybercrime-hotspot-XSS-Admin-arrested-forum-confiscated-or-not-10498359.html)）

[^now]: 访问 `https://xss.is/`，网页标题是「Вход | XSS.is (ex DaMaGeLaB)」。（参照 2026-12-30）附言：只看到登录页，不清楚由谁运营。
