---
title: github.io
description: "github.io 是 GitHub Pages 的域名，用来放用户的静态网站。2020年3月 大陆多地访问时遭到中间人攻击，证书被替换；7月 月底有人发现无法连接，大量大陆 DNS 把它解析到 127.0.0.1。"
date: "2026-12-31T12:03:52"
banner:
  scene: full-github-io
tags:
- github
dateCreated: "2022-05-18T02:38:25"
---

## 简介

> [!summary inline end]+ github.io
>
> <div markdown=1 class="infobox">
>
> | 名称 | github.io |
> | --- | --- |
> | 类型 | GitHub Pages 的域名 |
> | 运营者 | GitHub |
> | 状态 | 在线 |
> | GFW 状态 | [](https://en.greatfire.org/https/github.io "GreatFire，2026-12-30 查询"){.gfw-partial} intermittent |
>
> </div>

github.io 是 GitHub Pages 的域名，任何 [GitHub](../GitHub.md) 用户都能使用 GitHub Pages 搭建静态网站，默认网址是 `用户名.github.io`，项目的网站再加上仓库名。[^pages]

## 中间人攻击

2020年3月26日，据蓝点网的网友反馈，大陆部分地区的用户访问 GitHub、GitHub.io 和京东等网站时，
网站的证书被换成攻击者的自签名证书，也就是遭到中间人攻击。
移动、联通、电信和教育网都能复现，其中 GitHub.io 涉及最广。从大陆以外访问没有异常。蓝点网当晚说，攻击已经持续四个小时，还没有恢复。[^18176]

当天下午，V2EX 用户「WoodenRobot」发帖说，GitHub Pages 开启 HTTPS 后，证书都变了。
回帖里有多人测试，被劫持的是 HTTPS 使用的 443 端口，80 端口正常。
假证书里写有一个 QQ 邮箱，有一名用户说，3月25日 下午就在自己的网站上看到过。
浙江移动、黑龙江电信、安徽电信和北京联通都有用户说没有复现，其中北京联通和浙江移动也有用户说能复现。
当天有几名用户说 github.com 主站正常；3月27日 早上，有多人说主站也被劫持，也有人说主站正常。[^656367]

3月27日 上午，多地用户说 github.io 恢复了。也有用户说，深圳阿里云上 github.io 和 github.com 仍被劫持；
济南联通、浙江移动和江苏移动的用户说，恢复后又不行了，没有说明是哪个域名。
11 时到 12 时，又有四川移动和福建电信的用户说恢复了，其中福建电信的用户写明 github.io 和 github.com 都已恢复。[^656367]

## 被封锁

2020年7月 月底，有人发现 `*.github.io` 域名无法连接，因为大量大陆 DNS 以及抢答机制将其解析到了 `127.0.0.1` 。[^694440][^696315] 该封锁的持续时间未知。

7月30日，V2EX 用户「jdhao」说，自己搭在 GitHub Pages 的博客用手机流量打不开，挂代理才能访问，用 nslookup 查到的地址是 `127.0.0.1`。
7月31日 有人说，前两天就开始时好时坏；8月1日 有人说，前两天下午向 8.8.8.8 查询，也得到 `127.0.0.1`，只能改 hosts 访问自己的网站。
加密 DNS（DoH）的结果也不同：7月30日 有人用了，暂时没有发现污染；8月1日 有人说，用了也打不开。
有两名用户说，自定义域名用了 Cloudflare 的 CDN 后，似乎能正常访问；也有人说，在香港同样无法访问。[^694440]

8月7日，V2EX 用户「chenz197」在广州打不开 github.io 之类的网址。回帖里各地的情况不一：[^696315]

+   福建电信的 DNS（218.85.152.99）返回 `127.0.0.1`，换用 114.114.114.114 能得到可用的 IP。
+   浙江移动、上海电信、湖南电信各有用户说可以打开。同在广州，有人能打开，也有人打不开。
+   北京移动有用户说，自己的 `*.github.io` 博客能正常访问，github.io 却一直打不开。
+   有人说从海外也打不开，也有人说海外正常。
+   深圳有用户说，前几天有 DNS 污染，8月5日 发现已经恢复。
+   有用户看到江苏省反通讯网络诈骗中心的拦截页，称「该网站已被江苏省反通讯网络诈骗中心判定为涉诈网站，请停止访问。」
+   有用户说，自己的博客 102no.com 好像也有一些运营商无法打开，同样被解析到 `127.0.0.1`，深圳联通不能打开，移动和电信可以。

8月7日，有用户说「挂了有最少半个月了」。8月8日，有用户说「我这边已经两周多都这样了，开始是提示证书不行，现在是禁止访问」。
8月19日 和 8月23日，有用户说把 DNS 改成 114.114.114.114 就能访问。9月1日，又有用户说打不开了。
9月11日，有广州用户 ping github.io 得到 `127.0.0.1`，修改 DNS 后就可以访问。10月22日，有人说用 HTTPS 可以访问。
11月10日，还有人建议把 DNS 改成 114.114.114.114。[^696315]

GreatFire 从 2014 年开始检测 `https://github.io`，最早在 8月31日 记录到干扰。截至 2026年12月7日，最近 90 天有结论的 8 次检测里，2 次受到干扰。
整个域名下，GreatFire 检测过 1201 个 github.io 的网址，其中 149 个被封锁，808 个受到干扰，136 个可以访问，其余没有结论。[^gf]

[^pages]: *[What is GitHub Pages?](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)*, GitHub Docs.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260310023438/https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)）

[^18176]: 蓝点网, 《[国内部分地区网络出现中间人攻击：GitHub、京东等被劫持](https://www.secrss.com/articles/18176)》, 安全内参, 2020-03-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20200327025231/https://www.secrss.com/articles/18176)）

[^656367]: WoodenRobot, 《[Github pages 的 HTTPS 是不是出问题了？](https://www.v2ex.com/t/656367)》, V2EX, 2020-03-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210227062100/https://www.v2ex.com/t/656367)）附言：存档只有 332 条回复的最后一页，其余用 V2EX 的公开接口读取。

[^694440]: jdhao, 《[github pages 被封了嘛，登不上去了😳](https://www.v2ex.com/t/694440 "需登录 V2EX 查看"){.login-required}》, V2EX, 2020-07-30.（参照 2022-05-18, [Telegram 转存](https://t.me/ggame_archive/246)）附言：此链接需登录，否则会被重定向到 V2EX 的首页，该帖子的状态应该是「[秘密屏蔽](../../censorship/秘密屏蔽.md)」。2026-12-30 用 V2EX 的公开接口读到了正文和回复。

[^696315]: chenz197, 《[github.io 之类的都打不开了 大家也是这样吗](https://www.v2ex.com/t/696315)》, V2EX, 2020-08-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220513012914/https://www.v2ex.com/t/696315)）附言：存档只有 103 条回复的第一页，其余用 V2EX 的公开接口读取。

[^gf]: *[Is https://github.io blocked in mainland China?](https://en.greatfire.org/https/github.io)*, GreatFire, 2026-12-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230093232/https://en.greatfire.org/https/github.io)）
