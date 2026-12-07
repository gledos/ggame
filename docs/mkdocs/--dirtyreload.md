---
title: --dirtyreload
description: "MkDocs 在页面超过五百个后生成耗时达二十秒，使用 `--dirtyreload` 参数可加速调试时的增量生成，避免每次全量构建。"
published: true
date: "2021-11-04T16:44:58"
tags:
- 参数
editor: markdown
dateCreated: "2021-11-04T16:44:58"
---

## 加速生成

使用 `--dirtyreload` 这个参数可以加速生成，因为现在我这里已经有超过 500 个 markdown 页面，所以生成时间达到了 20 秒，调试起来根本就不是实时的，所以需要使用这个参数。

```shell
mkdocs serve --dirtyreload
```
