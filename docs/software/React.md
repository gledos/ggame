---
title: React
description: "开源 JavaScript 库，2026年2月 改归 React 基金会。2022年3月，官网挂出支持乌克兰的横幅后，GitHub Issues 被大量中文讨论占据，有的谴责美国、支持俄罗斯，有的要求撤下横幅，随后被删除或锁定。"
date: "2026-12-30T13:18:45"
dateCreated: "2022-03-03T18:44:46"
banner:
  scene: full-react
---

## 简介

> [!summary inline end]+ React
>
> ![React 的标志，三条蓝色椭圆轨道围着中间的圆点](https://media.gledos.science/ggame/software/React/logo.svg){ id="fnref:logo" width="160" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | React |
> | --- | --- |
> | 类型 | JavaScript 库 |
> | 开发者 | Meta 和贡献者 |
> | 所有者 | React 基金会（2026-02-24 宣布）[^rfnd] |
> | 官网 | [react.dev](https://react.dev/) |
>
> </div>

React 是用来构建用户界面的开源 JavaScript 库，原由 Meta（原 Facebook）维护。[^reactjs][^vice]
2026年2月24日，React 官方宣布，React 不再归 Meta 所有，改由 Linux 基金会旗下的 React 基金会（React Foundation）所有。Meta 是八个铂金创始成员之一。[^rfnd]

## 乌克兰争议

2022年3月3日，React 的官网出现了这样的顶部横幅：「Support Ukraine 🇺🇦 [Help Provide Humanitarian Aid to Ukraine.](https://web.archive.org/web/20220303012436/https://opensource.fb.com/support-ukraine)」（支持乌克兰，帮助向乌克兰提供人道主义援助）。[^reactjs]
横幅由 dmitryvinn-fb 代表 Meta Open Source 提交，提交说明称，这是为了在危机中支持乌克兰。[^4397]

随后，React 官网仓库的 GitHub Issues 被大量讨论占据，例如下面的标题：[^issues]

+   fuck usa
+   美帝亡我之心不死，世界人民大团结万岁！支持大毛解放二毛！
+   打倒美帝国主义
+   世界和平需要每一个提PR的人的帮助，不如大家拿起AK，在线等志同道合的队友一起出发！
+   中国人民反对侵略战争，不服来辩（The Chinese people oppose the war of aggression and argue against it）
+   世界和平需要每一个提PR的人的帮助，不如大家拿起AK抄了react老家，在线等，志同道合的队友一起出发！
+   反战不反美，绝b是内鬼
+   BUG:乌拉！俄罗斯顶住，干死漂亮国
+   why don't you support Yemen？Afghanistan？Iraq？

这些讨论大致是要求 React 社区撤下横幅，或者谴责美国涉及的战争，也有的支持俄罗斯。[^issues][^vice][^4401]
3月3日，xcatliu 提交了撤掉横幅的改动，没有被接受，讨论也被锁定。[^4401]

据 VICE 报道，React 的 GitHub 仓库被反对美国和乌克兰的留言刷屏，VICE 看到的留言有英文，也有中文。另有很多留言劝大家冷静，不要在代码仓库里谈政治，还有人表示支持乌克兰人。[^vice]

## 删除和锁定讨论

React 团队成员 Dan Abramov（gaearon）回应说，团队支持向乌克兰提供人道主义援助，而用重复的 issue 和评论刷屏违反 GitHub 的服务条款，GitHub 会删除这类内容。[^vice]
这条回应原先发在 React 主仓库的第 23402 号 issue，那条 issue 后来被删除。[^gist][^gone]
3月7日，Dan Abramov 在另一条讨论里重发了一次：[^4433]

> [!quote]- Dan Abramov 的回应[^4433]
>
> Hi there.
>
> People in Ukraine are in the middle of a severe humanitarian crisis. According to UN, a million of people have become refugees this week. It is widely reported that many people, including kids, are sheltering in basements, traveling in freezing temperatures, and are short on supplies. This is why we would like to encourage everyone using React to help those in need.
>
> It is true that we have not responded to every humanitarian disaster. There is no single objective threshold of scale, and we’ve only started doing these banners recently. However, this is not a zero-sum activity. First, we are only a single project, and there are other projects which may choose different causes (or not support any causes at all). Second, getting the message out about one crisis does not hurt people affected by a different crisis. This is why the “whataboutism” is mostly a distraction, and we will not spend time seriously entertaining it.
>
> The Meta Open Source teams have collectively taken a stance in supporting humanitarian aid to Ukraine. The React team supports this stance. You are free to suggest other causes to support in the future. However, spamming the repo with duplicate issues and comments is disruptive. This violates the GitHub the terms of service, and GitHub will be removing this type of content. There is nothing more we would like to say on this at this point, so we will be locking this issue.
>
> Thank you!

上面列出的 9 条讨论，现在都打不开了。[^gone]
3月5日～8日 新开的第 4430～4433、4437 和 4440 号还在，都已关闭并锁定。[^later]

2022年3月7日，hmmhmmhm 提议把横幅改成更中立的措辞，Dan Abramov 回复说：「Thank you, but we are satisfied with the existing wording.」（谢谢，但我们对现有措辞感到满意。）[^4438]

2022年3月8日，用户 drinkjava2 发表了「This community can close. 这个社区可以洗洗睡了，Meta要介入政治却拒绝社区讨论政治」，18 分钟后被关闭。[^4440]

2024年2月9日，横幅从支持乌克兰换成了 React Conf 大会的通知。[^6595]

[^logo]: 《[File:React Logo SVG.svg](https://commons.wikimedia.org/wiki/File:React_Logo_SVG.svg)》, Wikimedia Commons.（参照 2026-12-29）

[^rfnd]: Matt Carroll, *[The React Foundation: A New Home for React Hosted by the Linux Foundation](https://react.dev/blog/2026/02/24/the-react-foundation)*, React, 2026-02-24.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20260224212306/https://react.dev/blog/2026/02/24/the-react-foundation)）

[^reactjs]: *[React – A JavaScript library for building user interfaces](https://reactjs.org/)*, React.（参照 2022-03-03, [Internet Archive](https://web.archive.org/web/20220303012436/https://reactjs.org/)）

[^vice]: Joseph Cox, *[Facebook Github Repo Spammed with Messages Supporting Russia](https://www.vice.com/en/article/facebook-github-react-ukraine-russia-messages/)*, VICE, 2022-03-03.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20250428032420/https://www.vice.com/en/article/facebook-github-react-ukraine-russia-messages/)）

[^4397]: dmitryvinn-fb, *[docs: Adding Social Banner in Support of Ukraine by dmitryvinn-fb · Pull Request #4397 · reactjs/react.dev](https://github.com/reactjs/react.dev/pull/4397)*, GitHub, 2022-03-02.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230054556/https://github.com/reactjs/react.dev/pull/4397)）

[^issues]: *[Issues · reactjs/reactjs.org](https://github.com/reactjs/reactjs.org/issues)*, GitHub.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20220303101922/https://github.com/reactjs/reactjs.org/issues)）

[^4401]: xcatliu, *[docs: revert "docs: Adding Social Banner in Support of Ukraine (#4397)" by xcatliu · Pull Request #4401 · reactjs/react.dev](https://github.com/reactjs/react.dev/pull/4401)*, GitHub, 2022-03-03.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20250905113116/https://github.com/reactjs/react.dev/pull/4401)）

[^gist]: haoel, *[React.js Github Repo Spammed](https://gist.github.com/haoel/f0a2b6b33118c46f8b73fc08d5266aae)*, GitHub Gist, 2022-03-05.（参照 2026-12-30）

[^gone]: 在 GitHub 逐条打开 [#4398](https://github.com/reactjs/react.dev/issues/4398)、[#4403](https://github.com/reactjs/react.dev/issues/4403)、[#4405](https://github.com/reactjs/react.dev/issues/4405)～[#4411](https://github.com/reactjs/react.dev/issues/4411) 和 [facebook/react#23402](https://github.com/facebook/react/issues/23402)。（参照 2026-12-29）

[^4433]: liguonan888, *[🌶️ rubbish · Issue #4433 · reactjs/react.dev](https://github.com/reactjs/react.dev/issues/4433)*, GitHub, 2022-03-06.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230045954/https://github.com/reactjs/react.dev/issues/4433)）

[^later]: 在 GitHub 逐条打开 [#4430](https://github.com/reactjs/react.dev/issues/4430)、[#4431](https://github.com/reactjs/react.dev/issues/4431)、[#4432](https://github.com/reactjs/react.dev/issues/4432)、[#4433](https://github.com/reactjs/react.dev/issues/4433)、[#4437](https://github.com/reactjs/react.dev/issues/4437)、[#4440](https://github.com/reactjs/react.dev/issues/4440)。（参照 2026-12-29）

[^4438]: hmmhmmhm, *[docs: Change to a more neutral message of ukraine support. #4429 by hmmhmmhm · Pull Request #4438 · reactjs/react.dev](https://github.com/reactjs/react.dev/pull/4438)*, GitHub, 2022-03-07.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230050248/https://github.com/reactjs/react.dev/pull/4438)）

[^4440]: drinkjava2, 《[This community can close. 这个社区可以洗洗睡了，Meta要介入政治却拒绝社区讨论政治 · Issue #4440 · reactjs/react.dev](https://github.com/reactjs/react.dev/issues/4440)》, GitHub, 2022-03-08.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230050033/https://github.com/reactjs/react.dev/issues/4440)）

[^6595]: mattcarrollcode, *[Add React Conf banner by mattcarrollcode · Pull Request #6595 · reactjs/react.dev](https://github.com/reactjs/react.dev/pull/6595)*, GitHub, 2024-02-01.（参照 2026-12-29, [Internet Archive](https://web.archive.org/web/20261230054539/https://github.com/reactjs/react.dev/pull/6595)）
