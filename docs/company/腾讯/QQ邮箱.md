---
page_assets: [watermark]
title: "QQ邮箱"
description: "腾讯的电子邮箱服务。条目记录 2021 年公民实验室测出 173 组会使来信被拦截的关键词，以及 2023 年网页登录窗口被发现藏有近乎透明、用来追踪用户的文字水印。"
date: "2026-12-31T14:18:49"
banner:
  scene: full-qq-mail
tags:
- 水印
dateCreated: "2023-04-28T23:50:54"
---

## 简介

> [!summary inline end]+ QQ邮箱
>
> ![QQ邮箱的图标，橙黄绿渐变底上的白色信封](https://media.gledos.science/ggame/company/腾讯/QQ邮箱/logo.jxl){ id="fnref:logo" width="120" data-footnote="logo" }
> {: align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | QQ邮箱<br>QQ Mail |
> | --- | --- |
> | 类型 | 电子邮箱 |
> | 网址 | mail.qq.com |
> | 运营者 | 腾讯 |
> | 上线时间 | 2002 |
> | 状态 | 运营中 |
> | GFW 状态 | [](https://en.greatfire.org/https/mail.qq.com "GreatFire，2026-12-30 查询"){.gfw-ok} not blocked |
>
> </div>

QQ邮箱是腾讯在 2002 年推出的电子邮箱服务，用 [QQ](QQ.md) 账号登录。2008年3月，它成为大陆使用人数最多的邮箱。[^wiki]

## 关键词审查来信

2021年8月，多伦多大学公民实验室的 Jeffrey Knockel 和 Lotus Ruan 发表论文，介绍了他们对 QQ 邮箱自动审查的测试。[^74560]
QQ 邮箱的服务器收信时会返回状态码，来信因内容被拦截时，返回的是「550 Mail content denied」。所以不用注册账号，给一个不存在的 QQ 邮箱寄信，就能测出内容会不会被拦截。[^s2021]

他们测出 173 组会触发拦截的关键词。[^s2021] 有的只有一个词或一句话，例如「平反六四」；有的要几个词同时出现，例如「开放报禁」加「新闻自由」，「婊子」加「马化腾」。[^qmail]
这些关键词大多与新疆、中国共产党和国家领导人有关，没有涉及赌博、色情和恶意软件这些同样常在大陆被审查的内容。[^s2021]

另有 43 组词能解除拦截。每组只对一部分关键词有效，在信里加上它们，原本会被拦截的信就能通过，其中包括「法輪功」这类本身就可能被审查的词。两名作者没有找到能完全解释这种现象的原因。[^s2021]
收件人以前给寄件人写过信的，来信不会被审查。[^s2021]

## 微色差文字水印

> [!info]+ 相关主题
>
> 此章节被收录到了 [隐蔽的追踪水印主题](../../theme/隐蔽的追踪水印主题.md)。<span data-watermark="qq"></span>

2023年4月27日，Reddit 用户 u4GVY5NnpU3Q8Hw4zs19 发现，QQ 邮箱网页的登录窗口藏有微色差文字水印。发帖人用画图软件的油漆桶给截图填色，水印的部分没有被填上，因此露了出来。[^zy1dn]

用户 ButterscotchRoyal885 接着发现，这个页面会在控制台输出变量 `aegisUid`，它的值就是水印的内容。这名用户说，函数 `hiraishinNoJutsuShiki` 会用 JavaScript 动态创建水印所在的 HTML 元素，所以没法用 uBlock 这类插件写规则屏蔽。这个函数没有别的用处，理论上不执行它，页面里就不会有水印。[^zy1dn]
`hiraishinNoJutsuShiki` 这个函数名比较有意思。用户 bossxie1995 说，函数名可以读作「避雷針の術式」，还可以写成飞雷神，也就是漫画《火影忍者》里的忍术「飛雷神の術式」（Hiraishin No Jutsu-Shiki）。飞雷神在传送之前要先打标记，所以这个函数是用来打标记的。[^zy1dn]

当时，登录窗口里的部分代码如下，其中函数 `hiraishinNoJutsuShiki` 的代码，帖子里有截图：[^zy1dn][^xlogin]

```javascript
(function(){
    if(!window.Aegis){
        return
    }
    function setCookie(name,value,domain,path,hour){if(hour){var expire = new Date();expire.setTime(expire.getTime() + 3600000 * hour);}document.cookie = name + "=" + value + "; " + (hour?("expires=" + expire.toGMTString() + "; "):"") + (path?("path=" + path + "; "):"path=/; ") + (domain?("domain=" + domain + ";"):("domain=qq.com;"));return true;};
    function getCookie(n){var r = new RegExp("(?:^|;+|\\s+)" + n + "=([^;]*)"),m = document.cookie.match(r);return (!m?"":m[1]);}
    function getJSVersion(){
        //https://pre.cdn-go.cn/qq-web/any.ptlogin2.qq.com/33d4907a
        var frags = "https://qq-web-legacy.cdn-go.cn/any.ptlogin2.qq.com/e0d90e77".split('/');
        return frags[frags.length-1] || 'unknown'
    }

    function getUUid(){
        var clientip = getCookie("pt_clientip");
        var serverip = getCookie("pt_serverip");
        if(clientip && serverip){
            return serverip+'-'+clientip+"-"+ Math.floor(Math.random()*10000)
        }else{
            return new Date().getTime() + '-' + Math.floor(Math.random()*10000)
        }
    }

    function hiraishinNoJutsuShiki (seal){
        if(!seal){
            return;
        }
        var div = document.createElement('div');
        div.style.cssText='opacity: 0.005;user-select: none;position:absolute;left:0;top:0';
        div.innerText = seal;
        document.body && document.body.appendChild(div);
    }

    function isExcludeLog(log){
        if(!log||!log.level || !log.msg){
            return true
        }
        if(log.level==='32' && log.msg.indexOf('https://localhost.ptlogin2')>-1){ // 快速登录
            return true
        }
        if(log.level==='32' && log.msg.indexOf('https://localhost.sec')>-1){ //Q盾
            return true
        }
        if(log.level==='4' && (log.msg.indexOf('https://qq-web.cdn-go.cn/')===-1 && log.msg.indexOf('https://pre.cdn-go.cn/')===-1)){ //只上报自己的jserror
            return true
        }
        return false
    }
    var DEFAULT_UID='10000';
    var aegisUid=DEFAULT_UID;
    var LOGIN_UIN_COOKIE_KEY = 'ptui_loginuin';
    var UID_COOKIE_KEY = '__aegis_uid';
    var offlineLog = true;
    var AEGIS_REPORT_DELAY = 100; //delay 适当的时间，可以合并上报
    try{
        aegisUid = getCookie(UID_COOKIE_KEY) ||  getCookie(LOGIN_UIN_COOKIE_KEY) || getUUid();
    }catch(err){}

    if(aegisUid===DEFAULT_UID){
        // 没有生成uid，不用上报了，没意义
        return;
    }
    setCookie(UID_COOKIE_KEY, aegisUid, window.location.hostname,'/',48)

    if(!window.Promise){
        offlineLog = false
    }
    console.log('aegisUid:',aegisUid)

    if(location.href.indexOf('aegis=0')>-1){
        return
    }

    var aegisOptions ={
        id: 'RiaWqsnT3403yXTgVY',
        delay: AEGIS_REPORT_DELAY,
        uin: aegisUid,
        version : getJSVersion(),
        offlineLog: offlineLog,
        reportApiSpeed: true, // 接口测速
        reportAssetSpeed: true, // 静态资源测速
        beforeReport : function(log){
            if(isExcludeLog(log)){
                return false
            }
            return true
        }
    }

    console.log('aegisOptions:', aegisOptions)
    window.g_aegis = new Aegis(aegisOptions)
    window.g_aegisUid = aegisUid;
    if(window.addEventListener){
        window.addEventListener('load',function(){
            hiraishinNoJutsuShiki(aegisUid);
        })
    }else if(window.attachEvent){
        window.attachEvent('onload',function(){
            hiraishinNoJutsuShiki(aegisUid);
        })
    }
})();
```

文字的不透明度设为 0.005，近乎透明。文字内容优先取自 Cookie 里已有的编号，其次是 Cookie 里的 QQ 号，都没有时，用服务器 IP、客户端 IP 和随机数拼成，或者用时间和随机数拼成。编号在 Cookie 里保存 48 小时，也会交给腾讯的监控工具 Aegis 上报。[^xlogin]

后来，QQ 邮箱首页换用另一种 QQ 登录窗口，没有这种水印。[^qqcom] 原来的登录窗口还能打开，仍会写入一行近乎透明的文字，不过内容固定为「hiraishinNoJutsuShiki」。编号仍会生成，存进 Cookie 并上报，只是不再写进水印。[^xlogin]

从上面的源码来看，水印的内容跟 Cookie 有关。Lia 推测，这是追踪用户的手段。但是这种水印一般放在用户发布内容的页面，例如文章和视频，放在登录窗口看不出明显作用。

有说法认为，这是在「打击覆盖二维码并盗号的恶意程序」。Lia 认为，手机摄像头几乎不可能分辨出这么淡的字，扫码登录理论上也只在手机本地识别二维码，不会上传拍到的图片。

## 相关内容

> [!abstract]+ 相关链接
>
> +   [QQ](QQ.md)
> +   [微信](微信.md)

[^logo]: 《[QQ邮箱](https://apps.apple.com/cn/app/id473225145)》, App Store.（参照 2026-12-30）

[^wiki]: 《[QQ邮箱](https://zh.wikipedia.org/wiki/QQ邮箱)》, 维基百科.（参照 2026-12-30）

[^74560]: Jeffrey Knockel、Lotus Ruan, *[Measuring QQMail's automated email censorship in China](https://dl.acm.org/doi/10.1145/3473604.3474560)*, ACM, 2021-08-23.（参照 2026-12-30）

[^s2021]: tango, *[Paper summary: Measuring QQMail's automated email censorship in China (FOCI 2021)](https://ntc.party/t/paper-summary-measuring-qqmails-automated-email-censorship-in-china-foci-2021/1451)*, NTC, 2021-11-11.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211119160352/https://ntc.party/t/paper-summary-measuring-qqmails-automated-email-censorship-in-china-foci-2021/1451)）附言：论文摘要，发布前经论文作者审阅。

[^qmail]: Citizen Lab, *[chat-censorship/qqmail](https://github.com/citizenlab/chat-censorship/tree/master/qqmail)*, GitHub.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220523131647/https://github.com/citizenlab/chat-censorship/tree/master/qqmail)）

[^zy1dn]: u4GVY5NnpU3Q8Hw4zs19, 《[QQ邮箱登录界面藏有忙水印](https://old.reddit.com/r/real_China_irl/comments/12zy1dn/qq邮箱登录界面藏有忙水印/)》, Reddit, 2023-04-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230428155537/https://old.reddit.com/r/real_China_irl/comments/12zy1dn/qq邮箱登录界面藏有忙水印/)）附言：解释函数名的评论 bossxie1995 另有[单独的存档](https://archive.ph/tAOFT "https://www.reddit.com/r/real_China_irl/comments/12zy1dn/comment/jhux8a5/?context=3")。

[^xlogin]: 《[QQ登录](https://xui.ptlogin2.qq.com/cgi-bin/xlogin)》, 腾讯.（参照 2026-12-30）附言：正文的代码录于 2023-04-28，除了帖子截图里的函数，其余部分当时没有记下网址，按函数名和变量名对应到这个页面。现在的代码已经不同。

[^qqcom]: 《[QQ邮箱](https://mail.qq.com/)》, 腾讯.（参照 2026-12-30）附言：在登录页和它嵌入的 QQ 登录窗口（graph.qq.com）里检查元素，都没有找到近乎透明的文字。
