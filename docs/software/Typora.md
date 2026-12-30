---
title: Typora
description: "所见即所得的 Markdown 编辑器。2021年11月 开始收费，付款页面把台湾、香港标识为国家，官方用 div 遮住。同年底，官网 typora.io 被 GFW 封锁，软件激活失败，官方后来开设中文站。"
date: "2026-12-30T12:49:52"
tags:
- gfw
dateCreated: "2022-03-19T10:44:33"
banner:
  scene: full-typora
---

## 简介

> [!summary inline end]+ Typora
>
> ![Typora 图标，白色圆角方块上的黑色字母 T](https://media.gledos.science/ggame/software/Typora/logo.jxl){ id="fnref:logo" width="128" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Typora |
> | --- | --- |
> | 开发者 | Abner Lee[^it] |
> | 平台 | :material-microsoft-windows: Microsoft Windows<br>:material-apple: macOS<br>:simple-linux: Linux |
> | 类型 | Markdown 编辑器 |
> | 官网 | <https://typora.io/><br><https://typoraio.cn/> |
> | GFW 状态 | typora.io<br>[](https://en.greatfire.org/https/typora.io "GreatFire，2026-12-30 查询"){.gfw-blocked} blocked |
>
> </div>

Typora 是 Abner Lee 开发的 Markdown 编辑器，特点是所见即所得，编辑时直接显示排版后的效果。[^it]
它由大陆公司开发、发行，中文站的页脚署名是漆云（上海）科技有限公司。[^cn]

2021年11月，Typora 结束长期的免费测试，推出 1.0 版并开始收费，售价 14.99 美元或 89 元人民币。[^it]

## 支付页面的地区标识

开始收费后，Typora 使用的支付平台 FastSpring 在付款页面上把台湾和香港标识为国家。
知乎用户有木桑针对其他回答提到的「敏感地区问题」查看源码，说这个页面不是 Typora 做的，而是用 iframe 嵌入的 FastSpring 页面。[^471]

Typora 随后在 iframe 外面加了两个白色的 div，把台湾和香港的位置遮住。有木桑在 11月29日 编辑的回答里记下了这种做法，还说它没有考虑不同大小的屏幕。[^471]

## 官网被封锁

2021年12月 月初，typora.io 被 [GFW](../censorship/技术/GFW.md) 封锁。
GreatFire 从 2021年12月3日 起记录到干扰，2026年10月 的检测结果仍是被封锁。[^gf]
2021年12月3日，Typora 在 Twitter 说明了情况：

> [!quote]+ Typora 的推文[^1466]
>
> Announce (for Chinese User): 由于我们的网站在国内已被封锁，会导致激活失败，现已暂停国内销售。我们正在搭建国内的平台，但相关审核可能需要数天。有类似处理经验的也欢迎指导我们<helpus@typora.io> 🙏

封锁和支付页面的地区标识是否有关，目前不清楚。
2022年1月30日，博主 Plum 写道，一开始有「“极端民族主义者”（可能因为收费不满故意找茬）举报 Typora 首页的付费区域里 Taiwan 列在了 County 里，网站被墙了」，但文章没有给出依据。[^plum]

## 大陆服务器和中文站

联网激活 Typora 需要连接 store.typora.io，连不上时也可以试试离线激活。[^act]
为了解决大陆用户的激活问题，1.0.3 版增加了「Typora 服务使用国内服务器」选项。[^if]
官方的激活说明建议，连不上授权服务器的大陆用户打开这个选项。[^act]

随后，Typora 创建了中文站 `typoraio.cn`，避免用户因官网被封锁而无法连接服务器。
中文站提供安装包下载和激活说明。[^cn]

[^logo]: *[Typora](https://typora.io/)*.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261224030947/https://typora.io/)）

[^it]: 江离, 《[Markdown 编辑器 Typora 正式推出 1.0 版本，并开始收费](https://www.ithome.com/0/589/159.htm)》, IT之家, 2021-11-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211127092812/https://www.ithome.com/0/589/159.htm)）

[^cn]: 《[Typora 中文站](https://typoraio.cn/)》, Typora.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261121164056/https://typoraio.cn/)）

[^471]: 有木桑, 《[Typora 收费了，你还会继续选择使用它吗？](https://www.zhihu.com/question/501813614/answer/2247162125)》, 知乎, 2021-11-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220319124235/https://www.zhihu.com/question/501813614/answer/2247162125)）附言：原文只说用「两个div」遮住「那两个位置」，没有写明地区和颜色，截图没有存下来。

[^gf]: *[Is https://typora.io blocked in mainland China?](https://en.greatfire.org/https/typora.io)*, GreatFire, 2026-10-20.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230045759/https://en.greatfire.org/https/typora.io)）

[^1466]: Typora, 《[2021年12月2日 23:06 PST](https://twitter.com/Typora/status/1466665114824626179)》, Twitter, 2021-12-03.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211203071140/https://twitter.com/Typora/status/1466665114824626179)）

[^plum]: 《[关于 Typora 收费这件事](https://plumz.me/archives/12909/)》, Plum's Blog, 2022-01-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220319030000/https://plumz.me/archives/12909/)）

[^act]: *[Activate Typora](https://support.typora.io/activation/)*, Typora Support.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261217183733/https://support.typora.io/activation/)）

[^if]: 《[「用爱发电」6 年进入正式版，为什么说 Typora 是最好的 Markdown 编辑器？](https://www.ifanr.com/app/1459072)》, 爱范儿.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220601022108/https://www.ifanr.com/app/1459072)）
