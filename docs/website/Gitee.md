---
title: Gitee
description: "开源中国运营的代码托管平台。2022 年先后禁止图床外链、要求公开仓库先经人工审核，Gitee Pages 会误判 save 等词违规，2024 年又在没有公告的情况下下线。"
date: "2026-12-23T16:47:46"
search_aliases: [码云, 开源中国, OSCHINA, Gitee Pages, 红薯]
dateCreated: "2022-05-19T18:11:45"
banner:
  scene: full-gitee
  aliases: [码云, Gitee Pages]
---

## 简介

> [!summary inline end]+ Gitee
>
> ![Gitee 标志](https://media.gledos.science/ggame/website/Gitee/logo.svg){ id="fnref:logo" width="120" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | <ruby>Gitee<rt>码云</rt></ruby> |
> | --- | --- |
> | 类型 | 代码托管平台 |
> | 运营 | 开源中国（奥思网络） |
> | 推出时间 | 2013 |
> | 网址 | <https://gitee.com/> |
> | 状态 | 运营中<br>Gitee Pages 2024 年下线 |
>
> </div>

Gitee（码云）是开源中国在 2013 年推出的代码托管和协作开发平台，[^itw] 主要模仿 [GitHub](/website/GitHub.md)。[^71707213]
2020 年，工业和信息化部委托以 Gitee 为首的企业和大学，建设「中国独立的开源托管平台」。2022 年，它的用户超过 800 万。[^mit]

## 强制私有代码片段

Gitee 有代码片段功能（codes），类似 GitHub Gist，可以创建代码片段并公开分享，网址大概是 `https://gitee.com/example_name/codes/example_id/raw/`。2020年5月，有人把 GitHub 上的 Homebrew 安装脚本放到这里，给无法访问 Gist 的人使用。[^97299]

2022 年之前的某个时间，Gitee 把所有代码片段强制设为私有，这类脚本的链接随之失效。[^1315]

## 禁止图床

不少人把图片存在 Gitee 仓库里，再贴到别的网站上，也就是当「图床」用。2022年3月25日，Gitee 加上防盗链，这些图片全部变成了 Gitee 的图标。[^z1][^z2][^z3][^z4][^z5]
有人做报告前发现图片全变成了图标，有人记的笔记一夜之间也变成这样。[^z4]

Gitee 的使用条款里，早就明确写着禁止盗链，也限制大量外链请求：

> [!quote]+ Gitee《网站使用条款》（节选）[^gitee_terms]
>
> 禁止盗链 奥思网络禁止擅自利用本网站内容的网页构架系统的行为。奥思网络保留断开任何未经授权指向本网站的超文本链接或网页构架系统的权利。

从命令行读取仓库里的文件，也会先跳到过渡页面，一些靠它安装软件的镜像因此失效。从 GitHub 导入仓库时，也不能直接设为公开，要在导入完成后到设置里同意「仓库公开须知」才能公开。[^2409]

## 仓库公开须知

最晚在 2022年1月17日，在 Gitee 新建公开仓库就要先同意《仓库公开须知》的三项承诺。[^I4R31X] 内容如下：[^93931]

> [!quote]+ 仓库公开须知
>
> +   [ ] 我承诺此仓库内容不违反任何国家法律法规
> +   [ ] 我承诺此仓库内容不侵犯任何单位及个人的版权和权益
> +   [ ] 我承诺本人拥有该仓库所有内容的版权；如仓库内容引用他人作品，我承诺所引用内容均确认为合法内容, 不存在版权问题，且对引用内容做了详细标注说明
>
> 如违反以上承诺，Gitee保留追究相关责任的权利。更多信息请访问《Gitee.com网站使用条款》

## 公开仓库须人工审核

2022年5月18日，Gitee 要求所有公开仓库先通过人工审核。已经公开的仓库也被暂时转为私有，要由作者提出申请、审核通过后才能恢复。[^itw][^mit]
访客打开未审核的仓库，会看到「为了营造绿色健康的开源社区，推动中国开源生态建设，当前仓库仅限成员访问。」[^88365]
第二天，限制改成登录后可以查看。[^88365]

Gitee 在声明里说「此举也是迫于无奈」，但没有公布原因。这份声明后来从网站上消失了。[^itw]

6月2日，开源中国发布直播记录。创始人红薯说，审核的是非法软件、涉政言论、涉黄的图片或视频等，99.999% 的仓库不会受影响，已经评为优质的项目和推荐项目也不受影响。他还说：[^5534534]

> [!quote]+ 红薯谈仓库审核[^5534534]
>
> 这对我们公司来说是一件毫无收益的事情，我们是非常不愿意这么做的。

## 「AV」审查

2022年5月19日，知乎用户「王德福」讲了个笑话：[^533388365]

> [!quote]+ 王德福的知乎回答
>
> 本次提交代码中：
>
> ```text
> // user.vue line:87
>
> const saveData = () => {
> ```
>
> 因包含敏感词 **av**，本次PR被拒绝，建议修改后再尝试提交。
>
> 感谢您的理解。
>
> Gitee 审核团队

随后有网站把它当成真事转载，导致一些人误以为这是真实的系统消息。[^5371]
红薯在直播中澄清，这「绝对是假消息」：「发布这个消息的作者也已经跟我们道歉了，这纯粹就是他个人因为好玩发的调侃。」[^5534534]

### Gitee Pages 真的会审查

不过从 2022年6月 开始，Gitee 的静态网页服务 Gitee Pages 真的会因为这类词报违规：[^I5EYEC]

![大风和豆腐干的gitee截图](https://media.gledos.science/ggame/website/gitee/大风和豆腐干的gitee截图.webp)

2022年7月1日，有用户找了几天后发现，SAVE 里的 AV 是敏感词。其他人在下面补充了更多例子：「s**av**e」「以**下注**意」「在手机**上访**问」，加粗的部分就是敏感词。[^I5F3YL][^864017]

类似的误判更早就有。2021年12月，一篇讲解算法的文档无法发布，提示「可能包含违禁违规内容，请排查调整后再行重试」。[^I4NL8O]
还有未知时间，遇到「左倾」「右倾」这样的关键词，就会直接封锁 Gitee Pages 功能：一名用户写了篇讲「红黑树」的文章，整个博客因此被封。[^88259]

> [!abstract]+ 其他关于 Gitee Pages 审查的反馈
>
> +   《[搜索「违规」](https://gitee.com/oschina/git-osc/issues?issue_search=违规)》, Gitee, 2022-07-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705073104/https://gitee.com/oschina/git-osc/issues?issue_search=违规)）
> +   oxygen, 《[README 违规，但没显示违规原因 · Issue \#I57GY8](https://gitee.com/oschina/git-osc/issues/I57GY8)》, Gitee, 2022-05-15.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705075330/https://gitee.com/oschina/git-osc/issues/I57GY8)）
> +   Chuanzhen He, 《[部署失败，无违规信息，却仍然显示部署失败？ · Issue \#I5AFHO](https://gitee.com/oschina/git-osc/issues/I5AFHO)》, Gitee, 2022-06-01.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705072942/https://gitee.com/oschina/git-osc/issues/I5AFHO)）
> +   xwxone, 《[可能包含违禁违规内容，请排查调整后再行重试 · Issue \#I5AORE](https://gitee.com/oschina/git-osc/issues/I5AORE)》, Gitee, 2022-06-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705075130/https://gitee.com/oschina/git-osc/issues/I5AORE)）
> +   大白鹅, 《[gitee page 部署失败，提示违规，不清楚哪里违规了 · Issue \#I5B1KW](https://gitee.com/oschina/git-osc/issues/I5B1KW)》, Gitee, 2022-06-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705074958/https://gitee.com/oschina/git-osc/issues/I5B1KW)）
> +   andy, 《[【gitee page 部署失败】可能包含违禁违规内容，请排查调整后再行重试。 · Issue \#I5BI39](https://gitee.com/oschina/git-osc/issues/I5BI39)》, Gitee, 2022-06-09.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705072852/https://gitee.com/oschina/git-osc/issues/I5BI39)）

## Gitee Pages 关闭

最早在 2024年4月29日，有人发现 Gitee Pages 下线，相关按钮变成灰色，无法启用。用户 VibMike 向客服询问，得到的回复是：[^2446]

+   4月30日：「不着急」
+   5月1日：「下线了」

5月6日，又有人打电话问客服，得知 Pages 服务「短期内大概率无法上线了」。[^I9L5FJ]
当时没有公告，原因不明。[^I9L5FJ][^1037924]

## 相关内容

> [!abstract]+ 相关链接
>
> +   laoxiong, 《[gitee.io 504 好几天了，是都没人管了吗？我用的一个 Markdown 工具还在上面呢-\_-](https://v2ex.com/t/1038258)》, V2EX, 2024-05-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240507215014/https://v2ex.com/t/1038258)）
> +   studyingss, 《[GiteePages 服务已下线](https://www.v2ex.com/t/1038397)》, V2EX, 2024-05-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240507070551/https://www.v2ex.com/t/1038397)）

[^itw]: 陳曉莉, 《[中國Gitee著手審核開發者所上傳的開源程式碼](https://www.ithome.com.tw/news/151218)》, iThome, 2022-05-31.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20260323225025/https://www.ithome.com.tw/news/151218)）

[^71707213]: 《[Gitee](https://zh.wikipedia.org/w/index.php?title=Gitee&oldid=71707213)》, 维基百科, 2022-05-19.（参照 2022-05-19）

[^mit]: Zeyi Yang, *[How censoring China’s open-source coders might backfire](https://www.technologyreview.com/2022/05/30/1052879/censoring-china-open-source-backfire/)*, MIT Technology Review, 2022-05-30.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222094424/https://www.technologyreview.com/2022/05/30/1052879/censoring-china-open-source-backfire/)）

[^97299]: HelloGithub, 《[mac安装homebrew失败怎么办？](https://www.zhihu.com/question/35928898/answer/924797299)》, 知乎, 2020-05-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220518144639/https://www.zhihu.com/question/35928898/answer/924797299)）

[^1315]: HelloGithub, 《[如何看待 5 月 18 日 Gitee 仓库开源须审核，已开源部分仓库暂时关闭，审核通过后再次公开？](https://www.zhihu.com/question/533388365/answer/2491315574)》, 知乎, 2022-05-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220518144607/https://www.zhihu.com/question/533388365/answer/2491315574)）

[^z1]: 《[如何看待使用gitee大量屏蔽外链，之后不能在继续做图床了，对大家的影响大吗，这种情况会持续多久？](https://www.zhihu.com/question/524089317)》, 知乎, 2022-03-25.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220509162157/https://www.zhihu.com/question/524089317)）

[^z2]: 《[有什么好用的图床推荐，gitee图床挂了吗？](https://www.zhihu.com/question/524094354)》, 知乎, 2022-03-25.（参照 2026-12-22, [Archive Today](https://archive.is/CONTD)）

[^z3]: 《[gitee图床是加了防盗链吗？我图片302重定向到gitee的默认图标了 ?](https://www.zhihu.com/question/524099214)》, 知乎, 2022-03-25.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220514101652/https://www.zhihu.com/question/524099214)）

[^z4]: 《[如何看待开源中国Gitee在不通知用户的情况下突然禁止图床外链访问，导致用户权益受损的行为？](https://www.zhihu.com/question/524345403)》, 知乎, 2022-03-27.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220329035405/https://www.zhihu.com/question/524345403)）

[^z5]: itemqq, 《[gitee 把图床 ban 掉了？](https://www.v2ex.com/t/842932)》, V2EX, 2022-03-25.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220326011741/https://www.v2ex.com/t/842932)）

[^gitee_terms]: 《[网站使用条款](https://gitee.com/terms)》, Gitee.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20180316222901/https://gitee.com/terms)）

[^2409]: Jeff Tian, 《[如何看待开源中国Gitee在不通知用户的情况下突然禁止图床外链访问，导致用户权益受损的行为？](https://www.zhihu.com/question/524345403/answer/2409484751)》, 知乎, 2022-03-27.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220519161838/https://www.zhihu.com/question/524345403/answer/2409484751)）

[^I4R31X]: cvicse004861, 《[私有仓库转公开仓库时没有仓库公开须知 · Issue \#I4R31X](https://gitee.com/oschina/git-osc/issues/I4R31X)》, Gitee, 2022-01-17.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220519163229/https://gitee.com/oschina/git-osc/issues/I4R31X)）

[^93931]: 山外的鸭子哥, 《[码云(Gitee)宣布托管开源项目先审后发 承诺合法无违规经人工审核后才可访问](https://www.landiannews.com/archives/93931.html)》, 蓝点网, 2022-05-19.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220519165657/https://www.landiannews.com/archives/93931.html)）

[^88365]: 野蕨菜, 《[如何看待 5 月 18 日 Gitee 仓库开源须审核，已开源部分仓库暂时关闭，审核通过后再次公开？](https://www.zhihu.com/question/533388365)》, 知乎, 2022-05-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20230127115908/https://www.zhihu.com/question/533388365)）

[^5534534]: OSCHINA编辑部, 《[险被 GitHub 收购？近期审核风波？Gitee 创始人出面回应](https://my.oschina.net/oscpyaqxylk/blog/5534534)》, 开源中国, 2022-06-02.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705004616/https://my.oschina.net/oscpyaqxylk/blog/5534534)）

[^533388365]: 王德福, 《[如何看待 5 月 18 日 Gitee 仓库开源须审核，已开源部分仓库暂时关闭，审核通过后再次公开？](https://www.zhihu.com/question/533388365/answer/2492549159)》, 知乎, 2022-05-19.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220519131519/https://www.zhihu.com/question/533388365/answer/2492549159)）

[^5371]: xiaozhch5, 《[Gitee代码提交需谨慎，代码中含有save也被拒绝](https://lrting.top/qapress/5371.html)》, 从大数据到人工智能, 2022-05-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705072105/https://lrting.top/qapress/5371.html)）

[^I5EYEC]: 大风和豆腐干, 《[为啥我写个文章都违规了 · Issue \#I5EYEC](https://gitee.com/oschina/git-osc/issues/I5EYEC)》, Gitee, 2022-06-30.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220704145036/https://gitee.com/oschina/git-osc/issues/I5EYEC)）

[^I5F3YL]: Think, 《[index.html包含敏感词 · Issue \#I5F3YL](https://gitee.com/oschina/git-osc/issues/I5F3YL)》, Gitee, 2022-07-01.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220704194506/https://gitee.com/oschina/git-osc/issues/I5F3YL)）

[^864017]: realpg, 《[在 gitee，你的代码里不能包含 SAVE。。。](https://www.v2ex.com/t/864017)》, V2EX／[水深火热](/website/V2EX.md#水深火热), 2022-07-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705000050/https://www.v2ex.com/t/864017)）

[^I4NL8O]: get2bad, 《[gitee pages审核总是违规，纯技术博客，有什么问题嘛？ · Issue \#I4NL8O](https://gitee.com/oschina/git-osc/issues/I4NL8O)》, Gitee, 2021-12-22.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220705075323/https://gitee.com/oschina/git-osc/issues/I4NL8O)）

[^88259]: JasonkayZK, 《[当年gitee pages的博客因为写了篇红黑树，里面带了“左倾”、“右倾”这两个字导致整个博客被封 ……](https://twitter.com/Jasonkay_ZK/status/1527297310811488259)》, Twitter, 2022-05-19.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220519143836/https://twitter.com/Jasonkay_ZK/status/1527297310811488259)）

[^2446]: VibMike, 《[Screenshot_2024-05-01-14-50-02-446_com.tencent.mm-edit.jpg](https://gitee.com/VibMike/about-gitee-pages/blob/master/Screenshot_2024-05-01-14-50-02-446_com.tencent.mm-edit.jpg)》, Gitee, 2024-05-01.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240506155425/https://gitee.com/VibMike/about-gitee-pages/blob/master/Screenshot_2024-05-01-14-50-02-446_com.tencent.mm-edit.jpg)）

[^I9L5FJ]: VibMike, 《[关于GiteePages无法启动和更新的看过来！ · Issue \#I9L5FJ](https://gitee.com/oschina/git-osc/issues/I9L5FJ?from=project-issue)》, Gitee, 2024-05-01.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240506161836/https://gitee.com/oschina/git-osc/issues/I9L5FJ?from=project-issue)）

[^1037924]: dong706, 《[Gitee Pages 已经失联第六天了...](https://www.v2ex.com/t/1037924)》, V2EX, 2024-05-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240507075216/https://www.v2ex.com/t/1037924)）

[^logo]: 《[File:Logo gitee g red.svg](https://commons.wikimedia.org/wiki/File:Logo_gitee_g_red.svg)》, Wikimedia Commons.（参照 2026-12-22）
