# 图片、视频等媒体

维护者 Lia 压缩、上传媒体的办法，其他人不用照做。在条目里怎么写见 [图片和媒体](../docs/mkdocs/图片和媒体.md)。

条目用到的图片、视频、PDF 不进仓库，放在 Cloudflare R2，地址是 `https://media.gledos.science/ggame/<路径>`，路径按条目所在的 `docs/` 目录取。工作目录是主签出同级的 `ggame-media/`（说明见那里的 README.md），rclone remote 为 `r2-gledos:media`。

1.  原图留在 `ggame-media/sources/ggame/<路径>/`，供上传的文件放进 `ggame-media/files/ggame/<路径>/`。分批协作时先在本机交接目录留存原图、转码结果和清单，预览后由协调者统一处理。
2.  图片转 JPEG XL：`./jxl_pick.py 源目录 files/ggame/<路径> --prefix ggame/<路径>/ --manifest manifest.csv`。正文截图选达到[画质要求](../docs/mkdocs/图片和媒体.md#信息框图片)的最小文件；SVG、AVIF、有损 WebP 原样保留。要不要缩小分辨率由 Lia 手动决定。信息框图片按同一节的标准单独处理。
3.  视频转 AV1 + Opus 的 WebM：`./av1_pick.py files/ggame/<路径> --base files/ggame --out files/ggame --prefix ggame/ --manifest manifest.csv`。脚本试几档 CRF，选 VMAF 不低于 93 里体积最小的；AV1 压不过原片时保留原片（码率本来就很低的旧视频常常这样）。
4.  经 Lia 授权发布媒体后，优先用工作目录里的脚本上传：`./upload.py files/ggame/<路径>`。默认不覆盖已有文件，并写入一年的缓存头；已发布的文件不要原名替换，改了就换个文件名。
5.  页面里直接写完整地址：图片 `![说明](https://media.gledos.science/ggame/…/图.jxl)`，视频 `![type:video](https://media.gledos.science/ggame/…/视频.webm)`。
6.  核对并同步 `ggame-media/manifest.csv` 到仓库的 `media/manifest.csv`，在 `media/image-sizes.csv` 登记图片宽高。检查差异，避免覆盖其它批次的记录。清单记着每个文件压缩前后的 SHA-256、大小、来源路径和压缩方案。

不支持 JPEG XL 或 AV1 的浏览器由 `docs/js/media-polyfill.js` 处理：它按需加载 jxl-rs-polyfill 和 ogv.js（放在 `media.gledos.science/lib/`，按版本号分目录）。要测试视频回退，在页面地址后加 `?polyfill=force`。

旧图床 Tebi 已经关闭。多数图片已从 Wayback Machine 找回。处理仍指向 `s3.tebi.io` 的旧链接时，先核对页面和媒体清单，找不到的原图再查 Lia 旧电脑的备份。
