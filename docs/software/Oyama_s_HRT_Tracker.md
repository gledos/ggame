---
title: "Oyama's HRT Tracker"
description: "开源的激素替代疗法用药记录工具，作者称大陆执法机关询问后，网站在 2026年12月28日 停止服务。此前，从该工具保存的图片在抖音上被限流和删除。"
date: "2026-12-31T19:37:05"
dateCreated: "2026-12-29T19:58:10"
search_aliases: [HRT Tracker, hrt.mahiro.uk, Oyama Journal, Oyama Health]
banner:
  scene: full-hrt-tracker
  aliases: [HRT Tracker, hrt.mahiro.uk]
tags:
  - lgbt
---

## 简介

> [!summary inline end]+ Oyama's HRT Tracker
>
> ![应用图标，粉色背景上的动漫女孩头像](https://media.gledos.science/ggame/software/Oyama_s_HRT_Tracker/logo.jxl){ id="fnref:logo" width="128" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Oyama's HRT Tracker |
> | --- | --- |
> | 类型 | 用药记录工具 |
> | 开发者 | SmirnovaOyama |
> | 平台 | :material-web: 网页 |
> | 官网 | [hrt.mahiro.uk](https://hrt.mahiro.uk) |
> | 时间线 | C(2025-12-08)[^table] 首次发布 |
> |        | E(2026-12-28) 停止服务 |
>
> </div>

Oyama's HRT Tracker 是一款开源的 <ruby>激素替代疗法<rt>HRT</rt></ruby> 用药记录工具，可以根据用药估算体内的激素水平，
有女性化和男性化两种模式。[^acker]
它由 SmirnovaOyama 从 LaoZhong-Mihari 的 HRT-Recorder-online 分叉而来。[^acker][^nline]

SmirnovaOyama 另有一个网站 Oyama Journal，提供精神活性物质的减害资料，并可以记录用量。[^irouk]

## 抖音限流

2026年12月19日，Oyama's HRT Tracker 在「保存为图片」页面加入一段说明，称从这里保存的图片在抖音上遭到限流和删除：

> [!quote]+ 修改说明[^pr394]
>
> “保存为图片”页面的保存按钮下方加了一段说明：这些图片在抖音上遭到限流和删除，这是无妄之灾，我们对此感到愤怒；如果你也遇到，错的不是你。

## 停止服务

2026年12月10日，Oyama Journal 的中文界面不再显示 449 种大陆列管物质的剂量和俗名，[^j143]
12月15日 改为勾选免责声明后可以显示剂量。[^j165]

2026年12月28日，Oyama Journal 和 Oyama's HRT Tracker 先后停止服务，网站只提供用户数据下载，[^j211][^pr409]
Oyama's HRT Tracker 的自部署版本和桌面版不受影响。[^pr409]
当晚，作者在 X 发布公告：

> [!quote]+ 停止服务公告[^55546]
>
> 各位用户：
>
> 因故，Oyama Health 决定自即日起无限期停止以下服务的运作。现将有关事项公告如下：
>
> 一、停止运作的服务
>
> （一）Oyama Journal（journal.mahiro.uk）；
>
> （二）Oyama's HRT Tracker（hrt.mahiro.uk）。
>
> 二、用户数据下载
>
> （一）用户可通过上述网站下载本人的用户数据，请尽早下载并妥善保存。
>
> （二）Oyama's HRT Tracker 的数据默认存储于浏览器本地，请使用原设备及原浏览器进行下载。下载完成前，请勿清除浏览器数据。

有用户询问原因，作者回复「不可抗力因素」。[^18197]

同日，项目的维护者署名改为「everyone on this planet」，原来的 SmirnovaOyama 和 fantuanmtf 被移除。[^pr412]

当晚，作者在 X 上称：

> [!quote]+ 作者谈关站[^96146][^33503]
>
> 诚然 journal 里面有太多的成瘾性物质被拿下我认我服，但是 hrt tracker 我真的认为很冤

2026年12月29日，部署教程也从仓库中移除。[^pr414]

2026年12月29日，作者称正在等学校的告知书，「退学还是警告还说不清」。[^99327]
有人在 GitHub 上询问关站的原因，作者回复称，网站是在大陆执法机关询问后关闭的，仓库里的错误仍会修复：

> [!quote]+ SmirnovaOyama 的回复[^i415]
>
> 1.  The website has been shut down following inquiries from legal authorities in China.
> 2.  I will still fix bugs in this repository. If someone run into one, please open an issue.

当晚，仓库被归档，变为只读。[^archived] 作者也停用了 X 账号，主页显示「此账号不存在」。[^xgone][^x]

[^x]:  这类提示的含义见 [Twitter](../website/Twitter.md#删除痕迹) 条目。

共同维护者 fantuanmtf 称，Oyama Journal 含有非法药物和管制精神活性物质的内容，作者又没有做好安全防护，执法人员因此找上门。[^13271] 另有 X 用户称「成员被👮‍♂️了，现在公安强制要求关停服务」。[^31321]

2026年12月30日，X 账号 Oyama Health 再次发布两个网站的停止运营公告，称原因是「不可抗力因素」。
公告说，两款应用一直免费、开源，Oyama Journal 的初衷是减少物质使用造成的伤害，编写减害资料是为了公益。[^31977]
该账号的运营者 Liquid Trifolium 称公告由自己撰写，并贴出两个项目的源码链接作为纪念。[^31977]

## 后续项目

2026年12月28日，作者在 X 上推荐用户改用 Kira HRT Tracker，称「请大家使用 Kira」「数学无罪，算法无罪」。[^86300]
Kira HRT Tracker 的界面和思路分叉自 Oyama's HRT Tracker，可以导入它的备份。[^kira]

同日，fantuanmtf 宣布以 Transgender HRT Tracker 的名称继续开发，代码保持开源。[^13271][^racker]

[^acker]: SmirnovaOyama, 《[GitHub - SmirnovaOyama/Oyama-s-HRT-Tracker: A hormone replacement therapy tracker. Algorithms by Laozhong(小中)](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker)》, GitHub, 2025-12-04.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229115238/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker)）

[^nline]: LaoZhong-Mihari, *[GitHub - LaoZhong-Mihari/HRT-Recorder-online: Rewrote HRT-Recorder into a web app.](https://github.com/LaoZhong-Mihari/HRT-Recorder-online)*, GitHub, 2025-11-23.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20260129204751/https://github.com/LaoZhong-Mihari/HRT-Recorder-online)）

[^table]: SmirnovaOyama, *[Release Oyama's HRT-Tracker v1.1.1 (Stable) · SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/releases/tag/v1.1.1-stable)*, GitHub, 2025-12-08.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229115700/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/releases/tag/v1.1.1-stable)）

[^pr394]: SmirnovaOyama, *[Add a note about Douyin to the Save as image page by SmirnovaOyama · Pull Request #394 · SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/394)*, GitHub, 2026-12-19.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114812/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/394)）

[^pr409]: SmirnovaOyama, *[feat: close the hosted site, leaving a download of all data by SmirnovaOyama · Pull Request #409 · SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/409)*, GitHub, 2026-12-28.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114743/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/409)）

[^pr412]: SmirnovaOyama, *[feat: maintained by everyone on this planet, fork and run your own by SmirnovaOyama · Pull Request #412 · SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/412)*, GitHub, 2026-12-28.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114834/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/412)）

[^pr414]: SmirnovaOyama, *[docs: remove the deployment guides by SmirnovaOyama · Pull Request #414 · SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/414)*, GitHub, 2026-12-29.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114823/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/pull/414)）

[^irouk]: SmirnovaOyama, *[GitHub - SmirnovaOyama/journal-mahiro-uk: Harm-reduction reference and dose journal](https://github.com/SmirnovaOyama/journal-mahiro-uk)*, GitHub, 2026-11-25.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114837/https://github.com/SmirnovaOyama/journal-mahiro-uk)）

[^j143]: SmirnovaOyama, *[Keep doses of substances controlled in mainland China out of the Chinese site by SmirnovaOyama · Pull Request #143 · SmirnovaOyama/journal-mahiro-uk](https://github.com/SmirnovaOyama/journal-mahiro-uk/pull/143)*, GitHub, 2026-12-09.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114925/https://github.com/SmirnovaOyama/journal-mahiro-uk/pull/143)）

[^j165]: SmirnovaOyama, 《[列管物质：勾选免责声明后可查看剂量 by SmirnovaOyama · Pull Request #165 · SmirnovaOyama/journal-mahiro-uk](https://github.com/SmirnovaOyama/journal-mahiro-uk/pull/165)》, GitHub, 2026-12-15.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229115036/https://github.com/SmirnovaOyama/journal-mahiro-uk/pull/165)）

[^j211]: SmirnovaOyama, *[The site is no longer available, and all data can be downloaded by SmirnovaOyama · Pull Request #211 · SmirnovaOyama/journal-mahiro-uk](https://github.com/SmirnovaOyama/journal-mahiro-uk/pull/211)*, GitHub, 2026-12-28.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229115021/https://github.com/SmirnovaOyama/journal-mahiro-uk/pull/211)）

[^i415]: Misaka13514, 《[关于近期关站及移除维护者信息与部署文档的原因 · Issue #415 · SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/issues/415)》, GitHub, 2026-12-29.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229114750/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/issues/415)）

[^racker]: fantuanmtf, 《[GitHub - fantuanmtf/Transgender-HRT-Tracker: A hormone replacement therapy tracker. Algorithms by Laozhong(小中)](https://github.com/fantuanmtf/Transgender-HRT-Tracker)》, GitHub, 2026-10-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229115131/https://github.com/fantuanmtf/Transgender-HRT-Tracker)）

[^55546]: スミルノワ, 「[各位用户：因故，Oyama Health 决定自即日起无限期停止以下服务的运作……](https://x.com/smianya01/status/2137529666856755546)」, X, 2026-12-28.（参照 2026-12-29）附言：永久失效链接，账号已不存在。

[^18197]: スミルノワ, 「[不可抗力因素](https://x.com/smianya01/status/2137532540076618197)」, X, 2026-12-28.（参照 2026-12-29）附言：永久失效链接，账号已不存在。

[^99327]: スミルノワ, 「[我现在在等我学校发来的告知书，退学还是警告还说不清](https://x.com/smianya01/status/2137752741451899327)」, X, 2026-12-29.（参照 2026-12-29）附言：永久失效链接，账号已不存在。

[^13271]: シュガーオレンジ, 「[Due to unforeseen circumstances affecting the original project team……](https://x.com/Estradiol_mtf/status/2137577059236913271)」, X, 2026-12-28.（参照 2026-12-29, [Telegram 转存](https://t.me/ggame_archive/236)）

[^31321]: 牛, 「[成员被👮‍♂️了，现在公安强制要求关停服务](https://x.com/c0wnow/status/2137778702536831321)」, X, 2026-12-29.（参照 2026-12-29, [Telegram 转存](https://t.me/ggame_archive/222)）

[^archived]: SmirnovaOyama, 《[GitHub - SmirnovaOyama/Oyama-s-HRT-Tracker: A hormone replacement therapy tracker. Algorithms by Laozhong(小中)](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/tree/main)》, GitHub, 2025-12-04.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229122849/https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/tree/main)）

[^86300]: スミルノワ, 「[请大家使用 Kira 数学无罪，算法无罪](https://x.com/smianya01/status/2137557037622186300)」, X, 2026-12-28.（参照 2026-12-29）附言：永久失效链接，账号已不存在。

[^96146]: スミルノワ, 「[诚然 journal 里面有太多的成瘾性物质被拿下我认我服，但是 hrt tracker 我真的人物很冤](https://x.com/smianya01/status/2137575304382296146)」, X, 2026-12-28.（参照 2026-12-29）附言：永久失效链接，账号已不存在。

[^33503]: スミルノワ, 「[认为*](https://x.com/smianya01/status/2137576180383633503)」, X, 2026-12-28.（参照 2026-12-29）附言：永久失效链接，账号已不存在。

[^kira]: xingqimiao, *[GitHub - xingqimiao/Kira-HRT-Tracker: Kira HRT - HRT Tracker & Agent-Friendly HRT Records](https://github.com/xingqimiao/Kira-HRT-Tracker)*, GitHub, 2026-09-16.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261229122904/https://github.com/xingqimiao/Kira-HRT-Tracker)）

[^xgone]: 未登录时打开 [@smianya01](https://x.com/smianya01) 的主页。（参照 2026-12-29）附言：当天 19:46 账号仍在，设为受保护。

[^logo]: SmirnovaOyama, 「[SmirnovaOyama/Oyama-s-HRT-Tracker](https://github.com/SmirnovaOyama/Oyama-s-HRT-Tracker/blob/main/src-tauri/icons/icon.png)」的应用图标, GitHub.（参照 2026-12-29）

[^31977]: Oyama Health 🧬, 「[Oyama's HRT Tracker 与 Oyama Journal 网站停止运营公告 因不可抗力因素，Oyama'……](https://x.com/Oyama_Health/status/2138129954135031977)」, X, 2026-12-30.（参照 2026-12-31, [Telegram 转存](https://t.me/ggame_archive/113)）
