---
title: Audacity
description: "开源音频编辑软件。2021年7月，新的隐私声明称会为执法收集数据，有时要分享给俄罗斯总部，引发争议，被指为间谍软件。Audacity 随后道歉，删去年龄限制，写明不为执法额外收集数据。"
date: "2026-12-30T13:18:37"
dateCreated: "2021-07-05T16:09:21"
banner:
  scene: full-audacity
---

## 简介

> [!summary inline end]+ Audacity
>
> ![Audacity 的标志，蓝色耳机中间是黄色和红色的声波](https://media.gledos.science/ggame/software/Audacity/logo.svg){ id="fnref:logo" width="140" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Audacity |
> | --- | --- |
> | 类型 | 音频编辑软件 |
> | 开发者 | Muse Group 和贡献者[^now] |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux[^now] |
> | 官网 | [audacityteam.org](https://www.audacityteam.org/) |
>
> </div>

Audacity 是一款开源的音频编辑软件，2021 年被 Muse Group 收购。[^foss]

## 隐私声明 { #用户协议 }

2021年7月2日，Audacity 网站更新了桌面软件的隐私声明，新增了收集、分享用户信息的条款。声明中的数据控制者是 WSM Group，登记地址在俄罗斯加里宁格勒。[^notice][^lwn] 主要内容有：

+   可能收集操作系统的名称和版本、CPU、错误代码、崩溃报告，以及按 IP 地址判断的国家。
+   不要求注册账号，不要求提供姓名和联系方式，不出售个人信息。
+   为执法收集「Data necessary for law enforcement, litigation and authorities’ requests (if any)」（执法、诉讼和当局要求所需的数据，如有），没有说明是哪些数据。
+   在认为法律要求或维护自身权利有必要时，可以把这些个人数据（括注为哈希后的 IP 地址）交给执法机关、监管部门和法院等。也可以交给审计、法律顾问，以及收购或合并时的潜在买家。
+   数据存放在欧洲经济区的服务器上，但有时需要分享给在俄罗斯的总部和在美国的外部律师。
+   IP 地址以哈希值保存，所用的盐每天更换，只在当天能识别用户。哈希值一年后删除。
+   不满 13 岁的人不要使用 Audacity。[^notice]

## 争议

2021年7月4日，Chryseus 在 Audacity 的 GitHub 仓库发帖，说执法那一项写得含糊，等于没有说明实际收集什么，并劝所有人先卸载。[^1213]
7月4日，FOSS Post 发文称 Audacity 可能已经成为间谍软件，并认为年龄限制违反了 GPL 许可证，因为 GPL 不允许限制软件的使用。[^foss]
据 IT Pro 报道，还有用户把它称为「间谍软件」，呼吁删除它，或者不让它联网。[^itpro]
据 LWN 报道，有人很快建立了 Audacity 的分支，承诺不收集数据。Debian、Fedora 和 openSUSE 等发行版的社区里，也有人建议移除或仔细审查 Audacity。[^lwn]
LWN 则认为，实际情况远没有外界说的那么糟，但 Muse Group 接手项目时处理不当，让这类风波更容易发生。[^lwn]

IT Pro 也引述了律师 Whitney Merrill 的不同看法：回应执法请求、出售公司这两类措辞没有什么不寻常，多数隐私政策都这样写，只是应该好好解释。Merrill 还说，13 岁的限制是因为美国的《儿童在线隐私保护法》（COPPA）。[^itpro]

## 说明和修改

2021年7月5日，Muse Group 的战略主管 Daniel Ray（lengthwave）在 GitHub 说明，争议主要是措辞不清造成的，声明会修改：[^itpro]

+   收集的数据只有 IP 地址、操作系统版本和 CPU 类型，错误报告由用户自己选择发送。不会出售，也不会分享给第三方。
+   执法机关来要不会给，只有服务所在地的法院强制要求时才会提供。
+   声明要到 3.0.3 版才生效，当时的 3.0.2 版没有启用联网功能，不收集任何数据。[^1225]

IT Pro 说，许多用户仍不信服，有人建立了去掉这些功能的分支。[^itpro]

2021年7月22日，Audacity 发布修改后的声明并道歉：

+   写明不会为执法或其他目的额外收集数据。法院下令时仍须配合，但只能提供声明里列出的那些数据。
+   删除了不满 13 岁不要使用的条款。
+   不再保存完整的 IP 地址，先截短再取哈希值，或者直接丢弃。[^1353]

2021年7月26日，3.0.3 版发布，加入了检查更新和错误报告。[^303] 检查更新默认开启，会发送 IP 地址、操作系统和 Audacity 的版本，可以在偏好设置里关闭。[^1353]

2026年12月23日 更新的 3.7.2～3.x 版隐私声明（官网标为存档页）写明没有年龄限制，数据控制者是塞浦路斯公司 MuseCY SM。软件还可以生成随机标识符（UUID），用来统计活跃用户和留存率，用户同意才会启用。用 Audacity 注册 Audio.com 时，这个标识符会分享给 Audio.com。[^now]
Audacity 4 另有一份声明，这几项相同，但错误报告在开启后会自动发送，不再每次询问。[^aud4]

## 相关内容

> [!abstract]+ 相关链接
>
> +   lovecankill, 「[著名開源聲音編輯軟體 Audacity 被收購後，日前修改了隱私政策以蒐集使用者資料。 https://t.co/NCPX4UGRfH](https://twitter.com/lovecankill/status/1411898605036662785)」, Twitter, 2021-07-05.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210705080215/https://twitter.com/lovecankill/status/1411898605036662785)）

[^logo]: 《[File:Audacity Logo.svg](https://commons.wikimedia.org/wiki/File:Audacity_Logo.svg)》, Wikimedia Commons.（参照 2026-12-29）

[^foss]: FOSS Post Team, *[Audacity Is Now A Possible Spyware, Remove It ASAP](https://fosspost.org/audacity-is-now-a-spyware/)*, FOSS Post, 2021-07-04.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210705080142/https://fosspost.org/audacity-is-now-a-spyware/)）

[^notice]: *[Desktop Privacy Notice](https://www.audacityteam.org/about/desktop-privacy-notice/)*, Audacity, 2021-07-02.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210705053901/https://www.audacityteam.org/about/desktop-privacy-notice/)）

[^lwn]: Jonathan Corbet, *[Another misstep for Audacity](https://lwn.net/Articles/862073/)*, LWN.net, 2021-07-08.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210723024824/https://lwn.net/Articles/862073/)）

[^1213]: Chryseus, *[New privacy policy is completely unacceptable! · Issue #1213 · audacity/audacity](https://github.com/audacity/audacity/issues/1213)*, GitHub, 2021-07-04.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210705022725/https://github.com/audacity/audacity/issues/1213)）

[^itpro]: Sabina Weston, *[Audacity privacy update sparks 'spyware' criticism](https://www.itpro.com/security/privacy/360116/audacity-privacy-update-sparks-outrage)*, IT Pro, 2021-07-06.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20210706131713/https://www.itpro.com/security/privacy/360116/audacity-privacy-update-sparks-outrage)）

[^1225]: lengthwave, *[Clarification of Privacy Policy · audacity/audacity · Discussion #1225](https://github.com/audacity/audacity/discussions/1225)*, GitHub, 2021-07-05.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261125041343/https://github.com/audacity/audacity/discussions/1225)）

[^1353]: AudacityTeam, *[Update to Our Privacy Policy & Apology · audacity/audacity · Discussion #1353](https://github.com/audacity/audacity/discussions/1353)*, GitHub, 2021-07-22.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261223005824/https://github.com/audacity/audacity/discussions/1353)）

[^303]: *[Release Audacity 3.0.3 · audacity/audacity](https://github.com/audacity/audacity/releases/tag/Audacity-3.0.3)*, GitHub, 2021-07-26.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20211102045245/https://github.com/audacity/audacity/releases/tag/Audacity-3.0.3)）

[^now]: *[\[Archived\] Desktop Privacy Policy (Audacity 3)](https://www.audacityteam.org/about/desktop-privacy-notice/)*, Audacity, 2026-12-23.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230051253/https://www.audacityteam.org/legal/archive/privacy-notice-audacity-3/)）

[^aud4]: *[Desktop Privacy Policy](https://www.audacityteam.org/legal/privacy-notice/)*, Audacity, 2026-12-23.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230060033/https://www.audacityteam.org/legal/privacy-notice/)）
