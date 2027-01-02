---
title: Internet Archive
description: "非营利数字图书馆 Internet Archive 在大陆被封锁。网站所有者可申请把页面从 Wayback Machine 排除，它移除过 Kiwi Farms 的存档和 BBC 纪录片链接，也被多国屏蔽过。"
date: "2027-01-02T14:00:00"
search_aliases: [互联网档案馆, 网页时光机, Wayback Machine, archive.org]
tags:
- gfw
dateCreated: "2027-01-02T14:00:00"
---

## 简介

> [!summary inline end]+ Internet Archive
>
> ![Internet Archive 标志](https://media.gledos.science/ggame/website/Internet_Archive/logo.svg#only-light){ width="120" data-footnote="logo" }
> ![Internet Archive 标志](https://media.gledos.science/ggame/website/Internet_Archive/logo-white.svg#only-dark){ width="120" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | Internet Archive<br>互联网档案馆 |
> | --- | --- |
> | 类型 | 数字图书馆、网页存档 |
> | 网址 | [archive.org](https://archive.org/) |
> | 运营者 | Internet Archive（美国非营利组织） |
> | 上线时间 | 1996-05 |
> | 状态 | 运营中 |
> | GFW 状态 | [](https://en.greatfire.org/https/archive.org "GreatFire，2027-01-02 查询"){.gfw-blocked} blocked |
>
> </div>

Internet Archive 是美国的非营利数字图书馆，Brewster Kahle 在 1996年5月 创办。[^wiki]
它的网页存档服务叫 Wayback Machine，可以查看网页在过去某一时间的样子。[^chine]

## 在大陆被封锁

GreatFire 记录到大陆对 `http://web.archive.org` 的干扰最早在 2012年4月14日，对 `https://archive.org` 的干扰最早在 2013年8月3日。[^chiveo][^chive]
到 2026年12月27日 的测试，`https://archive.org` 仍被封锁。[^chive]

## 网站所有者可以申请排除

网页被 Wayback Machine 存下以后，网站所有者可以申请把它从公开存档中排除。[^chine]
Internet Archive 的帮助页要求申请者写明网址、希望排除的时间段，以及自己控制这个网站或账号的时间段（如适用），发邮件到 info@archive.org。[^chine]
另一篇帮助文章给的办法是填写[排除申请表](https://archive.org/forms/wayback-machine-exclusion)。[^veorg]
收到申请后由工作人员审核，帮助页称「We do not make any guarantees beforehand about the outcome of a request.」（事先不对申请结果作任何保证）。[^chine]

### robots.txt

网站用 `robots.txt` 文件告诉抓取程序哪些内容不要抓。Wayback Machine 过去连已经存下的页面也按这个文件处理：网站停业后域名变成停放页，停放页的 `robots.txt` 屏蔽整个域名，Wayback Machine 上也就看不到这个域名过去的页面。[^hives]
2017年4月，Internet Archive 博客刊出 Mark Graham 的文章称，几个月前起已不再按美国政府和军方网站的 `robots.txt` 处理（这些网站的移除请求仍然受理），打算扩大这一做法。[^hives]
帮助页现在仍称，一些网站看不到，可能是因为 `robots.txt`，也可能是网站所有者直接要求。[^chine]

## 移除过的内容

### Kiwi Farms

2022年9月，Internet Archive 不再提供论坛 [Kiwi Farms](Kiwi%20Farms.md) 的存档，此前 Twitch 主播 Clara Sorrenti 发起了抵制这个论坛的行动。[^moval]
当时在 Wayback Machine 查询会提示「this URL has been excluded from the Wayback Machine」（本网址已从 Wayback Machine 排除）。[^moval]
Internet Archive 没有回应 The Verge 是否主动排除了它。The Verge 称，除了所有者申请排除和版权原因，页面很少从 Wayback Machine 上移除。论坛管理员 Joshua Moon 批评这次移除，暗示不是论坛一方提出的。[^moval]

### BBC 纪录片

2023年1月，印度政府下令在 YouTube 和 Twitter 屏蔽 BBC 纪录片 *India: The Modi Question* 第一集。[^16654]
第一集在 Internet Archive 上一份广为流传的上传后来被撤下。[^25460]
1月27日，Internet Archive 称是应 BBC 的 DMCA 删除通知移除了链接。[^emoval]

### 版权诉讼

2020 年，Hachette、企鹅兰登书屋、Wiley 和 HarperCollins 4 家出版社就电子书出借起诉 Internet Archive。[^nding]
2024年6月，Internet Archive 称出版社已让超过 50 万本书从它的出借图书馆下架。[^sread]
2024年9月4日，美国联邦上诉法院判出版社胜诉。[^nding]

### 鸿茅药酒官网

2026年12月30日，网友发现 [鸿茅药酒](../company/鸿茅药酒.md) 官网被黑客攻击，打开后是一封悼念 [谭秦东](../people/谭秦东.md) 的公开信。[^35620]
2027年1月1日，有网友发现这些页面的存档看不到了，访问 12 月的存档会跳转到 8 月时的页面。[^71555]
消失的是黑客事件后的存档，2026年8月11日 及更早的还在，应是网站所有者申请删除的。[^search]

## 政府的要求和封锁

2019年4月，Internet Archive 称过去一周收到法国互联网举报部门的一批邮件通知，超过 550 个 archive.org 网址被错报为「terrorist propaganda」（恐怖主义宣传），其中有收录数百万条目的分类页面。[^ntent]
当时欧洲议会正要表决一项立法，要求托管用户内容的网站在一小时内移除被举报的恐怖主义内容。[^ntent]

一些国家屏蔽过整个网站：

+   俄罗斯：2015 年，整个 archive.org 遭屏蔽，据 Meduza 报道，监管机构 Roskomnadzor 不满 Wayback Machine 存有叙利亚伊斯兰主义视频的链接。[^29986]
+   印度：2017年8月，马德拉斯高等法院为打击盗版，下令网络服务商屏蔽 2650 个网站，Internet Archive 在内。[^75528]
+   印度尼西亚：2025年5月27日，通信与数字部通知 Internet Archive 已屏蔽它，理由涉及版权和赌博、色情等内容；Internet Archive 删除赌博、色情等「harmful content」（有害内容）后，5月29日 恢复访问。[^tremoval]
+   伊拉克：2026年10月4日，通信部长称与国家安全局协调，下令解除对它的屏蔽。[^e1362]

## 网站限制它抓取

2025年8月，Reddit 称发现有 AI 公司从 Wayback Machine 抓取 Reddit 的数据，开始限制 Internet Archive，只让它存首页，帖子、评论和个人资料页都不能再存。[^limit]
2026年1月，Nieman Lab 报道，《卫报》方面称已采取措施，把文章页排除出 Wayback Machine 的网址查询和接口；《纽约时报》直接拦截它的抓取程序，《金融时报》也拦截抓取付费内容的程序，包括它的。[^cerns]
《纽约时报》称，Wayback Machine 让包括 AI 公司在内的人不经授权就能读到时报的内容。[^cerns]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [鸿茅药酒](../company/鸿茅药酒.md)
> +   [Kiwi Farms](Kiwi%20Farms.md)

[^logo]: *[File:Internet Archive logo and wordmark.svg](https://commons.wikimedia.org/wiki/File:Internet_Archive_logo_and_wordmark.svg)*, Wikimedia Commons.（参照 2027-01-02）附言：深色版将黑色改为白色。

[^wiki]: *[Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive)*, Wikipedia.（参照 2027-01-02）

[^chine]: *[Using the Wayback Machine](https://help.archive.org/help/using-the-wayback-machine/)*, Internet Archive Help Center.（参照 2027-01-02, [Telegram 转存](https://t.me/ggame_archive/382)）

[^chiveo]: *[Is http://web.archive.org blocked in mainland China?](https://en.greatfire.org/web.archive.org)*, GreatFire, 2026-11-07.（参照 2027-01-02）

[^chive]: *[Is https://archive.org blocked in mainland China?](https://en.greatfire.org/https/archive.org)*, GreatFire, 2026-12-27.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20270102051634/https://en.greatfire.org/https/archive.org)）

[^veorg]: *[How do I request to remove something from archive.org?](https://help.archive.org/help/how-do-i-request-to-remove-something-from-archive-org/)*, Internet Archive Help Center.（参照 2027-01-02, [Telegram 转存](https://t.me/ggame_archive/384)）

[^hives]: Mark Graham, *[Robots.txt meant for search engines don’t work well for web archives](https://blog.archive.org/2017/04/17/robots-txt-meant-for-search-engines-dont-work-well-for-web-archives/)*, Internet Archive Blogs - Updates from the Internet Archive, 2017-04-17.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20170417131508/http://blog.archive.org/2017/04/17/robots-txt-meant-for-search-engines-dont-work-well-for-web-archives/)）

[^moval]: Adi Robertson, *[Kiwi Farms has been scrubbed from the Internet Archive](https://www.theverge.com/2022/9/7/23341051/kiwi-farms-internet-archive-backup-removal)*, The Verge, 2022-09-07.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20260731001253/https://www.theverge.com/2022/9/7/23341051/kiwi-farms-internet-archive-backup-removal)）

[^16654]: Devesh K. Pandey, *[I&B Ministry blocks BBC documentary critical of PM Modi; Opposition slams ‘censorship’](https://www.thehindu.com/news/national/ib-ministry-orders-blocking-of-bbc-documentary-india-the-modi-question-critical-of-pm-modi-on-youtube-twitter/article66416654.ece)*, The Hindu, 2023-01-21.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20270102053809/https://www.thehindu.com/news/national/ib-ministry-orders-blocking-of-bbc-documentary-india-the-modi-question-critical-of-pm-modi-on-youtube-twitter/article66416654.ece)）

[^25460]: Aroon Deep, *[Internet Archive takes down upload of BBC’s Modi documentary](https://www.thehindu.com/sci-tech/technology/internet-archive-takes-down-upload-of-bbcs-modi-documentary/article66425460.ece)*, The Hindu, 2023-01-23.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20270102053740/https://www.thehindu.com/sci-tech/technology/internet-archive-takes-down-upload-of-bbcs-modi-documentary/article66425460.ece)）

[^emoval]: Chris Butler, *[BBC Modi Documentary Removal](https://blog.archive.org/2023/01/27/bbc-modi-documentary-removal/)*, Internet Archive Blogs - Updates from the Internet Archive, 2023-01-27.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20230127235856/https://blog.archive.org/2023/01/27/bbc-modi-documentary-removal/)）

[^nding]: Emma Roth, *[The Internet Archive just lost its appeal over ebook lending](https://www.theverge.com/2024/9/4/24235958/internet-archive-loses-appeal-ebook-lending)*, The Verge, 2024-09-04.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20270102053718/https://www.theverge.com/2024/9/4/24235958/internet-archive-loses-appeal-ebook-lending)）

[^sread]: Chris Freeland, *[Let Readers Read](https://blog.archive.org/2024/06/17/let-readers-read/)*, Internet Archive Blogs - Updates from the Internet Archive, 2024-06-17.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20240617163121/https://blog.archive.org/2024/06/17/let-readers-read/)）

[^35620]: 李老师不是你老师, 「[鸿茅药酒官网被黑：关了他97天，没给一个说法；他赔上一条命，你们连一句节哀都嫌多。 12月30日，网友发现鸿茅药业官方……](https://x.com/whyyoutouzhele/status/2138148073519935620)」, X, 2026-12-30.（参照 2027-01-02, [Telegram 转存](https://t.me/ggame_archive/333)）

[^71555]: 墙国蛙哈哈🐸, 「[2027年1月1日，美国互联网档案馆运营的网页时光机 @waybackmachine 服务删除了鸿茅药酒网站被黑客入侵后……](https://x.com/GFWfrog/status/2138942364232171555)」, X, 2027-01-01.（参照 2027-01-02, [Telegram 转存](https://t.me/ggame_archive/342)）

[^search]: 在 [Internet Archive](https://web.archive.org/web/*/hongmaoshiye.com) 查询 hongmaoshiye.com 的快照。（参照 2027-01-02）

[^ntent]: Chris Butler, *[Official EU Agencies Falsely Report More Than 550 Archive.org URLs as Terrorist Content](https://blog.archive.org/2019/04/10/official-eu-agencies-falsely-report-more-than-550-archive-org-urls-as-terrorist-content/)*, Internet Archive Blogs - Updates from the Internet Archive, 2019-04-10.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20260610161218/https://blog.archive.org/2019/04/10/official-eu-agencies-falsely-report-more-than-550-archive-org-urls-as-terrorist-content/)）

[^29986]: Richard Chirgwin, *[There's no Wayback in Russia: Putin blocks Archive.org](https://www.theregister.com/offbeat/2015/09/02/theres-no-wayback-in-russia-putin-blocks-archiveorg/729986)*, The Register, 2015-09-02.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20270102053420/https://www.theregister.com/offbeat/2015/09/02/theres-no-wayback-in-russia-putin-blocks-archiveorg/729986)）

[^75528]: Leo Kelion, *['Bollywood blocks the Internet Archive'](https://www.bbc.com/news/technology-40875528)*, BBC News, 2017-08-09.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20170809153422/http://www.bbc.com/news/technology-40875528)）

[^tremoval]: Dian Rahma Fika, *[Indonesia Lifts Block on Archive.org Following Compliance on 'Harmful Content' Removal](https://en.tempo.co/read/2012488/indonesia-lifts-block-on-archive-org-following-compliance-on-harmful-content-removal)*, Tempo, 2025-05-30.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20260116105833/https://en.tempo.co/read/2012488/indonesia-lifts-block-on-archive-org-following-compliance-on-harmful-content-removal)）

[^e1362]: *[Minister of Communications Directs Lifting the Ban on the Archive Research Website](https://moc.gov.iq/news/article-1362?lang=en)*, Ministry of Communications, 2026-10-04.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20261013220926/https://moc.gov.iq/news/article-1362?lang=en)）

[^limit]: Jay Peters, *[Reddit will block the Internet Archive](https://www.theverge.com/news/757538/reddit-internet-archive-wayback-machine-block-limit)*, The Verge, 2025-08-11.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20261221192053/https://www.theverge.com/news/757538/reddit-internet-archive-wayback-machine-block-limit)）

[^cerns]: Andrew Deck, Hanaa' Tameez, *[News publishers limit Internet Archive access due to AI scraping concerns](https://www.niemanlab.org/2026/01/news-publishers-limit-internet-archive-access-due-to-ai-scraping-concerns/)*, Nieman Journalism Lab, 2026-01-28.（参照 2027-01-02, [Internet Archive](https://web.archive.org/web/20260201213831/https://www.niemanlab.org/2026/01/news-publishers-limit-internet-archive-access-due-to-ai-scraping-concerns/)）
