---
title: 阿里巴巴
description: "阿里巴巴条目，记录 2024 年 6 月员工修改开源代码库 DataX 中默认参数日期，并附马云 2013 年访谈中提及邓小平「六四」引发《南华早报》撤稿及后续争议。"
published: true
date: "2025-04-22T23:26:44"
特殊标签标记: #无标签
editor: markdown
dateCreated: "2025-04-22T22:22:38"
---

## 简介

阿里巴巴是马云在 1999 年创立的互联网公司，刚开始做的是 B2B（企业对企业）网上贸易平台 Alibaba.com 。
之后在 2003年5月，投资建立了 B2C/C2C 的淘宝网。[^94918]

[^94918]: 《[阿里巴巴集团](https://zh.wikipedia.org/w/index.php?title=阿里巴巴集团&oldid=86194918)》, 维基百科，自由的百科全书. 2025-02-22. 参照: 2025-04-22. [Online].

## 修改代码默认参数

2024年6月8日，阿里巴巴的员工修改了其开源代码库 alibaba/DataX 的默认参数，部分变化如下：[^04711]

[^04711]: wenshao, [fix date info · alibaba/DataX@0204711](https://github.com/alibaba/DataX/commit/0204711a644e75cbd6e78b274561578e1bd8a096), GitHub, 2024-06-28. ([Internet Archive](https://web.archive.org/web/20240817110550/https://github.com/alibaba/DataX/commit/0204711a644e75cbd6e78b274561578e1bd8a096), 参照 2025-04-22).

```diff title="core/src/main/job/job.json"
    {
-       "value": 19890604,
+       "value": 19491001,
        "type": "long"
    },
    {
-       "value": "1989-06-04 00:00:00",
+       "value": "1949-10-01 00:00:00",
        "type": "date"
    },
```

原始的默认参数，早在七年前就存在，直到 2024年6月8日 才被移除。

附言：2013年7月 左右，马云最近在接受香港英文报纸《南华早报》的采访时表示，
他曾像中国前领导人邓小平一样为维护稳定做出残酷的决定，[^94631] 原始报导为：

[^94631]: 尚清, 《[民运人士要求马云就其“六四”言论道歉](https://www.bbc.com/zhongwen/simp/china/2013/07/130716_mayun_64)》, BBC News 中文, 2013-07-16. ([Internet Archive](https://web.archive.org/web/20250220094631/https://www.bbc.com/zhongwen/simp/china/2013/07/130716_mayun_64), 参照 2025-04-22).

> [!quote]+ 《马云访谈录：成功者只能走自己的路》摘录[^9204]
>
> 一家公司的 CEO，无论是阿里巴巴事件也好，无论是支付宝的拆分也好，你在这个当口上，好像邓小平在「六四」当中，
> 他作为国家最高的决策者，他要稳定，他必须要做这些残酷的决定。这不是一个完美的决定，但这是一个最正确的决定，
> 在当时是最正确的决定。任何时候，一个领导者是必须要做这样的决定。混日子，那谁都可以不做决定的，那这就不叫管理了。

[^9204]: 刘怡, 《[马云访谈录（一）成功者只能走自己的路](http://www.scmpchinese.com/sc/features/9204/ma-yun-fang-tan-lu-yi-cheng-gong-zhe-zhi-neng-zou-zi-ji-de-lu){: .deadlink }<sup>[失效链接]</sup>》, 香港南华早报, 2013-07-13. ([Internet Archive](https://web.archive.org/web/20130726211716/http://www.scmpchinese.com/sc/features/9204/ma-yun-fang-tan-lu-yi-cheng-gong-zhe-zhi-neng-zou-zi-ji-de-lu), 参照 2025-04-22).

之后引发热议，[^94631] 南华早报撤下了原报导，随后刊登的修正版本移除了这段内容。[^74110]
随后马云和阿里巴巴发表声明，表示《南华早报》的报道不正当引述了采访时说的话，于是将录音交给《华尔街日报》，
发布了另一个版本：

[^74110]: 郑汉良, 《[报道马云支持镇压六四南早记者道歉后辞职](https://www.rfi.fr/cn/中国/20130720-报道马云支持镇压六四南早记者道歉后辞职)》, RFI - 法国国际广播电台, 2013-07-20. ([Internet Archive](https://web.archive.org/web/20230202074110/https://www.rfi.fr/cn/中国/20130720-报道马云支持镇压六四南早记者道歉后辞职), 参照 2025-04-22).

> [!quote]+ 《华尔街日报》的版本[^41510]
>
> 一家公司的 CEO，无论是阿里巴巴事件也好，无论是支付宝的拆分也好，你在这个当口上──好像邓小平在「六四」当中，
> 他作为国家最高的决策者，他要稳定，他必须要做这些残酷的选择──我上次讲的，这不是一个完美的决定，但这是一个最正确的决定，
> 在当时是最正确的决定。因为你不做这个决定麻烦就大了。任何时候，一个领导者是必须要做这样的决定。混日子，
> 那谁都可以不做决定的，那这就不叫管理了。

[^41510]: 《[马云究竟说了什么](http://cn.wsj.com/gb/20130722/BOG141510.asp){: .deadlink }<sup>[失效链接]</sup>》, 华尔街日报, 2013-07-22. ([Internet Archive](https://web.archive.org/web/20130722152213/http://cn.wsj.com/gb/20130722/BOG141510.asp), 参照 2025-04-22).
