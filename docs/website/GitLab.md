---
title: GitLab
description: "代码托管平台。2024年12月，GitLab 通知大陆、香港和澳门的用户，将不再提供 GitLab.com 账号服务，要求迁移到极狐，免费账号逾期会被删除。条目收录通知原文、删除账号的期限和 2026 年的再次通知。"
date: "2026-12-31T12:03:52"
dateCreated: "2026-12-30T19:30:41"
search_aliases: [极狐, JiHu, gitlab.com, gitlab.cn]
---

## 简介

> [!summary inline end]+ GitLab
>
> ![GitLab 的标志，橙色狐狸头和单词 GitLab](https://media.gledos.science/ggame/website/GitLab/logo.svg#only-light){ width="180" data-footnote="gll" }
> ![GitLab 的标志，橙色狐狸头和单词 GitLab](https://media.gledos.science/ggame/website/GitLab/logo-white.svg#only-dark){ width="180" data-footnote="gll" }
> {: id="fnref:gll" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | GitLab |
> | --- | --- |
> | 类型 | 代码托管平台 |
> | 网址 | <https://gitlab.com/> |
> | 运营者 | GitLab Inc. |
> | 上线时间 | 2012 |
> | 状态 | 运营中（全球）<br>2024-12 通知停止账号服务（大陆、香港、澳门） |
> | GFW 状态 | gitlab.com<br>[](https://en.greatfire.org/https/gitlab.com "GreatFire，2026-12-30 查询"){.gfw-partial} intermittent<br>about.gitlab.com<br>[](https://en.greatfire.org/https/about.gitlab.com "GreatFire，2026-12-30 查询"){.gfw-blocked} blocked |
>
> </div>

GitLab 是代码托管平台，2011年10月8日 开始开发，2012 年开始招募 GitLab.com 的测试用户。[^story]
2021年3月18日，GitLab 宣布把技术和品牌授权给独立的中国公司<ruby>极狐<rt>JiHu</rt></ruby>，由极狐提供面向中国市场的 GitLab.cn。GitLab.cn 与 GitLab.com 不共用基础设施和数据。[^mpany]

## 停止提供账号服务

2024年12月，GitLab 通知大陆、香港和澳门的用户，将不再提供 GitLab.com 账号服务。[^80123] 12月20日，使用这三地 IP 地址的用户无法直接注册，会被跳转到极狐官网。12月21日，有人在 Misskey 上发帖说了这件事。[^f5c0a] 12月27日，自由亚洲电台用香港 IP 地址测试，也被转到极狐的网站。[^rfa24]
极狐称自己获得了 GitLab「独家、不可撤销的永久 IP 授权」（IP 指知识产权）。[^90539]
GitLab 的说明页写着，这三地的付费客户在合同到期后要改与极狐签约，免费用户应该联系极狐迁移。[^85749]

## 迁移通知

V2EX 用户 notifier 说，只要账号在这三地登录过，用户就会看到迁移到极狐的通知，60 天后账号会被删除；换到三地以外的 IP 地址登录后，通知就消失了。
同一帖里，有人用香港线路登录后也看到了通知，也有人用香港或大陆的 IP 地址登录后没有看到。[^99280]
还有用户收到英文的电子邮件，要求在 2025年2月18日 前完成迁移。[^80123] 2025年1月，GitLab 的工作人员在官方论坛上确认通知属实，又说这项变动只影响免费用户，也只有免费用户会收到通知。[^20085]

> [!quote]- Important Change to Your GitLab.com Account[^99280]
>
> Please be advised that GitLab can no longer service GitLab.com accounts for individuals and
> organizations located in Mainland China, Macao, and Hong Kong. Our system indicates that
> you are visiting GitLab from one of these locations. We advise you to transition your
> GitLab.com account from GitLab to JiHu. JiHu is an independent company with a localized
> GitLab offering that has exclusive rights to provide GitLab to individuals and organizations
> located in this region. You have 60 days to complete the transition, after which GitLab will
> delete your account from our systems. If you believe you are receiving this notification in error,
> please log in to GitLab.com from a supported service location. For further information or
> support, please feel free to contact saasmigration@gitlab.cn.
>
> ---
>
> 您的 GitLab.com 帐户的重要变更（机器翻译）
>
> 请注意，GitLab 不再为位于中国大陆、澳门和香港的个人和组织提供 GitLab.com 帐户服务。
> 我们的系统显示您正在从这些位置之一访问 GitLab。我们建议您将您的 GitLab.com 帐户从 GitLab 转换到极狐。
> 极狐是一家拥有本地化 GitLab 产品的独立公司，拥有向位于该地区的个人和组织提供 GitLab 的独家权利。
> 您有 60 天的时间完成转换，之后 GitLab 将从我们的系统中删除您的帐户。如果您认为您错误地收到此通知，
> 请从受支持的服务位置登录 GitLab.com。如需更多信息或支持，请随时联系 saasmigration@gitlab.cn。

## 删除账号的期限

GitLab 在 2024年12月 提交的源代码里，把受影响的账号记作 PIPL（个人信息保护法）用户，发出第一封邮件 60 天后封禁，120 天后才删除。[^pipl]
2026年8月，任霏的博客公布了新收到的通知邮件，迁移期限写的是 2026年9月7日。[^rf26]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [Apple](../company/Apple/index.md#香港-safari)：2022年12月，GitLab 的网站在香港的 Safari 里被腾讯安全浏览拦截
> +   [Gitee](Gitee.md)
> +   [GitHub](GitHub.md)

[^gll]: 《[File:GitLab logo (2).svg](https://commons.wikimedia.org/wiki/File:GitLab_logo_(2).svg)》, Wikimedia Commons.（参照 2026-12-30）附言：裁去了四周的空白，深色主题的文字由本站改成浅色。

[^story]: *[History of GitLab](https://handbook.gitlab.com/handbook/company/history/)*, The GitLab Handbook, 2026-10-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261031045623/https://handbook.gitlab.com/handbook/company/history/)）

[^mpany]: *[GitLab licensed its technology to new independent Chinese company](https://about.gitlab.com/blog/gitlab-licensed-technology-to-new-independent-chinese-company/)*, GitLab, 2021-03-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261114191823/https://about.gitlab.com/blog/gitlab-licensed-technology-to-new-independent-chinese-company/)）

[^80123]: Wilson, 《[GitLab 停止为中国区用户提供 GitLab.com 账号服务](https://www.solidot.org/story?sid=80123)》, 奇客Solidot, 2024-12-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241223075154/https://www.solidot.org/story?sid=80123)）

[^f5c0a]: 层叠 - The Cascading, 《[陆港澳用户已无法直接注册 GitLab.com 帐号，会被跳转到极狐……](https://misskey.io/notes/a21mfq5faxaf5c0a)》, Misskey.io, 2024-12-21.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/182)）

[^rfa24]: 梁銘康, 《[GitLab撤出中、港、澳　工程師：恐國安法例影響海外用戶](https://www.rfa.org/cantonese/news/us-gitlab-jihu-china-hong-kong-12272024115059.html)》, 自由亚洲电台粤语部, 2024-12-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241228085628/https://www.rfa.org/cantonese/news/us-gitlab-jihu-china-hong-kong-12272024115059.html)）

[^90539]: 《[欢迎使用极狐 GitLab](https://gitlab.cn/saasmigration/)》, 极狐 GitLab.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241219090539/https://gitlab.cn/saasmigration/)）

[^85749]: Ashley Kramer, *[JiHu FAQ](https://about.gitlab.com/pricing/faq-jihu/)*, GitLab.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241219085749/https://about.gitlab.com/pricing/faq-jihu/)）

[^99280]: notifier, 《[GitLab60 天后会将位于中国大陆、香港和澳门地区的帐号进行自动删号操作](https://v2ex.com/t/1099280)》, V2EX, 2024-12-21.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241222124127/https://v2ex.com/t/1099280)）

[^20085]: Michael Friedrich, *[Question about the GitLab can no longer service in Mainland China, Macao, and Hong Kong](https://forum.gitlab.com/t/question-about-the-gitlab-can-no-longer-service-in-mainland-china-macao-and-hong-kong/120085)*, GitLab Forum, 2025-01-22.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250302103017/https://forum.gitlab.com/t/question-about-the-gitlab-can-no-longer-service-in-mainland-china-macao-and-hong-kong/120085)）

[^pipl]: Panos Kanellidis, *[ee/app/models/compliance_management/pipl_user.rb](https://gitlab.com/gitlab-org/gitlab/-/blob/cb5dfce0419853bd2be312d2cb2177832db76d39/ee/app/models/compliance_management/pipl_user.rb)*, GitLab, 2024-12-19.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/264)）附言：2026-12-30 查看 master 分支，这两个期限没有变。

[^rf26]: 任霏, 《[GitLab 将删除中国大陆、香港和澳门用户账号：9 月 7 日前请备份迁移](https://blog.renfei.net/posts/1626402130325676143)》, 任霏的个人博客网站, 2026-08-09.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260809032207/https://blog.renfei.net/posts/1626402130325676143)）
