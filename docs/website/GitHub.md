---
title: GitHub
description: "代码托管平台 GitHub 在大陆的遭遇：2013 年和 2014 年两次被封锁后解封，2015 年遭「大炮」攻击，2021 年起受网络劣化干扰，2025 年又因自身配置失误屏蔽大陆用户，也收录开源作者被跨省抓捕的经过。"
date: "2026-12-30T20:29:53"
banner:
  scene: full-github
  aliases: []
tags:
- github
- gfw
search_aliases: [Gist, GitHub Pages, 大炮, Great Cannon, Aria, kosuo]
dateCreated: "2021-05-22T12:44:35"
---

## 简介

> [!summary inline end]+ GitHub
>
> ![GitHub 标志](https://media.gledos.science/ggame/website/GitHub/logo.svg#only-light){ width="90" data-footnote="logo" }
> ![GitHub 标志](https://media.gledos.science/ggame/website/GitHub/logo-white.svg#only-dark){ width="90" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | GitHub |
> | --- | --- |
> | 类型 | 代码托管平台 |
> | 网址 | [github.com](https://github.com/) |
> | 运营者 | GitHub（微软子公司） |
> | 相关域名 | [github.io](/website/次级域名/github.io.md)<br>githubusercontent.com |
> | GFW 状态 | 时通时断，见 [网络劣化](#网络劣化) |
>
> </div>

GitHub 是在线的软件源代码托管平台，用版本控制软件 Git 管理代码，2018 年被微软收购。[^wiki]

大陆很多程序员的工作离不开它，它也存放着翻墙软件和不少在大陆被删除的内容。
从 2013 年起，它多次被封锁、干扰和攻击，但没有像 Google 那样被长期完全封锁。

用 GitHub 发起的抗议活动，见 [996](/meme/996.md)。

## 两次封锁和抗议

### 2013年1月

2013年1月18日，<ruby>防火长城<rt>GFW</rt></ruby>开始重置访问 `*.github.com` 的连接，1月21日 扩大为对全部 GitHub 域名的 DNS 污染，网站在大陆完全无法访问。[^gf13]
程序员 Rei 列出当时流传的三种猜测：春运火车票的抢票插件、GitHub Pages 上的「反动信息」，以及探测防火墙位置的项目。真正的原因没有答案。[^sg2]

除了在网上抱怨，许多人还到工业和信息化部的网站填写申诉，再把申诉内容或编号贴出来。李开复也在微博上抗议。[^sg2]
1月23日，GitHub 解封。[^gf13]

1月26日 晚上 8 点左右，大陆用户访问 GitHub 时收到伪造的证书，也就是遭到<ruby>中间人攻击<rt>攻击者冒充网站，截取双方的通信</rt></ruby>，大约一小时后停止。[^net]

### 2014年2月

2014年2月19日，GitHub 使用的 CDN（内容分发网络）域名 `github.global.ssl.fastly.net` 被屏蔽，网站基本不能用。Twitter 也用这家 CDN，所以多数人猜 GitHub 是「躺着中枪」。
程序员们再次向工信部申诉，两天后解封。Rei 把这两次抗议写成《我们拯救了 Github 两次》。[^sg2]

同年 11月，用来分享代码片段的 GitHub Gist 被封锁。[^cen]

## 2015 年「大炮」攻击

2015年3月26日，GitHub 遭到当时它历史上最大的 DDoS 攻击。攻击者利用不知情网民的浏览器，向 GitHub 发送大量请求。GitHub 说，对方的目的是逼它删除某一类内容。[^dd]

加拿大的公民实验室（Citizen Lab）发现，攻击针对的是反审查组织 GreatFire 在 GitHub 上的两个页面。GreatFire 在 3月16日 已发现，自己租用的服务器受到同样的攻击。[^cl]
有人在中国的网络上截下发往百度服务器的部分请求，换成恶意脚本，百度否认自己的服务器被入侵。实验室把这种武器命名为「大炮」（Great Cannon），认为它属于中国政府，与防火长城放在一起，但是另一套系统。[^cl]

## 中国机构的删除请求

GitHub 会在 `gov-takedowns` 仓库里公开各国政府的删除请求。中国机构的请求有：

+   2016年6月8日，中国网络空间安全协会要求删除 匿名博主「编程随想」 的 `zhao` 仓库里的一条讨论，称它诽谤国家领导人。[^zhao]
+   2019年9月 至 12月，公安部网络安全保卫局多次要求删除与法轮功有关的仓库和文件，并说如果办不到，至少让中国 IP 地址的用户看不到。[^mps]
+   2021年1月，北京网络行业协会两次要求删除两名用户的声音合成软件，并关闭账号，理由是这些软件损害国家荣誉和利益。[^bnia]

## App Store 大陆区下架

2020年3月18日，GitHub 的官方 App 在 App Store 上架。[^1132][^653739]
2021年5月，它从 App Store 大陆区下架，没有公布原因。[^778475]

## GitHub Pages 受限

GitHub Pages 是 GitHub 的静态网站托管服务。2020年7月 月底起，它使用的域名受到封锁，详见 [github.io](/website/次级域名/github.io.md)。

## 网络劣化

2021年3月4日，用户 XIU2 发现 GitHub 时断时续：一访问它，对应 IP 地址的 443 端口就会超时约三分钟，之后又能连上。
同一 IP 的 80 端口和 Ping 一直正常。[^58568] 所以网页刚刚还能打开，刷新一下就可能打不开。
本站把这种做法称为 [GFW](/censorship/技术/GFW.md) 的「网络劣化」：不完全封锁网站，只让连接变得不稳定。

## 2022年5月 广东的 DNS 异常

2022年5月27日，有广东宽带用户发现，运营商的 DNS 把 GitHub 解析到了 `127.0.0.1`，也就是用户自己的电脑。[^855574]
回帖里也有人说，广东移动和广东联通这几天都是这样。[^855574]
编者当时查到，也有解析到 `0.0.0.0` 的情况。[^4d24ec]

受影响的运营商 DNS 至少有：

+   `202.96.128.86`
+   `202.96.134.33`

## 2022年12月 跳转到反诈页面

2022年12月6日 左右，大陆许多地方无法访问 GitHub。[^2ac5c] 电信用户发现，域名被解析到国家反诈中心的地址，[^900476][^900485]
使用 114 DNS（一种公共 DNS）时，也会跳转到反诈页面。[^dIL7A]

有人认为，拦截的是河北省公安反诈中心，原因是 GitHub 上的 `antizhapian` 项目。[^900605] 这只是发帖人的说法。
另见 [国家反诈中心](/censorship/国家反诈中心.md)。

## 2024 年大范围封锁

2024年1月16日 起，不少用户发现 GitHub 难以连接，通过 SSH 推送和拉取代码时尤其明显。[^13632][^09542][^agzif]
大陆的 DNS 会把 GitHub 解析到新加坡节点 `20.205.243.166`，而这个 IP 地址在全国被「空路由」，发往它的数据都会被丢弃。GitHub 的其它 IP 地址当时仍然正常，[^09169]
所以修改 hosts 文件就能绕过。也有用户没有受到影响。

2024年2月19日，有人注意到封锁已经解除。当天的测试中，180 个节点有 147 个能连通，连通率 81.7 %，[^7e381]
而之前受 [网络劣化](#网络劣化) 影响，连通率在 50 % 左右。

2024年10月5日，又有人发帖问 SSH 是否被封，但贴出的错误信息其实是 `20.205.243.160` 的 443 端口超时。[^77793]
发帖人在广州，当时没有见到其它地区的报告。

### 网络测试

| 时间               | 测试工具 | 节点数量 | 连通数量 | 连通率 |
| ------------------ | -------- | -------- | -------- | -----: |
| 2024-01-18[^05966] | 17CE     | 176      | 13       |  7.4 % |
| 2024-02-19[^7e381] | 17CE     | 180      | 147      | 81.7 % |
| 2024-02-21[^qD5xo] | 阿里云   | 238      | 193      | 81.1 % |
| 2024-02-22[^odcrM] | 阿里云   | 236      | 193      | 81.8 % |

## 2025 年 GitHub 限制访问

### 4月13日：大陆无法连接的一天

2025年4月13日 03:58 起，GitHub 向大陆 IP 地址返回「403 Forbidden」。
没有登录的用户会看到「Access to this site has been restricted」，也就是访问受限；已经登录的不受影响。[^25154][^56515][^82752] 香港、新加坡等地也有人受到波及。[^25154]

当时有人猜测这是防滥用功能误触发，因为短时间内请求过多时也会出现同样的提示，[^stoh4]
也有人担心是新一轮网络攻击，或者美国开始「源代码禁运」。
禁运有先例：2019年7月，一名伊朗用户因为美国贸易管制，被 GitHub 限制了账号。[^2cb74]

GitHub 事后说，原因是一次配置更改造成了意外影响，从北京时间 04:01 持续到 22:55，来自中国的匿名请求最多有 4 % 失败。[^9swln]

4月15日，部分没有登录的 Safari 浏览器用户又看到同样的提示，GitHub 用了四十多分钟修复。[^bghdy]

### 4月29日：简体中文浏览器受限

2025年4月29日 起，浏览器语言为简体中文（`zh-CN`）的用户，访问 GitHub 上的原始文件和图片时，经常遇到「429」错误，提示「Access has been restricted」。[^1156][^32522][^57992]
受影响的域名有 `raw.githubusercontent.com`、`user-images.githubusercontent.com`、`private-user-images.githubusercontent.com`、
`avatars.githubusercontent.com` 和 `camo.githubusercontent.com`。[^57887]

对触发条件有两种说法：

+   博主秋风于渭水测试后认为，要 IP 地址或浏览器标识可疑，语言又是中文时才会触发，更像是反爬虫措施。[^1156] 蓝点网的说法相近。[^96170]
+   小众软件则说，与 IP 地址关系不大，只要浏览器语言是简体中文就会遇到。[^32522]

当时的缓解办法是换一个 IP 地址，[^1156] 或者在浏览器的语言设置里把英语移到最上面。[^32522]

## 开源软件作者被跨省

### Aria 作者

Aria 是 Android 平台的开源下载框架，与知名的下载工具 aria2 无关。
2024年6月4日，作者 AriaLyy 删除了 GitHub 仓库里的全部代码。[^60109][^60121]
他的其它一些仓库也被删除或隐藏，[^01457][^62427][^04808] 其中有 Android 平台的密码管理器 KeepassA。[^52235]

8月16日，有人在他的博客评论里询问 Aria 的情况，他回复：「因Aria被诈骗份子使用，导致我被跨省，我不会维护也不会提供任何技术支持，建议自己解决。」[^62705]
半小时后，他又更新了仓库的介绍：

> [!quote]+ Update README.md[^52110]
>
> 因Aria被诈骗份子使用，导致我被跨省，因此本项目源码永久删除。最后说一句，诈骗份子死全家，奉劝给诈骗份子写代码的逼人和狗，别他妈用开源代码，害了广大开源作者。

8月17日，IT之家报道了此事，[^25258] 新浪、凤凰网等媒体转载。
IT之家在次日之前删除了报道，转载的文章则没有删除。

### 开发者 kosuo

2021年6月，又有一件类似的事传开。开发者 kosuo 写了一个免费软件，能把网页封装成手机 App，结果被人用来制作诈骗 App。
下面的经过来自他在<ruby>全球主机交流论坛<rt>Hostloc</rt></ruby>的自述。

他说，警方抓他，是因为诈骗 App 的签名是他的；当年严打电信诈骗，每个警局都有相应的指标。[^59851]
在杭州，他以诈骗的名义被关进看守所 37 天，直到检察院认为证据不足，不批准逮捕，取保候审。[^59851][^59229]
原定 5月1日 的婚礼取消，未婚妻家里退了婚；房贷逾期上了征信，工作也丢了。[^59851]

6月21日，8 名福建刑警从阳台窗户翻进他家，把他按住，带到南京市公安局审讯，之后放他回家。
当时，杭州、温州、福建、北京、上海和南京的警方都找过他：客气的打电话请他协助调查，也有的当着邻居和新同事的面把他带走。[^59851]

2021年10月，他以「非法获取计算机信息系统数据罪」被判处有期徒刑六个月，缓刑一年，罚金一万元，退赃 1.5 万元。[^02891]
他曾把软件的源码卖给别人，买家没有抓到。[^02891]

> [!rule]+ 判决书摘录[^02891]
>
> 第六十四条的规定，判决如下：
>
> 一、被告人**许金星**{: .mohu }犯非法获取计算机信息系统数据罪，判处
> 有期徒刑六个月，缓刑一年，罚金人民币一万元。
>
> （缓刑考验期限从判决确定之日起计算。罚金已缴纳。）
>
> 二、退赃款人民币 15000 元，由公安机关发还被害单位。
>
> 如不服本判决，可在接到判决书的第二日起十日内，通过本
> 院或者直接向江苏省南京市中级人民法院提出上诉。书面上诉的，
> 应当提交上诉状正本一份，副本二份。
>
> 审判员：**洪超兰**{: .mohu }
> {: align=right }

缓刑期间，他要开通手机定位、参加劳动改造，仍不断被各地警方传唤，10月15日 又被浙江湖州警方找去。[^04585]
他说，因为有逮捕记录，开不出无犯罪记录证明，做不了很多工作：更好的公司去不了，[^59851] 有人劝他去送外卖，他说「人家站不要」。[^13709]
缓刑期间，他在论坛上接外包。[^13709]
传唤又至少两次耽误了交付。[^42753][^13761] 2022年5月，他说自己的刑事案件已经终止侦查。[^13761]

<!-- 「去年 12 月的时候也是一个 mjj 找我做东西，给了 1k，回头我就给湖州薅走了。等我回来那哥们都把我删了已经。」 -->

2022年7月 和 2023年3月，先后有客户发帖说他收钱后拖延了半年和一年多，也不主动联系，还有人说他删了 QQ、不回站内消息，要他退钱，论坛里也有人说他是骗子。[^40413][^53173]
他从 2023年3月30日 起没有再登录论坛。[^53173] 圈钱后跑路，是他被认为消失的原因，真正的原因不明。

<!-- 现在还好，跟网安合作搞点事 -->

## 相关内容

> [!abstract]+ 相关链接
>
> +   [大炮（网络攻击工具）](https://zh.wikipedia.org/zh-tw/大炮_(网络攻击工具))，维基百科
> +   Aria 报道的转载：[新浪](https://web.archive.org/web/20240817161607/https://finance.sina.com.cn/tech/digi/2024-08-17/doc-incixcsn5029380.shtml "Internet Archive")、[DoNews](https://web.archive.org/web/20240817161959/https://www.donews.com/news/detail/4/4485373.html "Internet Archive")、[凤凰网](https://web.archive.org/web/20240819042045/https://tech.ifeng.com/c/8c7DKDkxzyc "Internet Archive")、[开源中国](https://web.archive.org/web/20240819042057/https://www.oschina.net/news/307530 "Internet Archive")

[^wiki]: 《[GitHub](https://zh.wikipedia.org/wiki/GitHub)》, 维基百科.（参照 2026-12-22）

[^gf13]: *[GitHub blocked in China - how it happened, how to get around it, and where it will take us](https://en.greatfire.org/blog/2013/jan/github-blocked-heres-why)*, GreatFire, 2013-01-23.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125350/https://en.greatfire.org/blog/2013/jan/github-blocked-heres-why)）

[^sg2]: Rei, 《[我们拯救了 Github 两次](https://chloerei.com/2014/02/24/we-saved-github-twice/)》, Rei 的博客, 2014-02-24.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20221207065318/https://chloerei.com/2014/02/24/we-saved-github-twice/)）

[^net]: Erik Hjelmvik, *[Forensics of Chinese MITM on GitHub](https://www.netresec.com/?page=Blog&month=2013-02&post=Forensics-of-Chinese-MITM-on-GitHub)*, Netresec, 2013-02-02.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125617/https://www.netresec.com/?page=Blog&month=2013-02&post=Forensics-of-Chinese-MITM-on-GitHub)）

[^cen]: 《[对GitHub的审查和封锁](https://zh.wikipedia.org/wiki/对GitHub的审查和封锁)》, 维基百科.（参照 2026-12-22）

[^dd]: Jesse Newland, *[Large Scale DDoS Attack on github.com](https://github.blog/news-insights/company-news/large-scale-ddos-attack-on-github-com/)*, The GitHub Blog, 2015-03-28.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125647/https://blog.github.com/news-insights/company-news/large-scale-ddos-attack-on-github-com/)）

[^cl]: Bill Marczak 等, *[China’s Great Cannon](https://citizenlab.ca/2015/04/chinas-great-cannon/)*, The Citizen Lab, 2015-04-10.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125420/https://citizenlab.ca/research/chinas-great-cannon/)）

[^zhao]: Cyber Security Association of China, *[2016-06-08-programthink-zhao.md](https://github.com/github/gov-takedowns/blob/master/China/2016/2016-06-08-programthink-zhao.md)*, GitHub, 2016-06-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125435/https://github.com/github/gov-takedowns/blob/master/China/2016/2016-06-08-programthink-zhao.md)）

[^mps]: 公安部网络安全保卫局, *[2019-09-05-MPS.md](https://github.com/github/gov-takedowns/blob/master/China/2019/2019-09-05-MPS.md)*, GitHub, 2019-09-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125632/https://github.com/github/gov-takedowns/blob/master/China/2019/2019-09-05-MPS.md)）

[^bnia]: Beijing Network Industry Association, *[2021-01-22-BNIA.md](https://github.com/github/gov-takedowns/blob/master/China/2021/2021-01-22-BNIA.md)*, GitHub, 2021-01-22.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20261222125543/https://github.com/github/gov-takedowns/blob/master/China/2021/2021-01-22-BNIA.md)）

[^1132]: *[GitHub 正式上架 App Store 了 · Issue #1132 · ruanyf/weekly](https://github.com/ruanyf/weekly/issues/1132)*, GitHub, 2020-03-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210522115601/https://github.com/ruanyf/weekly/issues/1132)）

[^653739]: 《[Github 官方 app 终于上架了](https://www.v2ex.com/t/653739)》, V2EX, 2020-03-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210522122657/https://www.v2ex.com/t/653739)）

[^778475]: 《[国区 App Store 里找不到 GitHub](https://www.v2ex.com/t/778475)》, V2EX, 2021-05-22.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210522033157/https://www.v2ex.com/t/778475)）

[^58568]: XIU2, 《[只要 Github 域名指向任意 IP，该 IP 的 443 端口就会超时 3 分钟（TCPing， 80 端口正常），求解！](https://v2ex.com/t/758568)》, V2EX, 2021-03-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20230217100245/https://v2ex.com/t/758568)）

[^855574]: hhyygg, 《[运营商 DNS 将 GitHub 指向的本地](https://www.v2ex.com/t/855574)》, V2EX, 2022-05-27.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220528032521/https://www.v2ex.com/t/855574)）

[^4d24ec]: 《[github.com DNS检测](https://zijian.aliyun.com/detect/dns/DNS_PING-4d24ececaff9db99decd9d9d0b35203b-1652406274446)》, 阿里云网站运维检测平台, 2022-05-13.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220513014638/https://zijian.aliyun.com/detect/dns/DNS_PING-4d24ececaff9db99decd9d9d0b35203b-1652406274446)）附言：旧稿贴的这个网址，原是对 `repo.maven.apache.org` 的检测；快照只有网页框架，看不到检测结果

[^2ac5c]: 《[检测目标https://github.com/](https://boce.aliyun.com/detect/http/5d555ac9ce344acf8fa9c187b3a2ac5c)》, 阿里云网站运维检测平台, 2022-12-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20221206095415/https://boce.aliyun.com/detect/http/5d555ac9ce344acf8fa9c187b3a2ac5c)）

[^900476]: eightsheep, 《[github 访问的问题](https://www.v2ex.com/t/900476)》, V2EX, 2022-12-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20221206095500/https://www.v2ex.com/t/900476)）

[^900485]: w950888, 《[有人发现么, 今天电信访问 github 被解析到了国家反诈中心](https://www.v2ex.com/t/900485)》, V2EX, 2022-12-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20221206095506/https://www.v2ex.com/t/900485)）

[^dIL7A]: 🥥🐑 王小美 (@mashiro), 「[114.114.114.114会把GitHub劫持到到反诈中心页面](https://m.moec.top/notes/98fey3rk7v)」, 萌c, 2022-12-08.（参照 2024-03-11, [Archive Today](http://archive.today/2022.12.08-074530/https://m.moec.top/notes/98fey3rk7v)）

[^900605]: zanzhz1101, 《[如何评价本次 github 被大范围 dns 污染](https://www.v2ex.com/t/900605)》, V2EX／[水深火热](/website/V2EX.md#水深火热), 2022-12-06.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20221206203742/https://www.v2ex.com/t/900605)）

[^13632]: *[https://github.com GFW 测试](https://blocky.greatfire.org/detail/13632/https://github.com%23)*, Blocky, 2024-01-19.（参照 2024-01-19, [Archive Today](http://archive.today/2024.01.19-015102/https://blocky.greatfire.org/detail/13632/https://github.com%23)）

[^09542]: kylebing, 《[好奇怪，这两天 github 通过 ssh 的方式无法 push 或 pull 了](https://v2ex.com/t/1009542)》, V2EX, 2024-01-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240119015312/https://v2ex.com/t/1009542)）

[^agzif]: BG5USN, 「[The ssh to GitHub is block by GFW today?](https://twitter.com/BG5USN/status/1747288110197514262)」, X（原 Twitter）, 2024-01-17.（参照 2024-01-19, [Archive Today](http://archive.today/2024.01.19-082013/https://twitter.com/BG5USN/status/1747288110197514262)）

[^09169]: zhanglintc, 《[你们的 GitHub 今天有问题吗？](https://v2ex.com/t/1009169)》, V2EX, 2024-01-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240119015302/https://v2ex.com/t/1009169)）

[^7e381]: 《[www.17ce.com GET测试结果](https://17ce.com/site/http/20240219_6c835600cef511ee8793ffe35d67e381:1.html)》, 网站速度测试 17CE, 2024-02-19.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240219070934/https://17ce.com/site/http/20240219_6c835600cef511ee8793ffe35d67e381:1.html)）

[^77793]: xuelang, 《[github ssh 协议也被封了？](https://v2ex.com/t/1077793)》, V2EX, 2024-10-05.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20241006092134/https://v2ex.com/t/1077793)）

[^05966]: 《[www.17ce.com GET 测试结果](https://17ce.com/site/http/20240118_ae9a0810b61611eebeeda57922605966:1.html)》, 网站速度测试 17CE, 2024-01-18.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240118153340/https://17ce.com/site/http/20240118_ae9a0810b61611eebeeda57922605966:1.html)）

[^qD5xo]: *[github.com HTTP Test](https://boce.aliyun.com/detect/http/4c020e9f7f0f4f56ab2686f90a5987d1)*, 阿里云网站运维检测平台, 2024-02-21.（参照 2024-02-22, [Ghostarchive](https://ghostarchive.org/archive/qD5xo)）

[^odcrM]: *[github.com HTTP Test](https://boce.aliyun.com/detect/http/c266725cc83e48488dedea180cab3873)*, 阿里云网站运维检测平台, 2024-02-22.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240222031149/https://boce.aliyun.com/detect/http/c266725cc83e48488dedea180cab3873)）

[^25154]: SpaceTimee, 《[Github 主动屏蔽事件全记录及其绕过](https://v2ex.com/t/1125154)》, V2EX, 2025-04-13.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250414054419/https://v2ex.com/t/1125154)）

[^56515]: *[Access to this site has been restricted](https://github.com/orgs/community/discussions/156515)*, GitHub Community, Discussion #156515, 2025-04-13.（参照 2025-04-15；相关的 V2EX 帖子早期版本：[Internet Archive](https://web.archive.org/web/20250413135923/https://v2ex.com/t/1125154)）

[^82752]: 《[github.com GET 测试结果](https://www.17ce.com/site/http/20250413_0a9bd740182411f0b3e2f1f3d5982752:1.html)》, 网站速度测试 17CE, 2025-04-13.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250413050541/https://www.17ce.com/site/http/20250413_0a9bd740182411f0b3e2f1f3d5982752:1.html)）

[^stoh4]: BrockPlaysFortniteYT, *[Access to github denied?](https://www.reddit.com/r/AskProgramming/comments/12stoh4/access_to_github_denied/)*, r/AskProgramming, 2023-04-20.（参照 2025-04-15）

[^2cb74]: Hamed, *[GitHub blocked my account and they think I’m developing nuclear weapons](https://medium.com/@hamed/github-blocked-my-account-and-they-think-im-developing-nuclear-weapons-e7e1fe62cb74)*, Medium, 2019-07.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20190725170128/https://medium.com/@hamed/github-blocked-my-account-and-they-think-im-developing-nuclear-weapons-e7e1fe62cb74)）

[^9swln]: *[[Retroactive] Access from China temporarily blocked for users that were not logged in](https://www.githubstatus.com/incidents/jfvgcls9swln)*, GitHub Status, 2025-04-13.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250415151051/https://www.githubstatus.com/incidents/jfvgcls9swln)）

[^bghdy]: *[Disruption with some GitHub services for Safari Users](https://www.githubstatus.com/incidents/0r3t35cbghdy)*, GitHub Status, 2025-04-15.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250415145733/https://www.githubstatus.com/incidents/0r3t35cbghdy)）

[^1156]: 秋风于渭水, 《[GitHub 阻止中文用户访问了 吗？(附临时解决方案)](https://www.tjsky.net/news/1156)》, 秋风于渭水, 2025-04-29.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250501080437/https://www.tjsky.net/news/1156)）

[^32522]: 青小蛙, 《[GitHub 被访问限制，Access has been restricted 错误临时解决方案[Chrome/Edge/Firefox]](https://www.appinn.com/github-access-has-been-restricted-429/)》, 小众软件, 2025-04-30.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250430232522/https://www.appinn.com/github-access-has-been-restricted-429/)）

[^57992]: LOWERTOP, *[Strong Condemnation of GitHub’s Discriminatory Restrictions Against Chinese Users](https://github.com/orgs/community/discussions/157992)*, GitHub Community, Discussion #157992, 2025-04-30.（参照 2025-05-01）

[^57887]: Aoang, *[Persistent HTTP 429 Rate Limiting on \*.githubusercontent.com Triggered by Accept-Language: zh-CN Header](https://github.com/orgs/community/discussions/157887)*, GitHub Community, Discussion #157887, 2025-04-29.（参照 2025-05-01）

[^96170]: 蓝点网, 《[GitHub实施更严格的风控规则阻止中文用户访问 疑似是为了反爬虫和反抓取](https://www.cnbeta.com.tw/articles/tech/1496170.htm)》, cnBeta.COM, 2025-04-29.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20250501091411/https://www.cnbeta.com.tw/articles/tech/1496170.htm)）

[^60109]: AriaLyy, *[Commit b8236d1 · AriaLyy/Aria](https://github.com/AriaLyy/Aria/commit/b8236d1105d01462f66bf007482fe9b7ea84c5e1)*, GitHub, 2024-06-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240817160109/https://github.com/AriaLyy/Aria/commit/b8236d1105d01462f66bf007482fe9b7ea84c5e1)）

[^60121]: AriaLyy, *[Commits · AriaLyy/Aria](https://github.com/AriaLyy/Aria/commits/16e1fddca5996c1b2aba8b3284a0389f372ccf0b/)*, GitHub, 2024-06-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240817160121/https://github.com/AriaLyy/Aria/commits/16e1fddca5996c1b2aba8b3284a0389f372ccf0b/)）

[^01457]: AriaLyy, *[AriaLyy/AbsAdapter: android Adapter 工具类](https://github.com/AriaLyy/AbsAdapter)*, GitHub, 2020-10-11.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201011201457/https://github.com/AriaLyy/AbsAdapter)）

[^62427]: AriaLyy, *[AriaLyy/MVVM: Android MVVM框架](https://github.com/AriaLyy/MVVM)*, GitHub, 2020-12-09.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20201209062427/https://github.com/AriaLyy/MVVM)）

[^04808]: *[AriaLyy (lyy)](https://github.com/AriaLyy)*, GitHub, 2024-03-27.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240327104808/https://github.com/AriaLyy)）

[^52235]: AriaLyy, *[AriaLyy/KeepassA: Android Keepass Software based on Keepass database](https://github.com/arialyy/KeepassA)*, GitHub, 2022-09-24.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220924052235/https://github.com/arialyy/KeepassA)）

[^62705]: AriaLyy, *[Flutter实战-原来你是这样的Bloc - 水沝淼 · Issue #207 · AriaLyy/blog_comments](https://github.com/AriaLyy/blog_comments/issues/207)*, GitHub, 2024-08-14.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240817162705/https://github.com/AriaLyy/blog_comments/issues/207)）

[^52110]: AriaLyy, *[Update README.md · AriaLyy/Aria@eca89ea](https://github.com/AriaLyy/Aria/commit/eca89ea8b64123a0702f4e293ea7a1c6f299f702)*, GitHub, 2024-08-16.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240816052110/https://github.com/AriaLyy/Aria/commit/eca89ea8b64123a0702f4e293ea7a1c6f299f702)）

[^25258]: 故渊, 《[开源下载器 Aria 因被诈骗分子使用，开发者清空 GitHub 代码库](https://www.ithome.com/0/789/124.htm)》, IT之家, 2024-08-17.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240817025258/https://www.ithome.com/0/789/124.htm)）

[^59851]: kosuo, 《[今天福建刑J来了，又差点被带走](https://hostloc.com/thread-859851-1-1.html)》, 全球主机交流论坛, 2021-06-22.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210621172018/https://hostloc.com/thread-859851-1-1.html)）

[^59229]: kosuo, 《[没事不要做非法的事，还有12天就判了，忐忑](https://hostloc.com/thread-859229-1-1.html)》, 全球主机交流论坛, 2021-06-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20210620001655/https://hostloc.com/thread-859229-1-1.html)）

[^02891]: kosuo, 《[一切终于尘埃落定，判六个月缓一年，罚金若干](https://hostloc.com/thread-902891-1-1.html)》, 全球主机交流论坛, 2021-10-11.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20211012004022/https://hostloc.com/thread-902891-1-1.html)）

[^04585]: kosuo, 《[判缓刑后续，又被湖州警方找了](https://hostloc.com/thread-904585-1-1.html)》, 全球主机交流论坛, 2021-10-15.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20211015095601/https://hostloc.com/thread-904585-1-1.html)）

[^13709]: kosuo, 《[来点业务啊，缓刑期天天要打卡检查，公司也不让开](https://hostloc.com/thread-913709-1-1.html)》, 全球主机交流论坛, 2021-11-04.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20211128043525/https://hostloc.com/thread-913709-1-1.html)）

[^42753]: kosuo, 《[缓刑又尼玛被传讯了，风里雨里，你奶。。。](https://hostloc.com/thread-942753-1-1.html)》, 全球主机交流论坛, 2021-12-20.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20220825231602/https://hostloc.com/thread-942753-1-1.html)）

[^13761]: kosuo, 《[定制那个，我不是骗子哈，不过确实是我耽误这个哥们事了](https://hostloc.com/thread-1013761-1-1.html)》, 全球主机交流论坛, 2022-05-08.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240818142616/https://hostloc.com/thread-1013761-1-1.html)）

[^40413]: mfyidc, 《[我太相信MJJ了被骗10天完成的工作,托了半年还没交付](https://hostloc.com/thread-1040413-1-1.html)》, 全球主机交流论坛, 2022-07-01.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240818143411/https://hostloc.com/thread-1040413-1-1.html)）

[^53173]: 豌豆荚, 《[kosuo大佬 你能把钱还了吗？活不干，qq删除，站内消息不回](https://hostloc.com/thread-1153173-1-1.html)》, 全球主机交流论坛, 2023-03-29.（参照 2026-12-22, [Internet Archive](https://web.archive.org/web/20240818135416/https://hostloc.com/thread-1153173-1-1.html)）

    「圈钱后跑路」出自本条目的旧版。这个帖子共 6 页，存档只有第 1 页，其中有「骗子」「钱一直不退」等说法，没有查到「圈钱后跑路」的出处。

[^logo]: 《[File:GitHub Invertocat Logo.svg](https://commons.wikimedia.org/wiki/File:GitHub_Invertocat_Logo.svg)》, Wikimedia Commons.（参照 2026-12-22）
