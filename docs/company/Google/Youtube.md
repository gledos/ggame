---
title: Youtube
description: "2021年11月11日，YouTube官方公布新政策，停止公开显示倒赞（dislike）数量，改为仅创作者本人可查看。部分视频在别的网站内嵌播放时，会显示「此视频不能观看」。"
date: "2026-12-24T17:38:09"
dateCreated: "2021-11-11T15:09:44"
icon: material/youtube
banner:
  scene: full-youtube
---

## 关闭倒赞公示

2021年11月11日，Youtube 官方公布了一个新政策，将停止倒赞公示，仅创作者可查看。[^au2doy][^u2ydc]

[^au2doy]: [An update to dislikes on YouTube](https://web.archive.org/web/20211111025940/https://blog.youtube/news-and-events/update-to-youtube/)

[^u2ydc]: [Update to YouTube Dislike Counts - YouTube Community](https://web.archive.org/web/20211110211750/https://support.google.com/youtube/thread/134791097/update-to-youtube-dislike-counts)

## 内嵌播放限制

YouTube 视频可以嵌入到别的网站播放，但有些视频会在内嵌播放器里显示「此视频不能观看」，只能点「在 YouTube 上观看」。

上传者可以在视频设置里取消勾选「允许嵌入」。[^71780] 使用 YouTube 工作室内容管理器的合作伙伴，还可以按域名设置，
只允许或只禁止在某些网站嵌入。这些规则适用于他们自己的视频，也适用于其他用户上传、被他们主张版权的视频。[^01625]

播放器会用错误码说明原因：

+   101 和 150：视频所有者不允许在内嵌播放器里播放，两个错误码意思相同。[^rence]
+   153：请求里没有 HTTP Referer（来源网页的地址）或同类的身份标识。[^rence] 这个错误码在 2025年7月9日 加入文档。[^story]

### 网页地址是 IP 时的实测

2026年12月24日，本站用 Chrome 测试了三个视频，播放器的地址是 `youtube-nocookie.com`。其中两个能不能播，会随网页的地址而变：

| 网页的地址 | 视频 [Um6BRCPvNDA](https://www.youtube.com/watch?v=Um6BRCPvNDA) 和 [Y8BoMJJ5AK4](https://www.youtube.com/watch?v=Y8BoMJJ5AK4) | 视频 [_p23My5zLu8](https://www.youtube.com/watch?v=_p23My5zLu8) |
| --- | --- | --- |
| 域名：`localhost`、`ggame.gledos.science`、`example.com` | 能播 | 能播 |
| IP 地址：`127.0.0.1`、`192.168.1.20`、`203.0.113.9` | 显示「此视频不能观看」，错误码 150 | 能播 |

从公开信息看不出三个视频的差别：它们的 oEmbed 接口（供别的网站取得嵌入代码）都正常返回，视频信息也都标为可以嵌入。
上面引用的 YouTube 文档没有提到 IP 地址，原因未知。

大陆不能直接访问 YouTube，`youtube-nocookie.com` 也被封锁，所以内嵌播放器同样打不开，[^eckie] 详见 [GFW](/censorship/技术/GFW.md) 条目。

[^71780]: YouTube Help, *[Embed videos & playlists](https://support.google.com/youtube/answer/171780?hl=en)*, support.google.com.（参照 2026-12-24, [Internet Archive](https://web.archive.org/web/20261224093448/https://support.google.com/youtube/answer/171780?hl=en)）

[^01625]: YouTube Help, *[Restrict embedding](https://support.google.com/youtube/answer/6301625?hl=en)*, support.google.com.（参照 2026-12-24, [Internet Archive](https://web.archive.org/web/20261224093407/https://support.google.com/youtube/answer/6301625?hl=en)）

[^rence]: *[YouTube Player API Reference for iframe Embeds | YouTube IFrame Player API](https://developers.google.com/youtube/iframe_api_reference)*, Google for Developers.（参照 2026-12-24, [Internet Archive](https://web.archive.org/web/20261224093529/https://developers.google.com/youtube/iframe_api_reference)）

[^story]: *[YouTube Player API Reference for iframe Embeds - Revision History | YouTube IFrame Player API](https://developers.google.com/youtube/iframe_api_revision_history)*, Google for Developers.（参照 2026-12-24, [Internet Archive](https://web.archive.org/web/20261224093721/https://developers.google.com/youtube/iframe_api_revision_history)）

[^eckie]: *[Is https://www.youtube-nocookie.com blocked in mainland China?](https://en.greatfire.org/https/www.youtube-nocookie.com)*, GreatFire.（参照 2026-12-24）
