---
title: Eclipse
description: "开源集成开发环境。2022年2月，龙芯中科的 fang yaling 提交支持 LoongArch64 的代码，有开发者以中国在联合国的投票和 LoongArch 的独立性为由投票反对。代码 3 月合入，但官方一直没有发布龙芯版。"
date: "2026-12-30T20:30:52"
dateCreated: "2022-03-08T17:02:18"
banner:
  scene: full-eclipse-ide
---

## 简介

> [!summary inline end]+ Eclipse
>
> ![Eclipse 的标志，深紫色球体和 eclipse 字样](https://media.gledos.science/ggame/software/Eclipse/logo.svg){ id="fnref:logo" width="220" data-logo-bg="light" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Eclipse |
> | --- | --- |
> | 类型 | 集成开发环境 |
> | 原作者 | IBM[^wiki] |
> | 开发者 | Eclipse 基金会[^wiki] |
>
> </div>

Eclipse 是用来编写程序的开源集成开发环境，主要用于开发 Java 程序，可以安装插件支持其他编程语言。[^wiki]
SWT 是 Java 的图形界面组件库，Eclipse 的界面用它编写。[^swt][^wiki]

## 龙芯争议

2022年2月23日，龙芯中科的 fang yaling 向 SWT 提交代码，让它支持龙芯的 LoongArch64 架构。[^191171][^eswt]

有 Eclipse 开发者在代码审查时投票反对合并，理由是「中国在联合国会议上没有投票反对俄罗斯对乌克兰的入侵」和「Loongarch 的发明只是为了让中国独立于其他国家。」[^191171]

2022年3月1日，「狗剩微闻」网站发布公告称，依领导要求，[龙芯BBS](../website/龙芯BBS.md) 和问答社区即将关闭。[^0301]

2022年3月17日，Eclipse 开发者 Alexander Kurtakov 审核、测试了这份代码，把它合入 SWT。这次改的是 GTK 本地库的构建脚本。[^eswt]

2024年3月22日，tianxu1997 提交了更新龙芯代码的提案，还附上编译好的文件。Kurtakov 说不能接受提交的编译文件，因为以后代码一改，它们就会和 Java 部分不同步，Eclipse 基金会要先有龙芯的构建机器。
基金会的 fredg02 引用以前的答复，以安全为由拒绝接入外部的机器，建议改用交叉编译或 QEMU。
HannesWell 说，龙芯版当时只是在仓库里有项目，没有构建、测试，也没有发布。[^1135]
3月26日，tianxu1997 说交叉编译成功了，询问能不能接受。[^1135]
2026年1月24日，Kurtakov 关闭了这个搁置已久的提案，理由是交叉编译仍然解决不了运行测试的问题，不能测试就不能发布龙芯版。Kurtakov 还说，需要的人可以自己编译和分发，有相关的修正也愿意合入。[^1135]
2月10日，MingcongBai 问，提供一台可以远程使用的龙芯虚拟机或机器有没有帮助。fredg02 说，2024 年的答复仍然适用。
Kurtakov 随后答复，基金会的构建系统里有龙芯机器之前，SWT 不会启用龙芯版的构建，想继续推进要联系基金会。[^1135]

## 乌龙事件

Lia 推测，这次争议可能影响了龙芯BBS 与龙芯问答社区，并导致其关闭。公告只说「依领导要求」。[^0301]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [龙芯BBS](../website/龙芯BBS.md)

[^logo]: 《[File:Eclipse-Luna-Logo.svg](https://commons.wikimedia.org/wiki/File:Eclipse-Luna-Logo.svg)》, Wikimedia Commons.（参照 2026-12-29）

[^wiki]: *[Eclipse (software)](https://en.wikipedia.org/wiki/Eclipse_(software))*, 维基百科.（参照 2026-12-29）

[^swt]: *[SWT: The Standard Widget Toolkit](https://eclipse.dev/eclipse/swt/)*, Eclipse Foundation.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20250404120938/https://eclipse.dev/eclipse/swt/)）

[^191171]: fang yaling, *[Bug 578951 - Add LoongArch64 support (I1343f82b)](https://git.eclipse.org/r/c/platform/eclipse.platform.swt/+/191171)*, Gerrit Code Review, 2022-02-23.（参照 2022-03-08, [Internet Archive](https://web.archive.org/web/20220303050606/https://git.eclipse.org/r/c/platform/eclipse.platform.swt/+/191171)）附言：两句理由是 2022 年写稿时的中文译述，没有读到英文原文。

[^eswt]: fang yaling, *[Bug 578951 - Add LoongArch64 support](https://eclipse.googlesource.com/platform/eclipse.platform.swt/+/3f8b90af7b5b14184beab6d8674280d69b37bd98)*, Eclipse Git, 2022-03-17.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230054812/https://eclipse.googlesource.com/platform/eclipse.platform.swt/+/3f8b90af7b5b14184beab6d8674280d69b37bd98)）

[^0301]: 玛丽亚·庞巴迪, 《[依领导要求，龙芯BBS和问答社区即将关闭。](https://micronews.godson.ac.cn/2022/1646161415.html)》, 狗剩微闻, 2022-03-01.（参照 2022-03-08, [Internet Archive](https://web.archive.org/web/20220302114903/https://micronews.godson.ac.cn/2022/1646161415.html)）附言：网页写的 3月1日 19:03 是协调世界时，北京时间是 3月2日 03:03。

[^1135]: tianxu1997, *[Updated the code related to LoongArch and added the necessary so files. by tianxu1997 · Pull Request #1135 · eclipse-platform/eclipse.platform.swt](https://github.com/eclipse-platform/eclipse.platform.swt/pull/1135)*, GitHub, 2024-03-22.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230054623/https://github.com/eclipse-platform/eclipse.platform.swt/pull/1135)）
