---
title: GoDaddy
description: "GoDaddy 是域名注册及网站托管上市公司。条目记录 2010 年 5 月其主机遭封锁（山东网通用户改 DNS 后可访问）及 2011 年 7 月西安电信 DNS 屏蔽 GoDaddy 解析服务器的事件。"
published: true
date: "2020-10-07T04:03:33"
特殊标签标记: #无标签
editor: markdown
dateCreated: "2020-10-07T04:03:33"
icon: simple/godaddy
---

## 2010年5月 GoDaddy 主机遭封锁

> 今天上午博客突然不能访问，看了下主机没问题，也能ping通，不过服务器上的几个网站都不能访问。习惯性的打开VPN，发现又能访问了，访问了下朋友使用godaddy主机做的网站，发现也都不能访问，断定，godaddy主机上所有的网站和谐，只是不知是短期还是长期封锁~！
>
> 这次使用的是山东网通ＡＤＳＬ，不知道别的地区能不能访问，改ＤＮＳ后，网站立刻可能访问。[^360]

[^360]: [godaddy主机遭封锁 启光微博](https://web.archive.org/web/20201007024357/https://www.iewb.net/blog/wb/360.htm)

## 2011年7月 GoDaddy DNS 被封锁

> 域名解析的白名单时代终于要到来了，中国部分DNS服务商屏蔽海外DNS服务器地址，导致该DNS服务器解析的所有域名都无法访问。
>
> 经过网友验证，西安电信的DNS服务器218.30.19.40可能已经将Godaddy的DNS屏蔽了，使用Godaddy DNS的网站将无法从西安访问，包括我的博客在内。
>
> 关于部分国内服务商屏蔽Godaddy的域名解析服务器，我这里确认被封的有 67、68、77、78 号，如果你的域名使用这几个DNS地址，则需要修改为其他的DNS地址，否则将无法访问。
>
> 各地用户验证方法：
>
> 1、点“开始”-“运行”-输入CMD，再输入 ipconfig /all  ，在下“DNS SERVER”里找到你使用的DNS服务器地址。
>
> 2、再输入 nslookup www.williamlong.info 你的DNS服务器IP ，来查看是否能解析。
>
> 3、再输入 nslookup www.williamlong.info 8.8.8.8 使用Google的DNS服务器验证。[^849]

[^849]: [DNS白名单时代到来-月光微博客](https://web.archive.org/web/20150904024502/http://www.williamlong.info/blog/archives/849.html)
