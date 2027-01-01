---
title: MIUI
description: "MIUI 是小米基于 Android 的手机系统，2023 年起由澎湃OS 接替。收录 Bootloader 解锁限制、ROM 互刷限制、浏览器黑名单、相机敏感词、应用安装拦截、上传应用列表和论坛关停等记录。"
teaser: "浏览器有黑名单，相机有敏感词，还会拦截应用安装、上传应用列表。"
date: "2027-01-01T18:55:00"
search_aliases: [米柚, 澎湃OS, HyperOS, Xiaomi HyperOS]
banner:
  scene: full-miui
tags:
- operating-system
- dns
- 回审
dateCreated: "2021-06-27T18:56:29"
icon: simple/xiaomi
---

## 简介

> [!summary inline end]+ MIUI
>
> ![MIUI 标志](https://media.gledos.science/ggame/company/小米/MIUI/logo.svg#only-light){ width="200" data-footnote="logo" }
> ![MIUI 标志](https://media.gledos.science/ggame/company/小米/MIUI/logo-white.svg#only-dark){ width="200" data-footnote="logo" }
> {: id="fnref:logo" align=center }
>
> <div markdown=1 class="infobox">
>
> | 名称 | MIUI |
> | --- | --- |
> | 开发者 | [小米](index.md) |
> | 类型 | 手机操作系统 |
> | 首次发布 | 2010-08-16 |
> | 接替者 | 小米澎湃OS<br>Xiaomi HyperOS |
> | 官网 | [home.miui.com](https://home.miui.com/)[^ko797] |
>
> </div>

MIUI 是小米公司基于 Android 开发的手机系统，2010年8月16日 发布首个版本 0.8.16。[^wikien]
小米发布首款手机之前，MIUI 主要作为第三方安卓手机的定制 ROM 分发。
观察者网把正式推出的时间写成 2010年9月。[^11519]
到了 MIUI V3，小米才有了自己的、预装 MIUI 的手机。

2023年10月26日，小米发布澎湃OS（Xiaomi HyperOS），以逐步接替 MIUI。[^98090]
小米手机改用澎湃OS，大致相当于改名。
澎湃OS 相关的内容也收录在本页。

2026年3月24日，最后两款预装 MIUI 并仍在接收更新的手机 Redmi A2 和 Redmi A2+ 终止软件支持。[^11519]

> [!note]+ MIUI 的几种版本[^ko797]
>
> +   **MIUI CN（大陆版）**：小米官方发布，国行手机预装。
> +   **MIUI Global（全球版）**：小米官方发布，非大陆地区售出的手机预装，另分俄罗斯、欧洲、印度、台湾等版本。
> +   **MIUI EU（欧洲版）**：不是小米官方发布，由小米欧洲经销商认可的民间团队（xiaomi.eu）在大陆版的基础上修改而来。
>     带有谷歌核心套件，没有小米全家桶和广告。
>
> 后文提到的「开发版」「China Developer ROM」都是指 MIUI 大陆版的开发版。

## 刷机限制

### Bootloader 锁

早期的小米手机没有 Bootloader 锁，可以直接刷机，不需要向小米官方申请解锁码。
Bootloader 是手机的引导程序。锁定之后不影响正常升级，但要刷入第三方 ROM 或退回旧版 MIUI，就得先解锁。[^185414]
锁定还会关闭已经开启的 Root，要重新开启得先解锁。[^201477]

2015年11月19日，MIUI 官方论坛宣布调整大陆开发版的 Root 权限：依照 Google 的相关政策，也为了帮助用户更安全地使用手机，小米3（WCDMA／CDMA 版）、小米4（TD／WCDMA 版）、小米Note、小米Note 顶配版和小米4c 默认关闭 Root，
其它机型也会逐步跟进，用户仍可以在「安全」的「权限」页面里手动开启。
公告的注意事项又写着，更新到 5.11.9 版之后，所有机型的 Root 都会自动关闭，要手动开启。[^185414]

2015年11月27日，红米Note 3 发售，一上市就带有 Bootloader 锁，[^201477] 在此之前，小米手机的首发版都没有这把锁。

2015年12月7日，IT之家报道，「向来开放权限的小米」给红米Note 3 加上了 Bootloader 锁，当时没有公开解锁方案的计划。
手机发布不到两周，第三方工具「Root精灵」就做到了一键获取 Root 权限。[^it028]
在此期间没有解锁方法，也没有官方的 Root 方法（安装开发版 ROM 除外），只能通过漏洞来获取 Root 权限。

2015年12月28日，MIUI 论坛发布解锁教程，用户要先申请解锁权限，再在电脑上用解锁工具操作。
教程后来有更新，2018年4月 的版本写着：解锁工具支持小米4c、小米Note 顶配版、红米Note 3、小米4S、小米5、小米Max，以及后续新出的小米、红米手机；申请「正常在3天之内」通过，小米4c 需要 5 天；手机要升级到 V8.1 以后才能绑定账号和设备；同一账号解锁两台设备的间隔要大于 30 天。[^3367802]
具体操作是：[^3367802]

1.  在电脑上打开解锁页面（www.miui.com/unlock/），登录小米账号，申请解锁权限。
2.  下载<ruby>小米解锁工具<rt>MiUnlock</rt></ruby>（miflash unlock）。
3.  把要解锁的手机升级到 MIUI V8.1，因为这个版本之后，开发者选项里才有「设备解锁状态」。
4.  电脑和手机同时登录获得解锁资格的账号，用 USB 把手机连接到电脑，再用解锁工具解锁。

解锁后的用户需要小心，不要无意中给手机锁上 Bootloader，因为有些情况下刷机会重新锁上 Bootloader，比如刷机工具 MiFlash 的默认脚本就是「Delete all and lock」。[^07238]

2015年12月30日，MIUI 英文论坛公布了锁定 Bootloader 的说明：

> [!quote]+ About Locking Bootloader for Mi Devices: Announcement & Explanation[^201477]
>
> Hi MIUIers,
>
> We've locked bootloader for Redmi Note 3 since its launching in order to protect user data safety. As we said before, we'll be making the same change for other Mi devices gradually. Now, the list will include Mi 4c and Mi Note Pro also.
>
> If you're not famaliar with the situation, please read the following explanation.
>
> Special Note: This situation only applies to MIUI China Developer ROM for now.
>
> 后略

公告表示，红米Note 3 上市之后就直接锁定了 Bootloader，之后新上市的手机也会逐渐锁定。

公告给出了两个理由：

1.  有用户从非官方渠道买到假手机，或是装有非官方 ROM、捆绑了软件的手机，[^201477] 这会给用户以及小米的声誉带来不良影响。
2.  手机丢失或被盗后，拿到手机的人很容易刷入新 ROM，机主几乎不可能找回手机。[^201477] 锁定 Bootloader 能阻碍犯人刷入 ROM 然后出售，相关机制类似于 iPhone。

公告称解锁过程非常简单，[^201477]
不过同一天发布的英文解锁教程后来注明，因为申请太多，提交后要等 10～12 天。当时只支持大陆开发版 6.1.12 或更新的版本，红米Note 3 高通版和小米5 则可以在国际稳定版上解锁；一个账号 30 天内只能解锁一台设备。[^202290]

2016年1月13日，开发版 6.1.14 发布，更新说明写着小米4c 和小米Note 顶配版升级后会锁定 Bootloader，「just like Redmi Note 3」，开启 Root 的方式也会改变。[^208492]
从日志来看，6.1.14 和 6.1.12 的 Bootloader 规则差不多。之前的开发版自带 Root，更新后这两款手机的 Root 权限默认关闭。
前述 Root 权限的公告后来也补充，这两款手机从 6.1.12 起就会锁定。[^185414]

2018年11月22日 之后绑定的手机，要联网使用满 15 天才能解锁。小米英国网站的常见问题称，为了防止批量刷机，部分用户要等 60 天。[^07238]

2019年11月，Android 开发者 mouyase 新买的小米 9 SE 无法解锁，提示「账号权限不足或者账号受限」。
客服先说等 7 天，后来改口：「咱们小米手机第一次解锁是要 15 天才可以解锁的呢，如果是上锁过第二次再解锁的话就是要等 30 天的呢」。
这名用户听说，老账号可以不等待直接解锁，有很多人租借老账号，所以小米封禁了所有 2019年10月 以前的老账号的权限，但没有自己测试过。
跟帖里也有老账号在 10 月以后仍能解锁，有的要等 7 天或 72 小时。
11月19日，这名用户再次点击解锁，成功了，不知道是反馈起了作用，还是之前时间不够。[^620487]

2021年8月，MIUI 把 Bootloader 解锁频率限制为一年两次。
知乎用户 玩蚂蚁的蜗牛 说，以前「买到手就能解锁」，后来先增加了 7 天的等待时间，「现在又变成一年两次」。[^56427]

2023年11月1日，有开发者发现所有小米机型都无法解锁，绑定账号或使用解锁工具时提示「系统升级维护中」或「验证失败」。
当时现有的解锁途径，是登录小米开发者账号。
这名开发者认为，「维护基本可以确定是要收紧 BootLoader 解锁了」，收紧后的条件有两种说法：小米员工说只允许注册认证的开发者申请，当时流传的则是只允许社区等级达标的用户解锁。[^m1540][^87964]

2023年11月8日，小米公布新规则，澎湃OS 只允许开发者和「发烧友」解锁。
发烧友要满足三个条件：[^m1554]

1.  社区账号达到 5 级；[^m1554]
2.  完成实名认证；[^m1554]
3.  通过《解锁资格答题测试》。[^m1554]

申请后还要人工审批，绑定后等待 72 小时，每个账号每年最多解锁的台数从 4 台减到 3 台，解锁权限到当年年底过期，2023 年内取得的则保留到 2024 年。
已经解锁的 MIUI 旧手机收不到澎湃OS 的更新推送。没有升级到澎湃OS 的 MIUI 手机仍按原来的规则执行。[^m1554]
新规则比之前的要求更苛刻。
V2EX 用户 mouyase 称，小米社区每天签到和做任务大约得到 5 点经验，从 0 级升到 5 级需要 1000 点；SekiBetu 说自己签到一次得到 37 点。[^89944]

2023年12月7日，mouyase 称答题改成了 6 分钟答 18 道多选题，满分才能通过，题库和选项还会变化。题库十分专业，其中两道题是：[^NbBwC]

> [!quote]+ 下列说法正确的有【多选题】
>
> +   [ ] Android 7 或更高版本的设备中，使用 JIT/AOT 混合编译模式
> +   [ ] Android 8 或更高版本的设备中，同一 APK 文件不可以安装到所有 Android 系统的设备上
> +   [ ] Android 8 或更高版本的设备中，用户必须授予权限，系统才能从应用商店以外的来源安装应用
> +   [ ] Android 8 或更高版本的设备中，APK 文件中包含运行所需全部资源，运行应用实际上是在运行 APK

> [!quote]+ 下列关于 JVM 垃圾回收机制的说法正确的有【多选题】
>
> +   [ ] Serial Collector 回收速度快
> +   [ ] G1 垃圾回收器将堆内存划分为多个大小不等的 Region
> +   [ ] Serial Collector 适合内存有限的情况
> +   [ ] Parallel Collector 效率高
> +   [ ] G1 垃圾回收器采用的是区域化、分布式的垃圾收集器
> +   [ ] Concurrent Mark Sweep Collector 在 Old 区回收暂停时间长

Lia 推测，大概只有专业的 Android 开发者，才有能力通过这些苛刻的题目。

发帖人认为「目前基本可以认为小米已经禁止 BL 解锁了」。
一周后 uriah 又说，小米不再公布成绩，最后还要人工审核。[^NbBwC]
2023年12月2日，Jaida Wu 整理了各期题目和解析，发布在 GitHub 的 [Xiaomi-BootLoader-Questionnaire](https://github.com/MlgmXyysd/Xiaomi-BootLoader-Questionnaire) 项目中。[^mlgxb]

2025 年，解锁条件继续收紧：

+   2025年1月，每个账号在权限有效期内能解锁的手机从 3 台减到 1 台，从答题到解锁都要用同一台设备，拿到资格后 14 天内要完成解锁。[^25352]
+   2025年2月6日，小米增加资格审查，内容包括账号注册是否满 180 天，近 180 天在小米社区有没有被警告、禁言、封号，有没有改过安全手机或邮箱，设备和 IP 属地有没有变动，「合理使用情况下」的变动不受影响。
    审查只告知通过或未通过。[^28978]
+   2025年4月，审查内容又增加了「是否有与 BootLoader 解锁相关的投诉」，以及有没有用脚本获取社区成长值。[^45200]
+   2025年8月，小米停用旧版的 Fastboot 解锁服务器，初代小米MIX、小米Max 系列和部分采用骁龙 600 系芯片的早期红米Note 无法再通过官方解锁。[^policies]
+   2025年12月 月底，小米社区悄悄撤下了大陆的解锁申请入口，没有发公告。[^policies]

前述题库项目称，答题场次不断删减，3 月到 5 月只安排了 6 场，每场 15 分钟。
项目作者还称，有取得解锁资格的账号被「无故封禁」，建议想解锁的人「谨慎购买出厂澎湃机型」。[^mlgxb]
2025年2月19日，小米应用软件部总监王乐在新浪微博上征集用户解锁的用途，并附上 DeepSeek 生成的一段文字，其中说「解锁 BL 是一把双刃剑」，建议普通用户「保留官方锁定状态，以保障安全性和稳定性」。[^32073]

### 添加防回滚机制

2018年7月，小米在 MIUI 10 Global Beta 8.7.5 里为红米Note 5 Pro 启用了 Android 的<ruby>防回滚保护<rt>anti-rollback protection</rt></ruby>。
安装这个版本后再降级，手机可能会变砖。
小米推送更新之后才发出公告，已经有用户在不知情时降级，手机变砖。[^10g875]
变砖后只能用<ruby>紧急下载模式<rt>EDL</rt></ruby>修复，但大多数用户没有权限，小米只向极少数账号开放这个模式。[^115904]

MIUI 团队称，这是为了「system stability」（系统稳定性）和「security of the device」（设备安全），并建议手机变砖的用户去小米服务中心。[^10g875]

### 限制大陆／全球 ROM 互刷

2018年9月12日，MIUI 国际论坛的管理员发出公告：

> [!quote]+ Important Announcement About Flashing Mi Phones Manufactured by China![^3831680]
>
> Dear Mi Fans,
>
> Here's something VERY important before you flash or update the ROM.
>
> 1.  Xiaomi Phones manufactured for Chinese market are not able to run MIUI Global ROM.
> 2.  Xiaomi Phones manufactured for Global markets are not able to run MIUI China ROM.
>
> We highly recommend you to buy Xiaomi Phones via official or authorized sales channels and double check the system infomation before flashing or updating.
>
> Thank you for understanding.
>
> **MIUI Team**

也就是说，为大陆市场制造的手机不能运行国际版 ROM，为其他市场制造的手机不能运行大陆版 ROM。
在此之前，国行版和国际版可以互刷。
据 XiaoMiTool 的开发者 franztesca 研究，小米专门增加了代码，阻止安装其他地区的 MIUI。IT之家列出了 21 款受影响的设备。[^86042]
国行手机强行刷入国际版后会变砖，卡在 Recovery 界面，提示「this MIUI version can’t be installed on this device」。
这时也只能进入 EDL 模式自救。
有开发者说，先解锁 Bootloader，再用 TWRP、fastboot 或 MiFlash 刷机，并选择「Clean All」而不是「clean all and lock」，仍然可以互刷。[^115904][^mgrfot]

2020年2月17日，Magisk 的贡献者 sabpprook 贴出小米系统里的检测代码，说明国行手机刷入国际版 ROM 后，如果隐藏了敏感属性，就会重启进入 Recovery。
2月28日，sabpprook 又在一份问题报告里提到这项改动，报告的标题是小米9T 安装 Magisk 后在 Recovery 里反复重启。[^i2470]

> [!info]- 检测代码[^i2470]
>
> ```java
> private static void rebootIntoRecovery() {
>     BcbUtil.setupBcb("--show_version_mismatch\n");
>     SystemProperties.set("sys.powerctl", "reboot,recovery");
> }
>
> private static boolean isGlobalHaredware(String product) {
>     boolean z = true;
>     if ("ugglite".equals(product) || "ugg".equals(product) || "ugglite_ru".equals(product) || "ugg_ru".equals(product)) {
>         return !"China".equals(SystemProperties.get("ro.boot.hwcountry"));
>     }
>     if ("riva".equals(product) || "riva_ru".equals(product)) {
>         if ("S88505AA1".equals(SystemProperties.get("ro.product.wt.boardid")) || "S88505DA1".equals(SystemProperties.get("ro.product.wt.boardid")) || "S88505AC1".equals(SystemProperties.get("ro.product.wt.boardid")) || "S88505DC1".equals(SystemProperties.get("ro.product.wt.boardid"))) {
>             z = false;
>         }
>         return z;
>     } else if ("rosy".equals(product) || "rosy_ru".equals(product)) {
>         return !"CN".equals(SystemProperties.get("ro.boot.hwcountry"));
>     } else {
>         String country = SystemProperties.get("ro.boot.hwc");
>         if ("CN".equals(country) || (country != null && country.startsWith("CN_"))) {
>             return false;
>         }
>         return true;
>     }
> }
>
> private static void enforceVersionPolicy() {
>     String product = SystemProperties.get("ro.product.name");
>     if (!sVersionPolicyDevices.contains(product)) {
>         Slog.d(TAG, "enforceVersionPolicy: enable_flash_global enabled");
>     } else if (!"locked".equals(SystemProperties.get("ro.secureboot.lockstate"))) {
>         Slog.d(TAG, "enforceVersionPolicy: device unlocked");
>     } else if (isGlobalHaredware(product)) {
>         Slog.d(TAG, "enforceVersionPolicy: global device");
>     } else {
>         if (Build.IS_INTERNATIONAL_BUILD) {
>             Slog.e(TAG, "CN hardware can't run Global build; reboot into recovery!!!");
>             rebootIntoRecovery();
>         }
>     }
> }
> ```

2024年7月7日，xiaomi.eu 的测试者 Kacper Skrzypek 发现，国行手机刷入国际版 ROM 后，<ruby>开机向导<rt>Provision</rt></ruby>里会多出一个页面，提示系统版本不受支持，红米Note 13 系列已经出现。Kacper 认为，用户可能很快就无法完成首次设置。[^05108]

> [!info]+ Unsupported software[^05108]
>
> This software version isn't supported by your device. Using it may pose security risks. Contact your sales agent for details.
>
> Shut down
> {: align=right }

次日 Kacper 表示，xiaomi.eu 的 ROM 已经针对这项检测打了补丁。[^00123]

2024年10月21日，V2EX 用户 wtdd 称，小米还限制了跨区解锁，国行手机不能用国际版账号申请解锁，反过来也不行。
这名用户还说，国行手机刷入国际版系统后，开机引导检测到系统不匹配，会显示不支持的提示并强制关机。[^82338]
小米英国网站的常见问题也写着，只有在大陆以外注册的小米账号才能申请解锁，而且只适用于非大陆的设备。[^07238]

### 限制 ADB

小米默认限制了 <ruby>ADB<rt>Android Debug Bridge</rt></ruby> 里部分命令的使用，开始限制的时间不明。
至少在 2019年11月，V2EX 用户 beyondex 就提到，开启 USB 静默安装要登录小米账号、插入 SIM 卡。[^620487]
要重新启用，需在开发者选项里打开「USB 安装」和「USB 调试（安全设置）」，而打开这两个选项，至少在 MIUI 12 上「强制要求联网并登录小米账号，且插入 SIM 卡」。[^xoxXq] 受影响的命令有：

```shell
adb shell input
adb shell monkey
adb shell appops
adb shell pm grant
adb shell pm revoke
adb shell pm reset-permissions
adb shell pm clear
adb shell settings
adb shell getevent
adb shell sendevent
adb shell uiautomator
```

### 试图禁止 adb 提取 APK

2022年5月19日，小米开发者 Guowei Du 向 <ruby>AOSP<rt>Android 开放源代码项目</rt></ruby>提交了一份补丁。[^jMtiY]
补丁名为「Do not allow shell to obtain data apk」，禁止通过 adb 提取已安装应用的 APK 文件。[^75049]
补丁给出的理由是，这些文件「may include some private resources」（可能包含一些私有资源）。[^23616]

补丁后来被驳回，[^54685] 没有并入 AOSP，状态是「Abandoned」（已放弃）。[^jMtiY]
审查者 Jiyong Park 投了反对票，回复说，APK 本来就不是秘密，如果里面真有秘密，应该用 DRM 等其他方式保护。[^jMtiY][^54685]
另有谷歌工程师说，即使合入这个改动，也没有办法保证 APK 的内容不外泄。[^75049]
有 V2EX 用户猜测，小米不想让人提取 APK，可能是为了防止[相机敏感词](#相机敏感词)之类的内容被发现。[^54685]

<!-- dateCreated: "2022-05-23T15:53:32" -->

### 禁止停用系统 App

2023年11月，一个 Telegram 频道的小编把小米 14 更新到 HyperOS 1.0.16.0 后，发现无法再通过 ADB 停用或隐藏系统应用，不清楚是有意为之还是 bug。
该频道当天随后又说，经证实，HyperOS 从 11 月的更新开始就无法停用系统应用。
频道还转述了 @yxers 提供的、未经完全测试的办法：先用 ADB 临时进入维修模式，再停用应用。这样仍有一部分系统核心组件不能停用。[^b3059]

## 内容过滤

### 浏览器 blackurl

2018年4月，网上流传一个小米官方域名的链接 `https://api.browser.miui.com/bsr/update/blackurl`，内容是一份网址黑名单。[^50241]
unwire.hk 称名单超过 7000 条，[^50241] 4月25日 的存档里有 6877 条网址。[^01418]
有用户反映，小米浏览器会明文下载这份名单，存放到手机的 `/data/data/com.android.browser/files/data/cacblacklist/blacklist.json`。[^eu0zH]
因为是明文网址，所以能轻易地检查。

香港科技媒体 unwire.hk 翻查后称，「絕大部份是政治相關的網站」，有的整站封锁，有的只封锁单篇文章，例如台湾 PTT 论坛的 4 篇文章。
编辑用一部港版小米 6 测试，名单里的几个网站都能打开，推测名单没有用在港版手机上。[^50241]
Lia 推测，似乎只有大陆的机型会下载这份名单。推特用户 Don Evans 说这是给大陆的「特供」。[^eu0zH]

<!-- date: "2021-09-18T11:38:54" -->

2021年9月 中旬，小米浏览器禁止访问去除图片背景的网站 `remove.bg`。
浏览器默认开启「隐私和安全」里的「安全网址检测」。[^surlc]
开启时打开该网站，只会显示「已停止访问该网页」，理由是「根据国家法律法规，维护绿色上网环境」。[^hw24]
{: .remove-bg }

![小米浏览器的拦截页面，写着「已停止访问该网页」，下方有「网站申诉」链接](https://media.gledos.science/ggame/website/remove.bg/URL_b.webp){ width="270" }

### 相机敏感词

小米手机的相机可以在照片上加自定义水印。2021年10月，哔哩哔哩用户 ISU-152酱 发布视频，演示水印里不能输入「社会主义」：
点击保存后，系统弹出「存在敏感文字社会主义请更改！」，水印仍是原来的「CCCP-ISU-152」。[^PMTUe]

![自定义水印输入框里写着「社会主义」，提示限制在 14 个汉字或 18 个英文以内](https://media.gledos.science/ggame/ShareX/company_小米_MIUI_相机敏感词_这一定是小米bug_00.10.833.jxl){ width="45%" data-footnote="PMTUe" }
![回到水印设置页，自定义水印仍是「CCCP-ISU-152」，弹出「存在敏感文字社会主义请更改！」](https://media.gledos.science/ggame/ShareX/company_小米_MIUI_相机敏感词_这一定是小米bug_00.12.179.jxl){ width="45%" data-footnote="PMTUe" }

词表在相机 APK 的 `/assets/sensi/sensi_words.txt` 里，用 Base64 编码，设置自定义水印时会检测。[^54685]
从 3.0 版（API Level 26）到当时最新的 4.3.004221.0 版（API Level 29），相机都有这份词表，共 253 个敏感词。
xiaomi.eu 版 MIUI 的相机里也有。[^54685]

### MiAdBlacklistConfig

2021年9月21日，<ruby>立陶宛国家网络安全中心<rt>National Cyber Security Centre</rt></ruby>公布对华为、小米和一加手机的安全评估报告，称小米 10T 5G 能够审查内容。[^env3]
立陶宛国防部建议消费者不要购买中国手机，并尽快扔掉已经买的。[^52439][^96099]
报告称，手机里的系统应用会从新加坡的服务器下载名为 MiAdBlacklistConfig 的词表，里面有 449 条宗教、政治团体和社会运动的名称等内容，例如「西藏自由」「89民运」「台独万岁」。
应用里有按这份词表过滤多媒体内容的代码。小米浏览器虽然下载了词表，但没有用它过滤内容。[^env3]
这项功能在欧盟地区是关闭的，但可以随时远程开启。[^52439]
报告还指出，启用小米云服务时，手机会向一个特殊号码发送加密短信，登记用户的手机号，用户看不到这条短信。[^env3]
其中最引人注目的就是这份词表。

报告到这里，所有人都能达成共识：词表里有政治和其他内容，应用也具有使用词表审查某种内容的功能。
但之后的情况就比较复杂了，因为报告认为这是审查系统（的一部分），虽然并未启用，而 Adam Conway 质疑了这个文件的用途。

> [!info]- 报告发现含有这份词表的应用[^env3]
>
> | 应用名称 | 包名 |
> | --- | --- |
> | Security | com.miui.securitycenter |
> | Mi Browser | com.mi.globalbrowser |
> | Downloads | com.android.providers.downloads.ui |
> | Music | com.miui.player |
> | Themes | com.android.thememanager |
> | MIUI Package Installer | com.miui.global.packageinstaller |
> | Cleaner | com.miui.cleanmaster |

小米次日回应，称自己的设备「does not censor communications to or from its users」（不审查用户收发的通讯）。[^26774]

XDA 的编辑 Adam Conway 在自己刷了 xiaomi.eu 的小米11 Ultra 里，从小米视频应用找到了这份词表，共 2210 条，认为它是用来过滤广告的：[^xsbe]

1.  大部分词条与色情和手机品牌有关，也包括「download videos」「China」和小米自己的名字；[^xsbe]
2.  文件名里就有「AdBlacklist」（广告黑名单），[^xsbe] MiAd 应该指 MIUI 的广告；
3.  反编译后，过滤代码只处理小米广告 SDK 里的广告对象。[^xsbe]

Adam 也承认，词表里提到了西藏、香港和宗教团体，不能排除以后用于审查的可能。
至于加密短信，Adam 用两部小米手机登录了小米云，并向运营商查询，当月没有发出国际短信。[^xsbe]

2021年10月3日，推特用户 cda 称词表的下载地址似乎已停用，或只对特定地区开放，并贴出 8 月的一份词表。[^78312]
此前的报告和 Adam 都没有给出完整的清单，[^env3][^xsbe] Lia 推测，cda 贴出的内容应该是完整的。
这份词表共有 2212 个词，既有「64学运」「西藏自由」，也有「核武器」和各种色情词语。[^collina]

2022年1月6日，台湾的<ruby>国家通讯传播委员会<rt>NCC</rt></ruby>公布检测结果。委员会 2021年10月 委托<ruby>电信技术中心<rt>TTC</rt></ruby>检测在台湾销售的同款手机，发现个性主题、音乐、手机管家、小米视频等 7 个内置应用会从小米服务器下载 MiAdBlacklistConfig。
词表有两千多条，包括「自由西藏」「臺灣獨立」「六四事件」「巴哈姆特」「自由時報」等。
NCC 称，服务器上的词表当时已被清空，但厂商仍可能随时从远端放入新的词表，启动检查或过滤功能，手机也没有提供关闭选项。
台湾小米此前回复 NCC 称，台湾版手机「並不會審查使用者之通訊內容」，也对外否认有这种情形。NCC 表示会继续依法调查。
新闻稿附有 PDF 格式的词表，不过里面只有 1700 个左右的词。[^47018]

2022年1月，<ruby>德国联邦信息安全办公室<rt>BSI</rt></ruby>公布几个月的检测结果，没有在小米手机里发现需要进一步调查或采取措施的异常，也没有发现传输过滤词表的情况。报道时还不清楚检测了哪些机型。该机构说明，结果只适用于在德国进行的这次检测。[^92746]

> [!note]+ gledos 的想法
>
> Adam 的推理过程有错，但结论应该没错，这确实只是过滤广告功能的一部分。不过，从词表里有「China」就断定它与政治无关，就太天真了。
>
> 这个功能存在的理由，是广告可以很危险。比如 [cnBeta](../../website/cnBeta.md#域名取消解析) 可能因为广告问题就被取消解析了。
> 还有一点是「审查功能不一定有效（但一定要有）」，比如[相机敏感词](#相机敏感词)里的 sensi_words.txt，只有 253 个敏感词，被用来过滤自定义水印。
>
> 敏感词这么少，有用么？当然没有什么用。很可能只是有人要求一切有自定义文字的地方都要有审查系统，
> 所以开发者随便应付一下，才制作了 MiAdBlacklistConfig 和 sensi_words.txt 这种几乎无用的敏感词名单吧，毕竟广告最应该过滤的是图片……

### 小爱同学事故

2023年9月14日 早上，小米的 AI 助理小爱同学疑似出现故障，不管用户问什么、下什么指令，都只重复两段话：「中國是民主國家嗎」和「歷史和現實充份證明，中國的民主模式符合本國國情，受到人民擁護，是真正的民主、管用的民主、成功的民主。中國是當之無愧的民主國家」。
星岛日报称，后一段话出自前外交部副部长乐玉成 2021 年在座谈会上的发言。小米当时没有回应。[^73478][^00201]
新浪微博很快审查了相关话题。[^fx5Aw][^81933]
当天下午，微博用户 机圈bot 说，「目前相关微博和词条都被公关掉了」。[^81933]

### 设备名称联网校验

Android 系统有「设备名称」这项设置，默认用作蓝牙和 Wi-Fi 热点的名称，[^53659] 会展示给其他设备，App 也能通过 `Settings.Global.DEVICE_NAME` 读取。

2024年6月 中下旬，<ruby>真我<rt>realme</rt></ruby>手机的系统更新日志里出现了这样一条：

> [!quote]+ 【系统】[^53659]
>
> 新增 更改手机名称联网校验功能，系统会检测手机名称是否存在敏感字符，校验未通过将无法保存或使用更改的手机名称

更新日志里有这项内容的机型，日期取自日志编号：

| 时间               | 机型                                                         | 版本       |
| ------------------ | ------------------------------------------------------------ | ---------- |
| 2024-06-22[^94144] | 真我 V50<br>真我 V50s                                        | 14.0.0.105 |
| 2024-06-25[^44672] | 真我 11 pro<br>真我 11 pro+                                  | 14.0.0.800 |
| 2024-06-27[^02528] | 真我 GT5 Pro                                                 | 14.0.0.704 |
| 2024-06-21[^81024] | 真我 GT Neo5 SE                                              | 14.0.0.800 |
| 2024-06-22[^38560] | 真我 GT2                                                     | 14.0.0.804 |
| 2024-06-24[^98400] | 真我 GT Neo3<br>真我 GT Neo3 150W<br>真我 GT Neo3 火影限定版 | 14.0.0.701 |
| 2024-06-25[^74912] | 真我 GT 5G                                                   | 14.0.0.701 |
| 2024-06-26[^89696] | 真我 GT Neo5<br>真我 GT Neo5 240W                            | 14.0.0.801 |
| 2024-06-28[^56256] | 真我 GT 大师探索版                                           | 14.0.0.702 |
| 2024-06-28[^05184] | 真我 GT2 pro                                                 | 14.0.0.801 |
| 2024-06-28[^64256] | 真我 GT2 大师探索版                                          | 14.0.0.801 |
| 2024-06-28[^43488] | 真我 GT5<br>真我 GT5 240W                                    | 14.0.0.800 |
| 2024-06-28[^08416] | 真我 Q5 Pro                                                  | 14.0.0.702 |
| 2024-06-29[^10592] | 真我 GT Neo6 SE                                              | 14.0.1.608 |

真我 11 pro 的日志下面，用户 晴宝宝超可爱 留言说：「修改手机名称联网验证没实装么？经测试没验证。」[^44672]

6月30日，V2EX 用户 chanwang 发帖讨论这条更新日志，跟帖有人试过之后说小米手机也有限制。
发帖人自己的小米手机刷了 xiaomi.eu 的修改版，没有这个限制。
发帖人猜测这是监管部门的要求，或是有厂商先做、其他厂商跟风，还提到了苹果对 [AirDrop](../Apple/AirDrop.md) 的限制。[^53659]
用户 ChineseTeacher 推测，这项审查与管理「[近距离自组网](../../rule/国家互联网信息办公室/近距离自组网信息服务管理规定.md)」的规定有关，因为蓝牙和 Wi-Fi 热点默认使用手机名称。[^53659]
Lia 推测，造成这项审查的直接原因可能与限制 [AirDrop](../Apple/AirDrop.md) 相同，都是在尝试管理「近距离自组网」。

2024年7月13日，推特用户 李老师不是你老师 发布网友投稿的截图：把 vivo 手机的名称改成「小学博士」，系统会提示「名称包含敏感词，请重新输入。」[^08909]
小米手机同样不允许，提示的是「请重新修改设备名称」，Root 后禁用系统的远程服务，才能正常修改。

附言：运行 `adb shell settings get global device_name` 可以查看当前的设备名称，确认修改有没有生效。运行前要先按「[限制 ADB](#限制-adb)」一节打开两个选项。

用无线网络名称来抗议，在俄罗斯有过先例。
2024年3月，莫斯科国立大学的一名学生把 Wi-Fi 命名为<ruby>「Slava Ukraini!」<rt>荣耀属于乌克兰！</rt></ruby>，范围内的人搜索 Wi-Fi 时都能看到这句口号。
这名学生在莫斯科被捕，法院认定其展示极端组织的标志，判处 10 天监禁。[^26111]
这名学生后来被学校开除。[^06003]

### AI 修图审查

2024年11月，河南一名华为手机用户发现，手机自带的 AI 消除功能无法消除五星旗，会提示「此图无法使用消除功能」。[^EC908][^technews]
科技新报称，图片快要消除成功时会恢复原状，而换成美国、加拿大国旗就能消除。
小米和 OPPO 手机也有类似情况：一名小米用户贴图说自己的手机不能消除五星旗，OPPO 用户则说，只要画面里有国旗，其他地方也无法消除。[^EC908][^technews]

## 应用安装和反诈

### 内置软件黑名单

2020年8月4日，V2EX 用户 maolaohei 发现小米 10 的 MIUI 内测版 20.8.3 会阻止安装部分应用：

> [!quote]+ 小米 10 在 MIUI20.8.3 加入了应用黑名单[^apkbl]
>
> MI 10 MIUI 最新内测版 20.8.3 (Android 11) 的 com.miui.packageinstaller.apk 里内置了一个名为 blacklist.json 的炸弹，若尝试安装该名单内的 apk (包名和 MD5 匹配) 会提示“解析软件包时出现问题”，人为的制造 apk 损坏现象。

名单有 95 条，涉及 11 个包名，基本都是翻墙软件：[^bllt]

| 名单里的来源 | 包名 |
| --- | --- |
| 蓝光 | com.golden.freegate |
| Lantern | org.getlantern.lantern |
| Lantern | lantern-installer |
| NordVPN | com.nordvpn.android |
| XSoft inc | com.xfx.surfvpn |
| Ultrareach | us.ultrasurf.mobile.ultrasurf |
| Signal Lab | com.fast.free.unblock.secure.vpn |
| Signal Lab | com.fast.free.unblock.thunder.vpn |
| ExpressVPN | com.expressvpn.vpn |
| SuperSoftTech | com.jrzheng.supervpnfree |
| Greatfire.org | org.greatfire.freebrowser |

名单里没有 Shadowsocks(R)、V2Ray 和 Clash。有用户建议，遇到这个提示时先关闭「MIUI 优化」再安装。
发帖人当天在小米社区反馈后，称「现在貌似没问题了，可以安装了」，并猜测名单可以由服务器下发。[^apkbl]

2021年6月，Reddit 上流传小米手机禁止安装 VPN 软件的视频。
小米 10 用户 GtlJo48 说，更新系统之后，ExpressVPN、OpenVPN、NordVPN 和 VyprVPN 都无法安装，已经安装的会被自动卸载，只有 v2rayNG 还能用。[^nytj0k]
据另一帖的评论，早先的提示是「应相关法律法规要求，此应用不允许安装」，安装组件升到 3.0 内测版以后，才改成更直白的「政府不允许安装」。[^nyrwf5]
也有人用红米 K30S 测试，视频里的 App 都能安装。[^nytj0k]
有人解释说，名单同时核对包名和 MD5，还可以云端更新，不在名单里的版本就能装上。[^nyrwf5]

### 没有内置国家监控中心app

2021年12月，小米发布 MIUI 13，新增「系统级全链路反诈」功能，客服称这项功能是与国家反诈中心合作的。[^114760][^96995]
不少网友因此猜测 MIUI 13 内置了[国家反诈中心](../../censorship/国家反诈中心.md) App。[^96995]

2021年12月28日，新浪微博数码博主 wangzn2016 说，这项功能是自己提议的：

> [!quote]+ wangzn2016[^32meu]
>
> 酷安上面都看到了吧，隐私保护和gj反诈app联合合作，这个我国庆期间在路上被警察拉去下载反诈app后突然来的想法，就立马提了上去。
>
> 没想到这么快就搞定了，还成了13的亮点

2021年12月30日，xiaomi.eu 论坛有用户询问 EU 版有没有移除反诈功能，担心它与中国政府有关。
一名负责波兰语翻译的工作人员回复，据他们所知，全球版没有启用这项功能，而 MIUI 的代码会把 xiaomi.eu 的 ROM 当作全球版。[^641945]

2022年1月5日，知乎用户2jT2Ug 说，MIUI 13 安装某些软件时会显示「[相关法律](../../censorship/index.md#相关法律)法规要求，禁止安装」。
旧系统虽然也会阻挠，但最终可以放行；MIUI 13 看上去没有放行的选项，要断网才能装上。
这名用户次日补充，原来被拦的几个应用都可以正常安装了，推测现在的做法是，没有开启纯净模式时，对未在应用商店上架的应用统一提示「未经小米安全审核」。[^2298720242]

2022年1月6日，IT之家报道，小米社区的官方人员和客服都否认 MIUI 13 内置国家反诈中心 App。[^96995]
同日，MIUI 官方账号也在新浪微博回复一名用户：「MIUI13没有内置国家监控中心app，请勿传谣」。[^6lKCJ]

### 应用包管理组件上传包名等信息

2022年1月26日，V2EX 用户 preach 转发 MIUI 13 的抓包截图。截图显示，安装应用时，应用包管理组件会上传应用信息：[^30712]

| 键 | 值 | 含义猜测 |
| --- | --- | --- |
| `apkSignature` | `10f66a6c3fd6efab4e51f54ea50e25b8` | APK 的签名 |
| `localVersionCode` | `54` | APK 的版本号 |
| `cpuArchitecture` | `arm64-v8a,armeabi-v7a,armeabi` | APK 支持的 CPU 架构 |
| `sign` | `3D36B8CFCA13AB41E135393382F2035F` | |
| `client_uuid` | `b2f70c78-ab7d-4d4c-b2fa-d574ccccc1ca` | 可能是应用包管理组件的 uuid |
| `device_type` | `unknown` | |
| `source` | `com.android.fileexplorer` | 通过什么 App 打开的 APK |
| `versionName` | `null` | |
| `web_version` | `null` | |
| `installationMode` | `2` | |
| `screen_size` | `1080x1876` | 屏幕分辨率 |
| `apkMd5` | `71681791388ff2c6d5f8ddae8953079b` | APK 的 MD5 值 |
| `mo` | `MI+6` | 机型 |
| `……` | `……` | 截图后续可能还有内容 |

帖子标题写着会上传经纬度，但截图里没有经纬度。有人质疑后，preach 说「有经纬度 这个描述来自转载，非我原创」。
没有其他人研究这个隐私问题，所以尚不明确消息是否可靠。
还有人指出，MIUI 12.5 就有风险应用安装检测了。
另有人发现，抓包内容里有一项 `"showAdsBefore":True`，意思是要不要展示广告。[^30712]

### MIUI 14 上传应用列表

2023年2月，V2EX 上有人讨论国产手机是否都内置了反诈功能。一名用户转述酷安的帖子：「李跳跳」没有联网权限，却也被反诈中心发现了，因此应用列表「要么是系统，要么是其他 app 上传」的。[^912395]

2023年2月1日 左右，MinaMichita 发现 MIUI 14 会不断上传已安装应用列表等信息，于是编写了 Xposed 模块 [AntiAntiDefraud](https://github.com/MinaMichita/AntiAntiDefraud)，用来阻止上传。
项目说明称，从 MIUI 14 起，系统的 GuardProvider 组件会不断把 uuid、MIUI 版本和已安装应用的列表传到小米服务器，没有询问用户。小米在代码里把这项功能命名为 AntiDefraud（反诈）。
在安全中心里检查病毒库更新、强行停止安全中心，或是清除它的数据，都会触发上传。
这在大陆版上已经得到确认。国际版里也有同样的代码，不过项目只在大陆版上测试过。[^aad]
模块拦截到的内容类似这样：[^aad]

```json
{"timestamp":"xxx","os":"xxx","biz_id":"virus_scan","uuid":"xxx","content":[]}
```

2023年2月4日，xiaomi.eu 论坛用户 Cveronica 转述一篇中文帖子，称 EU 版会自动把应用列表发给腾讯，问能不能默认关掉。
次日，首席开发人员 Igor Eisberg 回应，称应用列表没有发给腾讯，而是发到小米的服务器：

> [!quote]- Igor Eisberg 的回应（原文）[^68146]
>
> A few facts to point out, and hopefully the few paranoids among our users stop bothering us:
>
> 1.  The security of MIUI is not our responsibility. We are not security experts and these ROMs are not meant for the paranoids who are afraid of China.
> 2.  Tencent engine exists in GuardProvider (MIUI security components) app.
> 3.  Tencent engine is disabled for international ROMs (that includes ours).
> 4.  Apps list is not sent to Tencent, the "AntiDefraud" component is part of Mi Engine and the apps list is sent to an API on a Xiaomi-owned server: https://flash.sec.miui.com/detect/app
>
> If you have a problem with any of that, don't use MIUI, or don't even buy a Chinese phone. Get yourself an iPhone or a Samsung or whatever, and give your information to them instead (you know they'll collect that).
>
> ---
>
> The difference between Global ROM and China ROM is the URL to which apps list is sent.
>
> China ROM: https://flash.sec.miui.com/detect/app
>
> Global ROM: https://flash.sec.intl.miui.com/detect/app

> [!quote]+ Igor Eisberg 的回应（LoopDNS 的译文）[^dns617]
>
> 要指出的几个事实，希望我们的用户中的少数偏执狂不再打扰我们。
>
> 1.  MIUI的安全不是我们的责任。我们不是安全专家，这些ROM不是为那些害怕中国的偏执狂准备的。
> 2.  腾讯引擎存在于GuardProvider（MIUI安全组件）应用中。
> 3.  腾讯引擎对国际ROM（包括我们的）是禁用的。
> 4.  应用程序列表没有发送到腾讯，"反欺诈"组件是小米引擎的一部分，应用程序列表被发送到小米所属服务器上的一个API：
>     https://flash.sec.miui.com/detect/app。
>
> 如果你对这些有意见，不要使用MIUI，或者甚至不要买中国的手机。给自己买一部iPhone或三星或其他什么，然后把你的信息交给他们（你知道他们会收集这些信息）。

Eisberg 还说明，大陆版和全球版的区别只是接收列表的网址不同，全球版发送到 `https://flash.sec.intl.miui.com/detect/app`。[^68146]

2023年7月27日，一名 V2EX 用户说，自己用校园网通过 Play 商店自动安装 ChatGPT 之后，旁边的派出所打来电话，称监测到这部手机安装了名为「chat」的诈骗软件。
跟帖里，zhuifeng1017 因为手机装了 imToken，被派出所连续打电话，也有不少 MIUI 用户说没有遇到。
还有人怀疑是校园网在监控，发帖人认为不是，因为上网用的是别人的账号。[^60313]

2023年12月28日，V2EX 用户 zhangyu33159 称，自己到黑龙江某市三天后，被派出所以诈骗预警为由叫去。
警察一上来就说「又一个涉赌的来了」，四五个人围着「威逼恐吓」，让发帖人自证其罪。
后来警察说出了「澳门金沙度假区」这个 App 的名字。
这是度假区的积分和地图应用，没有赌博功能。
发帖人交出密码，手机的相册、通话记录和每个 App 都被检查了一遍。
警察核对应用名、包名和某种 id 都对得上，认为应该是官方应用，发现弄错了，于是记录信息、按手印后让发帖人离开。
这名用户事后抓包，称小米每次安装、卸载应用都会把信息上传到 `api.installer.xiaomi.com`，还会不定时把所有应用的包名、应用名和签名传到 `sec.miui.com`、`avlyun.com` 等域名。
屏蔽应用商店、安全中心之后，小爱同学、AI 通话、壁纸维修模式等应用仍会上传。
警察没拿到手机就说得出应用名，检查时又核对应用名和包名，而不是域名，手机里也没有使用 360、腾讯管家、反诈等应用，发帖人由此怀疑这些信息从小米流向了反诈中心，同时说明「有部分内容为猜测」。[^04257]

2025年3月17日，V2EX 用户 Slice1129 称，自己回老家半个月后接到警察电话，对方问是不是装了「小飞机」（指 [Telegram](../../software/Telegram.md)），还说出手机是 POCO 开头的小米手机。
警察说是在后台系统看到的，要求卸载，并把手机恢复出厂设置。
这台手机装的是 xiaomi.eu 的 MIUI 14，发帖人猜测是系统组件或国产应用在上报。
跟帖中，使用谷歌原版系统的 qianbi321 说自己也被叫去过，怀疑是 QQ 读取了应用列表，还说警方的系统显示是「云深」上报的；后来又说是因为看盗版电视剧。[^19009]

### 禁止安装应用

2023年8月9日，V2EX 用户 unshiliu 发现小米 13 无法安装官网版 Telegram 的更新，
以前提示风险时还能选择忽略，这次只剩下「取消更新」按钮：[^63610]

> [!danger]+ 发现恶意应用[^63610]
>
> 根据[相关法规](../../censorship/index.md#相关法律)及监管要求，禁止安装该应用！
>
> 风险详情：该应用为诈骗APP，存在欺诈性内容、欺诈扣费或恶意诱导消费等行为，使用将带来较大风险。

![小米手机更新 Telegram 时的拦截页面，写着「发现恶意应用」「根据相关法规及监管要求，禁止安装该应用！」，底部只有「取消更新」按钮](https://media.gledos.science/ggame/company/小米/MIUI/发现恶意应用.jxl){ width="270" data-footnote="63610" }

关闭「安全守护」后，标题变成「该应用未通过小米安全审核」，下面仍写着该应用为诈骗 APP，还是不能安装。
发帖人最后断开网络，才装上更新，因为这样应用包管理组件就无法联网验证 App。
跟帖里有人关闭手机管家的「安装监控」后就能安装，也有人用官网的安装包没有被拦，或是第二次打开就能安装。
多人说 Play 商店的版本可以更新，也有小米 12S 用户说「Play 也不一定行」。[^63610]

此限制可能是响应数日前发布的《[工业和信息化部关于开展移动互联网应用程序备案工作的通知](../../rule/工业和信息化部/工业和信息化部关于开展移动互联网应用程序备案工作的通知.md)》，发帖人在跟帖里说「政策执行得真迅速」。[^63610]

### 上传包名

2023年8月10日，V2EX 用户 haha512 在讨论应用备案的帖子里贴出一张邮件截图，落款是「小米信息安全与隐私委员会」，没有说明来源和日期，所以真实性尚不明确：

> [!email]+ 邮件[^xEPq6]
>
> 亲爱的小米用户:
>
> 您好！根据《反电信网络诈骗法》等相关法律法规要求，我们需要对应用包进行上报以便判断包名是否属于国家反诈中心明令禁止安装的应用名单。因此，无论用户是否开启安全检查的功能，我们都需要依法上报应用包名。
>
> 感谢您与我们联系！
>
> 顺颂时祺\
> 小米信息安全与隐私委员会
>
> ---
>
> The original content of your request is as follow\
> 您所提交请求的原始内容如下
>
> \>>>发现上传安装包名\
> \>>>
>
> 使用MIUI自带的应用包安装时发现在关闭安全检查和安全守护情况下，仍然会上传安装包名称。这是否与宣称的侧端处理相矛盾。仔细阅读隐私条款后没有发现与之相关的事项
>
> \>>>CN\
> \>>>应用包管理程序\
> \>>>null

2023年12月，V2EX 用户 uuhhme 也说，会上传这件事是「小米电子邮件亲口承认的」，不过说的依据是「安全法反恐法」。[^04257]

2020年7月，时任小米集团副总裁、小米信息安全与隐私委员会主席的崔宝秋介绍，委员会有近 200 名委员和专员。[^24966]
由此来看，小米确实有这么一个委员会，处理信息安全和隐私问题。

### 限制安装未知应用权限

2024年6月12日，有 MIUI 用户在打开「安装未知应用」里的「允许来自此来源的应用」（`REQUEST_INSTALL_PACKAGES`）时，看到提示「该SIM卡申请次数超限，请稍候再试」。[^69057]

2019年1月，百度知道上一份汇总各网站说法的答案里，有人遇到小米 8 出现这个提示，其中一种解释是：同一张 SIM 卡只能在三部手机上开启未知来源，第四部要等 30 天。
2019年6月 的另一条回答说，启用了买手机时送的小米手机卡，也会出现这种情况。[^77805]

遇到这项限制的人很少，Lia 推测，也许的确是针对一卡多机的用户，但原因不明。

> [!note]+ 猜测
>
> 这种设计也许能防止「手机农场」，也就是把很多手机排在架子上，用来批量刷单、刷评价。

## 隐私

### 浏览器收集浏览记录

2020年5月1日，XDA 转述《福布斯》的报道：安全研究人员发现，小米的浏览器会把访问过的网址、搜索内容和手机信息发往远程服务器，开启无痕模式时也是如此。
涉及的有 MIUI 预装浏览器、Mi Browser Pro 和 Mint Browser，与系统是不是 MIUI 无关。[^xdabr]

小米否认侵犯隐私，称收集的是匿名的统计数据，存放在自己的服务器上；同时承认会收集网址，说是为了找出加载慢的网页。
研究人员 Andrew Tierney 反驳说，Mint Browser 在无痕模式下仍会发送搜索词和网址。研究人员还说，uuid 似乎只在重装浏览器后才会变。[^xdabr]

据 XDA 5月3日 的更新，小米宣布在浏览器更新里加入选项，让用户在无痕模式下关闭这类收集。
这个开关的文字有误导，打开后的效果与字面相反。据 XDA 5月21日 的更新，小米已经改了说明。[^xdabr]

### 隐私保护白名单

2021年1月26日，V2EX 用户 uiuiwee 发现，小米 10 的「隐私保护」里的「权限使用统计」不显示「[学习强国](../../software/Xuexi_Qiangguo.md)」的行为。
orannge 编译了一个包名相同的应用来测试，同样「啥也不会记录」。
有人用 xiaomi.eu 版没能复现。[^748635]

2022年4月 左右，有人用 hook 的方式解密了「权限使用统计」的白名单，里面有以下包名：

> [!quote]- behavior_record_white.txt
>
> +   com.android.thememanager@0
> +   com.miui.barcodescanner@0
> +   com.miui.dmregservice@0
> +   com.wdstechnology.android.kryten@0
> +   com.miui.notes@0
> +   com.miui.weather2@0
> +   com.xiaomi.gamecenter@0
> +   com.miui.fmradio@0
> +   com.android.email@0
> +   com.miui.video@0
> +   com.miui.player@0
> +   com.xiaomi.market@0
> +   com.xiaomi.jr@0
> +   com.xiaomi.vip@0
> +   com.mi.vtalk@0
> +   com.xiaomi.gamecenter.sdk.service@0
> +   com.mipay.wallet@0
> +   com.miui.tsmclient@0
> +   org.simalliance.openmobileapi.service@0
> +   com.xiaomi.channel@0
> +   com.miui.yellowpage@0
> +   com.xiaomi.o2o@0
> +   com.miui.miuibbs@0
> +   com.xiaomi.pass@0
> +   com.xiaomi.mircs@0
> +   com.android.vending@0
> +   com.android.calculator2@0
> +   com.xiaomi.scanner@0
> +   com.milink.service@0
> +   com.miui.sysbase@0
> +   com.miui.calculator@0
> +   com.miui.milivetalk@0
> +   com.miui.smsextra@0
> +   com.xiaomi.oga@0
> +   com.miui.contentextension@0
> +   com.miui.personalassistant@0
> +   com.android.storagemonitor@0
> +   com.xiaomi.gamecenter.pad@0
> +   com.miui.voicetrigger@0
> +   com.xiaomi.vipaccount@0
> +   com.google.android.gms@0
> +   com.miui.greenguard@0
> +   com.mobiletools.systemhelper@0
> +   com.miui.fm@0
> +   com.miui.smarttravel@0
> +   com.miui.cleanmaster@0
> +   com.miui.compass@0
> +   com.mfashiongallery.emag@0
> +   cn.xuexi.android@0
> +   android.permission.cts.appthataccesseslocation@0
> +   com.mi.health@131072
> +   com.iflytek.inputmethod.miui@4611686018427387904
> +   com.baidu.input_mi@4611686018427387904
> +   com.sohu.inputmethod.sogou.xiaomi@4611686018427387904
> +   com.miui.compass@-1
> +   com.miui.smarttravel@-1
> +   com.miui.weather2@-1
> +   com.xiaomi.shop@-1

这份名单没有附上解密方法。

### 自动添加 DNS

2021年4月6日，GitHub 用户 1phalley 反映，小米 9 除了 Wi-Fi 设置里的两个 DNS，还内置了第三个 DNS `114.114.114.114`，无法去掉；红米5 Plus 则没有。
发帖人认为，这个 DNS 不仅让手机打不开 YouTube，还污染了 OpenWrt 路由器的 DNS 缓存，影响到家里的电脑。[^is712]

2022年3月6日，推特用户 llccd 反编译后发现，已有的 DNS 不超过两个时，MIUI 会自动添加 DNS，移动数据、WLAN 和 VPN 都会受影响。
大陆版添加的是 `114.114.114.114` 和下一代互联网国家工程中心的 `240c::6666`，[^51822] 其他地区添加的是 Google 的 DNS：[^bP2vS]

```java
if (dnses != null && dnses.size() <= 2) {
    String dns = System.isInCnRegion() ? "114.114.114.114" : "8.8.8.8";
    String dnsv6 = System.isInCnRegion() ? "240c::6666" : "2001:4860:4860::8888";
    // ……
}
```

其他品牌的国行手机也有类似情况，比如 vivo 的 OriginOS、[^26785] OPPO 的 ColorOS[^80960] 和华为的 EMUI，[^51822]
以及[三星港版手机](../Samsung/index.md#dns-问题)。

Lia 推测，硬编码的 DNS 也许是为了避免用户配置错误而断网，但会造成难以排查的 DNS 泄漏，甚至抢答到错误的 DNS，导致 DNS 污染，路由器下的其他设备（如电脑）也无法正常使用 Google 等服务。
「智能电视」只要联网就会有广告，故意配置错误的 DNS，就能去除广告和遥测，又能正常使用投屏等局域网功能；厂商添加硬编码的 DNS，这个办法就会失效。

也有说法认为，自动添加 DNS 是为了获取用户的 DNS 请求记录。这不好说，除非多检验一些国行手机，看看是否都含有这项秘密功能。
不过工业和信息化部不管这件事：2024年4月，通信人家园用户 ESXi 就 vivo 手机夹带 114 DNS 向该部申诉，得到的答复是建议提起诉讼。[^29656]

## 论坛

### 关闭台湾香港论坛

2019年6月13日，台湾和香港的 MIUI 论坛先后发布公告，将在 7月1日 停止运营，并关闭服务器，资料也不再保留。
两个论坛从 2014 年开始运营。[^it103]

### 论坛回审

2019年8月5日，IT之家报道，MIUI 论坛 App 从小米应用商店下架，只剩国际版的 MIUI Forum，原因不明。[^it413]

9月 月底，MIUI 论坛和原来的小米社区一起关闭，用户被迁移到新的小米社区。
新社区的工作人员在 2019年9月 发布公告解释，旧论坛和旧社区原计划 10月 月底到 11月 月初才关闭，提前是因为国庆节前「内容监管方面有很严格的要求」：

> [!quote]+ 新小米社区的公告（转载）[^910385]
>
> 我们如果不关停老社区和老论坛，可能整个团队都会因为满足不了要求而被迫集散（后果很严重）。
>
> 而且这半年，我们都有2个工程师基本上全职，为了满足内容监管的需求，在给老社区和老论坛修修补补，最后也满足不了要求，相关小伙伴还去喝了几次茶（背后的辛酸希望大家也体谅一下）。

公告没有找到原帖，这里引用的是转载。公告还说，新社区里的吞帖、删帖是因为内容安全功能还没做完。

> [!quote]- 公告全文[^910385]
>
> 首先欢迎大家使用新的小米社区。新小米社区的背景
>
> 小米原来有MIUI论坛和原小米社区，两个平台都聚集了很多的忠实的用户。我们也很想继续维护两个平台，继续让原两个平台的用户都在各自平台继续玩。然鹅这样的话，我们的研发资源和运营资源都没办法很好地聚焦，反而导致两个平台可能都做不好，没法更好地为大家服务。
>
> 正好“我的小米”也面临着改版的需求，三个团队一拍即合，觉得把大家聚拢到一起，来干件大事情，才是对的。就酱，新的小米社区团队和项目就成立了。
>
> 这个项目大概从2019年春节左右开始规划，到今年9月24日我们正式公测。
>
> 为什么下了老社区和老论坛
>
> 老社区和老论坛本来也是要下的，不过计划中的时间是10月底，11月初。
>
> 那为什么9月底就仓促地把两个平台给下了呢？
>
> 其实原因也很简单，因为十一要来了，懂的用户应该都知道内容监管方面有很严格的要求，我们如果不关停老社区和老论坛，可能整个团队都会因为满足不了要求而被迫集散（后果很严重）。
>
> 而且这半年，我们都有2个工程师基本上全职，为了满足内容监管的需求，在给老社区和老论坛修修补补，最后也满足不了要求，相关小伙伴还去喝了几次茶（背后的辛酸希望大家也体谅一下）。
>
> 所以这也是为什么仓促把大家迁移过来，
>
> 后果就是很多老用户觉得体验没有很好的过渡。
>
> 那为什么不直接用老论坛和老社区改成新社区
>
> 其实也是可行的。
>
> 而且最开始去年确实有另一个团队是在把老论坛往老社区合并，但是最后碰到了不少的问题，合并也是暂停了。
>
> 其实做一个系统，除了大家看到的表面的界面和体验，底下还有很多的东西。
>
> 比如内容审核和监管，这块在老论坛和老社区上修修补补，也很容易出问题，还不如重新开始做。
>
> 比如大家的数据如何融合，我们既不想让老论坛的用户去适应老社区的数据，也不想老社区的同学，去适应老论坛的数据；而且还有很多数据是根本没法融合的。
>
> 比如团队的技术层面，老社区和老论坛都是两套不同的技术班子做的，强行融合在一起，日后只会越做越多问题。
>
> 另外，其实老社区和老论坛本身也是有很多的问题的，只是大家已经习惯了这些问题，无视了而已。
>
> 目前新社区还有很多问题？
>
> 是的，我们还有很多的问题。
>
> 不过问题都是可以解的，只要大家一起献策，共建我们的新社区。
>
> 我相信没有什么问题是解决不了的。
>
> 后面的规划是什么
>
> 小的建议和问题，大家都留意到了，我们也都记下来了。
>
> 我归纳成几个大的点（有些可能要年底才能做完）
>
> 0.  基础的体验问题，包括白屏、卡顿、动画优化等。
> 1.  会尽量把老论坛和老社区的重要功能和数据都迁移过来，保证大家的使用习惯少受影响。
> 2.  PC版第一版10月就会上线（不过第一版也是比较简单的），后续还会持续投入。
> 3.  内容安全方面，大家现在看到的吞贴，删帖，其实都是这块还没做完（只是为了不出问题）。但是这块又很重要，大家也不希望一堆垃圾内容充斥我们大家的社区吧。
> 4.  视频的体验、话题页等。
> 5.  项目中心，这块马上就上线了，目的是为了让大家不用一直提重复的问题，同时也让业务组尽量把问题的状态和大家做好同步。
> 6.  聊天的功能。
>
> 还有很多很多的规划，等着我们一点点地实现。
>
> 新社区需要大家群策群力，谢谢！

2019年9月23日 前后，有知乎用户发现，旧论坛的内容几乎都被删除，或是只剩下提问人，回帖都变成「作者被禁止或删除 内容自动屏蔽」，
说明这些内容都遭受了「[回审](../../censorship/回审.md)」。[^04632] 旧帖的标题当时还能看到。
有知乎用户认为是论坛停止维护后出了问题，也有人认为小米「不想让用户刷机」，或是批评论坛把用户的讨论和资源「说删就删」。[^04632]

2023年11月，有 V2EX 用户回忆说，账号迁移到了小米社区，但论坛内容被清空了。[^89944]

### 国际站社区屏蔽大陆用户

2022年12月2日，V2EX 用户 harlfIndoorsy 发现，MIUI 国际站的首页可以访问，但<ruby>下载页和社区<rt>`new.c.mi.com`</rt></ruby>打不开，开了全局代理和 VPN 也不行，大陆以外的网友则可以打开。
有人查询后发现域名解析返回空，改 hosts 指向新加坡的服务器后，就能打开了。
也有人单独给这个域名设代理规则，同样能打开。
还有人两个页面都能直接打开，发帖人认为也许是网络不同。[^99586]

2024年7月28日，V2EX 用户 Skymnana 又发现 `new.c.mi.com` 只能用境外的 DNS 打开。
因为缺乏资料，尚不明确屏蔽是否持续了近两年。
跟帖认为是小米主动屏蔽的，因为大陆的 DNS 解析不到内容，境外的 DNS 则能解析到阿里云的节点；还有人提到，一加的国际社区也屏蔽大陆用户。
发帖人说，一加会明确说明，「小米是偷偷摸摸」。[^60608]
一加国际社区的提示是：「应[相关部门](../../censorship/index.md#有关部门)要求，自2024年5月31日起，中国大陆用户将无法访问海外社区。」[^24466]

## 相关内容

> [!abstract]+ 相关链接
>
> +   [国家反诈中心](../../censorship/国家反诈中心.md)
> +   [回审](../../censorship/回审.md)
> +   [敏感词](../../censorship/敏感词.md)
> +   [工业和信息化部关于开展移动互联网应用程序备案工作的通知](../../rule/工业和信息化部/工业和信息化部关于开展移动互联网应用程序备案工作的通知.md)

> [!abstract]- 相关网页（1）
>
> +   ingbrzy, *[MIUI 13 - MIUI 13 STABLE RELEASE](https://xiaomi.eu/community/threads/miui-13-stable-release.64441/)*, Unofficial Xiaomi European Community, 2022-01-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240703170542/https://xiaomi.eu/community/threads/miui-13-stable-release.64441/)）

[^logo]: *[File:MIUI logo.svg](https://commons.wikimedia.org/wiki/File:MIUI_logo.svg)*, Wikimedia Commons.（参照 2026-12-30）

[^ko797]: Koizumi, 《[MIUI 各版本区别及下载地址](https://blog.minamigo.moe/archives/797)》, Koizumi’s Blog, 2022-04-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220706034340/https://blog.minamigo.moe/archives/797)）

[^wikien]: *[MIUI](https://en.wikipedia.org/wiki/MIUI)*, Wikipedia.（参照 2026-12-30）

[^11519]: 方周, 《[小米MIUI正式停更](https://www.guancha.cn/economy/2026_03_26_811519.shtml)》, 观察者网, 2026-03-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230092458/https://www.guancha.cn/economy/2026_03_26_811519.shtml)）

[^98090]: 付静, 《[接替MIUI! 小米澎湃OS发布 国产手机厂商自研操作系统密集官宣](https://www.cls.cn/detail/1498090)》, 财联社, 2023-10-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230083505/https://www.cls.cn/detail/1498090)）

[^185414]: meredithhan, *[About MIUI 7 China Developer Version Root Permissions Adjustment](http://en.miui.com/thread-185414-1-1.html)*, Xiaomi MIUI Official Forum, 2015-11-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20170514184242/http://en.miui.com/thread-185414-1-1.html)）

[^201477]: meredithhan, *[About Locking Bootloader for Mi Devices: Announcement & Explanation](http://en.miui.com/thread-201477-1-1.html)*, Xiaomi MIUI Official Forum, 2015-12-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20160115082459/http://en.miui.com/thread-201477-1-1.html)）

[^it028]: 望山, 《[加锁也不怕，红米Note 3仍可Root](https://www.ithome.com/0/193/028.htm)》, IT之家, 2015-12-07.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230205091216/https://www.ithome.com/0/193/028.htm)）

[^3367802]: 风起云落, 《[小米手机解锁 Bootloader 教程以及常见问题](http://www.miui.com/forum.php?mod=viewthread&tid=3367802)》, MIUI论坛, 2015-12-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20180419213901/http://www.miui.com/forum.php?mod=viewthread&tid=3367802)）

[^07238]: *[Boot Loader Lock Use Introduction FAQ](https://www.mi.com/uk/support/faq/details/KA-07238/)*, Xiaomi UK.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230090959/https://www.mi.com/uk/support/faq/details/KA-07238/)）

[^202290]: meredithhan, *[Mi Devices Bootloader Unlocking Tutorial & English Unlocking Tool Download](http://en.miui.com/thread-202290-1-1.html)*, Xiaomi MIUI Official Forum, 2015-12-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20160831064633/http://en.miui.com/thread-202290-1-1.html)）

[^208492]: Nanana, *[MIUI 7 China Developer ROM 6.1.14 Full Changelog (Released)](http://en.miui.com/thread-208492-1-1.html)*, Xiaomi MIUI Official Forum, 2016-01-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20170512232421/http://en.miui.com/thread-208492-1-1.html)）

[^620487]: mouyase, 《[喷一喷小米手机 BL 解锁体验](https://www.v2ex.com/t/620487)》, V2EX, 2019-11-18.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20221102003513/https://www.v2ex.com/t/620487)）

[^56427]: 萧老二, 《[如何看待 MIUI 限制 BL 解锁频率为一年两次？](https://www.zhihu.com/question/482232978/answer/2457556427)》, 知乎, 2021-08-24.（参照 2026-12-30, [Archive Today](https://archive.is/hq6Oi)）

[^m1540]: 不靠谱的喵(>^ω^<) \#CatGPT, 《[维护基本可以确定是要收紧 BootLoader 解锁了……](https://t.me/s/MlgmXyysd_bibilailai/1540)》, Telegram, 2023-11-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231109033203/https://t.me/s/MlgmXyysd_bibilailai/1540)）

[^87964]: FirefoxChrome, 《[小米即将收紧 BootLoader 解锁](https://www.v2ex.com/t/987964)》, V2EX, 2023-11-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231102145138/https://www.v2ex.com/t/987964)）

[^m1554]: 不靠谱的喵(>^ω^<) \#CatGPT, 《[后续：有公告了，新政策实装。](https://t.me/s/MlgmXyysd_bibilailai/1554)》, Telegram, 2023-11-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231109110528/https://t.me/s/MlgmXyysd_bibilailai/1554)）

[^89944]: mouyase, 《[小米公布新的 BL 解锁规则了，要求社区等级 5 级以上，申请后 72 小时后可以解锁。](https://v2ex.com/t/989944)》, V2EX, 2023-11-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231109081429/https://v2ex.com/t/989944)）

[^NbBwC]: mouyase, 《[目前基本可以认为小米已经禁止 BL 解锁了](https://www.v2ex.com/t/998253)》, V2EX, 2023-12-07.（参照 2026-12-30, [Archive Today](http://archive.today/2023.12.07-031726/https://www.v2ex.com/t/998253)）附言：存档存于 2023-12-07，不含 12月15日 的回帖。

[^mlgxb]: Jaida Wu, 《[Xiaomi-BootLoader-Questionnaire：小米 BootLoader《解锁资格答题测试》更新记录](https://github.com/MlgmXyysd/Xiaomi-BootLoader-Questionnaire)》, GitHub.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20260916170422/https://github.com/MlgmXyysd/Xiaomi-BootLoader-Questionnaire)）

[^25352]: 汪淼, 《[小米手机 BL 解锁再收紧，获取资格后需 14 天内完成绑定和解锁操作](https://www.ithome.com/0/825/352.htm)》, IT之家, 2025-01-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250117070458/https://www.ithome.com/0/825/352.htm)）

[^28978]: 汪淼, 《[小米手机 BL 解锁申请新增资格审查：近 180 天在小米社区有无违规记录](https://www.ithome.com/0/828/978.htm)》, IT之家, 2025-02-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250206181109/https://www.ithome.com/0/828/978.htm)）

[^45200]: 汪淼, 《[小米社区解锁 BL 申请新增资格审查内容：是否有与 BootLoader 解锁相关的投诉](https://www.ithome.com/0/845/200.htm)》, IT之家, 2025-04-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250414153020/https://www.ithome.com/0/845/200.htm)）

[^32073]: 归泷, 《[小米王乐：解锁 BL 是一把双刃剑，普通用户建议保留官方锁定状态](https://www.ithome.com/0/832/073.htm)》, IT之家, 2025-02-19.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250219114948/https://www.ithome.com/0/832/073.htm)）

[^10g875]: Adam Conway, *[\[Update: Statement released\] MIUI 10 Global Beta 8.7.5 adds anti-rollback protection, downgrading may brick your Redmi Note 5 Pro](https://www.xda-developers.com/miui-10-global-beta-8-7-5-anti-rollback-downgrade-brick-redmi-note-5-pro/)*, XDA Developers, 2018-07-12.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20221006200220/https://www.xda-developers.com/miui-10-global-beta-8-7-5-anti-rollback-downgrade-brick-redmi-note-5-pro/)）

[^115904]: xiaopeng, 《[小米封杀行货手机刷国际版ROM：强刷变砖](https://www.antutu.com/doc/115904.htm)》, 安兔兔, 2018-09-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230204161141/https://www.antutu.com/doc/115904.htm)）

[^3831680]: DinaDuan, *[Important Announcement About Flashing Mi Phones Manufactured by China!](http://en.miui.com/thread-3831680-1-1.html)*, Xiaomi MIUI Official Forum, 2018-09-12.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20180915103715/http://en.miui.com/thread-3831680-1-1.html)）

[^86042]: 小白, 《[小米将禁止国行版和国际版互刷ROM：21款手机“中招”](https://www.ithome.com/0/386/042.htm)》, IT之家, 2018-09-29.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230418091701/https://www.ithome.com/0/386/042.htm)）

[^mgrfot]: Farrukh Ahmad, *[MIUI Global ROM Flashing on These Xiaomi Phones May Brick Your Device](https://www.igeekphone.com/miui-global-rom-flashing-on-these-xiaomi-phones-may-brick-your-device/)*, IGeeKphone China Phone, Tablet PC, VR, RC Drone News, Reviews, 2018-09-29.（参照 2023-02-05, [Internet Archive](https://web.archive.org/web/20210124163828/https://www.igeekphone.com/miui-global-rom-flashing-on-these-xiaomi-phones-may-brick-your-device/)）

[^i2470]: sabpprook, *[Xiaomi cross region flash hacks by sabpprook · Pull Request #2470 · topjohnwu/Magisk](https://github.com/topjohnwu/Magisk/pull/2470)*, GitHub, 2020-02-17.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20261230092225/https://github.com/topjohnwu/Magisk/pull/2470)）

[^05108]: Kacper Skrzypek, 「[Have you tried using Global ROM on CN #Xiaomi device? Probably soon you won't be able to pass the first setup!……](https://x.com/kacskrz/status/1809956388182905108)」, X (formerly Twitter), 2024-07-07.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/57)）

[^00123]: Kacper Skrzypek, 「[@SanGraphic If you meant Xiaomi.eu, it's already patched as we got to know about that today :)](https://x.com/kacskrz/status/1810002087713100123)」, X (formerly Twitter), 2024-07-08.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/81)）

[^82338]: wtdd, 《[小米对 Bootloader (BL) 跨区解锁权限施加了新限制](https://www.v2ex.com/t/1082338)》, V2EX, 2024-10-21.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/96)）

[^xoxXq]: Remik1r3n, 《[不登陆小米账号启用 MIUI 的 ADB 调试（安全设置）和 ADB 应用安装](http://www.bilibili.com/read/cv21517358)》, 哔哩哔哩, 2023-01-31.（参照 2026-12-30, [Archive Today](https://archive.is/xoxXq)）

[^jMtiY]: Guowei Du, *[Do not allow shell to obtain data apk (Ic92fccfe)](https://android-review.googlesource.com/c/platform/system/sepolicy/+/2101015)*, Gerrit Code Review, 2022-05-19.（参照 2026-12-30, [Archive Today](https://archive.ph/jMtiY)）

[^75049]: Kyle Bradshaw, *[Xiaomi wants to put an end to extracting APKs on Android, but Google doesn’t](https://9to5google.com/2022/05/20/xiaomi-wants-to-put-an-end-to-extracting-apks-on-android-but-google-doesnt/)*, 9to5Google, 2022-05-20.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220601075049/https://9to5google.com/2022/05/20/xiaomi-wants-to-put-an-end-to-extracting-apks-on-android-but-google-doesnt/)）

[^23616]: Mishaal Rahman, 「[A Xiaomi engineer submitted a patch to AOSP that would add an SELinux policy blocking the shell user from grabbing APK data files……](https://x.com/MishaalRahman/status/1527702937723621376)」, X (formerly Twitter), 2022-05-21.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220522152159/https://twitter.com/MishaalRahman/status/1527702937723621376)）

[^54685]: MiketsuSmasher, 《[小米工程师向 AOSP 提交了一份禁止用户获取 APK 文件的补丁，后被驳回](https://www.v2ex.com/t/854685)》, V2EX, 2022-05-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220530053613/https://www.v2ex.com/t/854685)）

[^b3059]: 这是你叠的频道, 《[经证实，HyperOS从11月的更新开始，无法停用系统应用](https://t.me/s/BDovo_Channel/3059)》, Telegram, 2023-11-10.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231115071805/https://t.me/s/BDovo_Channel/3059)）

[^50241]: Lawton, 《[小米疑上載政治網站黑名單 香港小米手機測試](https://unwire.hk/2018/04/28/miuiblackurl/mobile-phone/)》, 香港 unwire.hk, 2018-04-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230926150241/https://unwire.hk/2018/04/28/miuiblackurl/mobile-phone/)）

[^01418]: *[blackurl](https://api.browser.miui.com/bsr/update/blackurl)*, miui.com.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20180425101418/https://api.browser.miui.com/bsr/update/blackurl)）

[^eu0zH]: Don Evans, 「[有用户反映，小米直接传输未加密的 url 黑名单……](https://x.com/DonEvansWm/status/994932298159190017)」, X (formerly Twitter), 2018-05-11.（参照 2026-12-30, [Archive Today](https://archive.today/2024.03.05-023204/https://twitter.com/DonEvansWm/status/994932298159190017)）

[^surlc]: 安全网址检测功能介绍：「当访问网站时提交当前网址到服务器检测其安全性」。

[^hw24]: 之后在 2024年8月，华为 HarmonyOS 上也观察到此限制。

[^PMTUe]: ISU-152酱, 《[这一定是小米bug！！！（今日首蚌）](https://www.bilibili.com/video/BV1dR4y1n7EM/)》, 哔哩哔哩, 2021-10-09.（参照 2026-12-30, [Archive Today](https://archive.ph/PMTUe)）

[^env3]: National Cyber Security Centre, *[Assessment of cybersecurity of mobile devices supporting 5G technology sold in Lithuania](https://www.nksc.lt/doc/en/analysis/2021-08-23_5G-CN-analysis_env3.pdf)*, NKSC, 2021-08-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210922130630/https://www.nksc.lt/doc/en/analysis/2021-08-23_5G-CN-analysis_env3.pdf)）

[^52439]: Andrius Sytas, *[Lithuania says throw away Chinese phones due to censorship concerns](https://www.reuters.com/article/lithuania-china-xiaomi/lithuania-says-throw-away-chinese-phones-due-to-censorship-concerns-idUSL8N2QN50T)*, Reuters, 2021-09-21.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210922052439/https://www.reuters.com/article/lithuania-china-xiaomi/lithuania-says-throw-away-chinese-phones-due-to-censorship-concerns-idUSL8N2QN50T)）

[^96099]: 《[立陶宛建议消费者不买并扔掉现有中国手机](https://www.zaobao.com.sg/realtime/china/story20210922-1196099)》, 联合早报, 2021-09-22.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210922051039/https://www.zaobao.com.sg/realtime/china/story20210922-1196099)）

[^26774]: Euronews, *[China's Xiaomi says its devices do not censor users following report from Lithuania](https://uk.news.yahoo.com/chinas-xiaomi-says-devices-not-112826774.html)*, Yahoo News UK, 2021-09-23.（参照 2026-12-30）

[^xsbe]: Adam Conway, *[Xiaomi’s secret blacklist of phrases sounds scary, but it may not be what it seems](https://www.xda-developers.com/xiaomi-secret-blacklist-explained/)*, XDA Developers, 2021-09-23.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20221023083218/https://www.xda-developers.com/xiaomi-secret-blacklist-explained/)）

[^78312]: cda, 「[It appears that the MiAdBlacklistConfig downloader is disabled or geofenced now……](https://x.com/CDA/status/1444355139310178312)」, X (formerly Twitter), 2021-10-03.（参照 2023-02-07, [Internet Archive](https://web.archive.org/web/20211002224512/https://twitter.com/CDA/status/1444355139310178312)）

[^collina]: collina, *[MiAdBlacklistConfig](https://gist.github.com/collina/70248e2206a25e63cd32ef97b429a6d2)*, GitHub Gist, 2021-10-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20211002224615/https://gist.github.com/collina/70248e2206a25e63cd32ef97b429a6d2)）

[^47018]: 國家通訊傳播委員會, 《[NCC檢測在臺灣販售之小米Mi 10T 5G手機發現部分內建軟體的確曾具政治敏感詞彙檢查功能，恐有資訊回傳疑慮，提醒國人重視手機之個資與隱私保護意識](https://www.ncc.gov.tw/chinese/news_detail.aspx?site_content_sn=8&sn_f=47018)》, 國家通訊傳播委員會, 2022-01-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220621003132/https://www.ncc.gov.tw/chinese/news_detail.aspx?site_content_sn=8&sn_f=47018)）

[^92746]: Ronald Matta, *[BSI überprüft Xiaomi Smartphones und findet keine Hinweise auf Zensur und Überwachung](https://www.notebookcheck.com/BSI-ueberprueft-Xiaomi-Smartphones-und-findet-keine-Hinweise-auf-Zensur-und-UEberwachung.592746.0.html)*, Notebookcheck, 2022-01-14.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220114130100/https://www.notebookcheck.com/BSI-ueberprueft-Xiaomi-Smartphones-und-findet-keine-Hinweise-auf-Zensur-und-UEberwachung.592746.0.html)）

[^73478]: 星島網, 《[小米「小愛同學」疑故障 問什麼都答：「中國是當之無愧的民主國家」](https://www.singtao.ca/6373478/2023-09-13/news-小米「小愛同學」疑故障++問什麼都答：「中國是當之無愧的民主國家」/?variant=zh-hk)》, Sing Tao Daily 星島日報加拿大, 2023-09-13.（参照 2023-09-15, [Internet Archive](https://web.archive.org/web/20230914160017/https://www.singtao.ca/6373478/2023-09-13/news-小米「小愛同學」疑故障++問什麼都答：「中國是當之無愧的民主國家」/?variant=zh-hk)）

[^00201]: 既要又要还要, 《[【立此存照】小爱同学“党性发作”重复声明“中国是民主国家”](https://chinadigitaltimes.net/chinese/700201.html)》, 中国数字时代, 2023-09-14.（参照 2023-09-14, [Internet Archive](https://web.archive.org/web/20230914160019/https://chinadigitaltimes.net/chinese/700201.html)）

[^fx5Aw]: 马赛骡李皮, 「[小爱同学故障，@美联社 闻香而来。好在群友立场坚定，绝不给当枪使［二哈（表情）］](https://weibo.com/1044632102/Njgdfx5Aw)」, 新浪微博, 2023-09-14.（参照 2026-12-30, [Archive Today](http://archive.today/2023.09.14-082120/https://weibo.com/1044632102/Njgdfx5Aw)）

[^81933]: 「[微博搜索小爱同学](https://s.weibo.com/weibo?q=小爱同学)」, 新浪微博, 2023-09-14.（参照 2026-12-30, [Archive Today](http://archive.today/2023.09.14-081933/https://s.weibo.com/weibo?q=小爱同学)）

[^53659]: chanwang, 《[如果一个手机厂商连手机设置名称都要审核你还会买吗？](https://www.v2ex.com/t/1053659)》, V2EX／[水深火热](../../website/V2EX.md#水深火热), 2024-06-30.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/85)）

[^94144]: realme UI, 《[240622系统更新日志：真我 V50&真我 V50s 14.0.0.105已开始发布](https://www.realmebbs.com/post-details/1802979521017094144)》, realme 真我社区, 2024-06-18.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630081852/https://www.realmebbs.com/post-details/1802979521017094144)）

[^44672]: realme UI, 《[240625系统更新日志：真我11 pro&真我11 pro+ 14.0.0.800已开始发布](https://www.realmebbs.com/post-details/1803364922953244672)》, realme 真我社区, 2024-06-19.（参照 2026-12-30）

[^02528]: realme UI, 《[240627系统更新日志：真我GT5 Pro 14.0.0.704已开始发布](https://www.realmebbs.com/post-details/1803339592142102528)》, realme 真我社区, 2024-06-19.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630081951/https://www.realmebbs.com/post-details/1803339592142102528)）

[^81024]: realme UI, 《[240621系统更新日志：真我GT Neo5 SE 14.0.0.800已开始发布](https://www.realmebbs.com/post-details/1804034862148481024)》, realme 真我社区, 2024-06-21.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630082117/https://www.realmebbs.com/post-details/1804034862148481024)）

[^38560]: realme UI, 《[240622系统更新日志：真我GT2 14.0.0.804已开始发布](https://www.realmebbs.com/post-details/1803959365183938560)》, realme 真我社区, 2024-06-21.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630082126/https://www.realmebbs.com/post-details/1803959365183938560)）

[^98400]: realme UI, 《[240624系统更新日志：真我GT Neo3&真我GT Neo3 150W&火影定制版 14.0.0.701已开始发布](https://www.realmebbs.com/post-details/1805122057911398400)》, realme 真我社区, 2024-06-24.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630082134/https://www.realmebbs.com/post-details/1805122057911398400)）

[^74912]: realme UI, 《[240625系统更新日志：真我GT 5G 14.0.0.701已开始发布](https://www.realmebbs.com/post-details/1805403612219174912)》, realme 真我社区, 2024-06-25.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630083101/https://www.realmebbs.com/post-details/1805403612219174912)）

[^89696]: realme UI, 《[240626系统更新日志：真我GT Neo5&真我GT Neo5 240W 14.0.0.801已开始发布](https://www.realmebbs.com/post-details/1805876852376989696)》, realme 真我社区, 2024-06-26.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630082320/https://www.realmebbs.com/post-details/1805876852376989696)）

[^56256]: realme UI, 《[240628系统更新日志：真我GT 大师探索版 14.0.0.702已开始发布](https://www.realmebbs.com/post-details/1806262264085856256)》, realme 真我社区, 2024-06-27.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630082247/https://www.realmebbs.com/post-details/1806262264085856256)）

[^05184]: realme UI, 《[240628系统更新日志：真我GT2 pro 14.0.0.801已开始发布](https://www.realmebbs.com/post-details/1806248158071005184)》, realme 真我社区, 2024-06-27.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630083317/https://www.realmebbs.com/post-details/1806248158071005184)）

[^64256]: realme UI, 《[240628系统更新日志：真我GT2大师探索版 14.0.0.801已开始发布](https://www.realmebbs.com/post-details/1806248378842464256)》, realme 真我社区, 2024-06-27.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630085019/https://www.realmebbs.com/post-details/1806248378842464256)）

[^43488]: realme UI, 《[240628系统更新日志：真我GT5、真我GT5 240W 14.0.0.800已开始发布](https://www.realmebbs.com/post-details/1806239815604543488)》, realme 真我社区, 2024-06-27.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630084000/https://www.realmebbs.com/post-details/1806239815604543488)）

[^08416]: realme UI, 《[240628系统更新日志：真我Q5 Pro 14.0.0.702已开始发布](https://www.realmebbs.com/post-details/1806262492318908416)》, realme 真我社区, 2024-06-27.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630083844/https://www.realmebbs.com/post-details/1806262492318908416)）

[^10592]: realme UI, 《[240629系统更新日志：真我GT Neo6 SE 14.0.1.608已开始发布](https://www.realmebbs.com/post-details/1806594110220910592)》, realme 真我社区, 2024-06-28.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240630083917/https://www.realmebbs.com/post-details/1806594110220910592)）

[^08909]: 李老师不是你老师, 「[网友投稿](https://x.com/whyyoutouzhele/status/1812118888127008909)」, X (formerly Twitter), 2024-07-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240804095414/https://nitter.privacydev.net/whyyoutouzhele/status/1812118888127008909)）

[^26111]: Sofia Ferreira Santos, *[Russian student jailed for pro-Ukraine wi-fi name](https://www.bbc.com/news/world-europe-68526111)*, BBC, 2024-03-09.（参照 2024-06-30, [Internet Archive](https://web.archive.org/web/20240310002413/https://www.bbc.com/news/world-europe-68526111)）

[^06003]: Дарья Колесниченко, *[Студента МГУ, который назвал сеть Wi-Fi Slava Ukraine, отчислили](https://nv.ua/world/countries/v-mgu-student-nazval-set-wi-fi-v-obshchezhitii-slava-ukraine-ego-otchislili-novosti-rossii-50406003.html)*, The New Voice of Ukraine, 2024-04-01.（参照 2024-06-30）

[^EC908]: 刘育良, 《[用中国手机的代价 连AI修图都强制你爱祖国](https://nextapple.com.sg/international/20241130/9ED770507820627FC6F2968002BEC908)》, 壹蘋新聞網, 2024-11-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250327135252/https://nextapple.com.sg/international/20241130/9ED770507820627FC6F2968002BEC908)）

[^technews]: 林妤柔, 《[華為手機「強制愛國」！ AI 修圖無法移除中國五星旗](https://technews.tw/2024/12/02/huawei-china-flag/)》, 科技新報, 2024-12-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20241204132137/https://technews.tw/2024/12/02/huawei-china-flag/)）

[^apkbl]: maolaohei, 《[小米 10 在 MIUI20.8.3 加入了应用黑名单](https://www.v2ex.com/t/695575)》, V2EX, 2020-08-04.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210627105718/https://www.v2ex.com/t/695575)）

[^bllt]: *[Xm9iatpt](https://pastebin.com/Xm9iatpt)*, Pastebin, 2020-08-04.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210627105639/https://pastebin.com/Xm9iatpt)）

[^nytj0k]: SF_kira, 《[小米手机禁止VPN软件安装](https://old.reddit.com/r/China_irl/comments/nytj0k/小米手机禁止vpn软件安装/)》, Reddit／r/China_irl, 2021-06-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210614080104/https://old.reddit.com/r/China_irl/comments/nytj0k/小米手机禁止vpn软件安装/)）

[^nyrwf5]: UMP45XHK416, 《[小米手机大陆MIUI系统开始封锁VPN软件！](https://old.reddit.com/r/China_irl/comments/nyrwf5/小米手机大陆miui系统开始封锁vpn软件/)》, Reddit／r/China_irl, 2021-06-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210616124155/https://old.reddit.com/r/China_irl/comments/nyrwf5/小米手机大陆miui系统开始封锁vpn软件/)）

[^114760]: IT之家, 《[小米 MIUI 13 全链路反诈功能与国家反诈中心合作，避免用户损失](https://www.sohu.com/a/514045049_114760)》, 2022-01-03.（参照 2022-08-16, [Internet Archive](https://web.archive.org/web/20220816085636/https://www.sohu.com/a/514045049_114760)）

[^96995]: 汪淼, 《[小米官方人员：MIUI 13 没有内置国家反诈中心 App](https://www.ithome.com/0/596/995.htm)》, IT之家, 2022-01-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220106043551/https://www.ithome.com/0/596/995.htm)）

[^32meu]: wangzn2016, 「[酷安上面都看到了吧，隐私保护和gj反诈app联合合作……](https://weibo.com/6548603699/L87kM6xht)」, 新浪微博, 2021-12-28.（参照 2026-12-30, [Archive Today](https://archive.is/32meu)）附言：原微博已删除。

[^641945]: Orjon, *[MIUI 13 - 21.12.29/30 - First MIUI 13](https://xiaomi.eu/community/threads/21-12-29-30-first-miui-13.64404/#post-641945)*, Xiaomi European Community, 2021-12-30.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20221006120430/https://xiaomi.eu/community/threads/21-12-29-30-first-miui-13.64404/#post-641945)）

[^2298720242]: 知乎用户2jT2Ug, 《[如何评价 MIUI 13 可能内置反诈系统，有什么影响？](https://www.zhihu.com/question/509458835/answer/2298720242)》, 知乎, 2022-01-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220816085614/https://www.zhihu.com/question/509458835/answer/2298720242)）

[^6lKCJ]: 爱睡觉的乐乐, 《[听说miui13内置国家反诈骗中心app，看上去这是我最后一个小米手机了，而且还是永不升级 😂😂](https://weibo.com/1229559082/L9vKRt6No)》, 新浪微博, 2022-01-06.（参照 2026-12-30, [Archive Today](https://archive.ph/6lKCJ)）

[^30712]: preach, 《[MIUI 13 抓包，安装上传 经纬度+包名 小米用户来看看 fromtw](https://www.v2ex.com/t/830712)》, V2EX, 2022-01-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20220924053537/https://www.v2ex.com/t/830712)）

[^912395]: valderlight, 《[听说国产安卓机全部统一内置了反诈？](https://www.v2ex.com/t/912395?p=2#r_12637855)》, V2EX, 2023-02-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230202141303/https://www.v2ex.com/t/912395?p=2#r_12637855)）

[^aad]: MinaMichita, *[AntiAntiDefraud](https://github.com/MinaMichita/AntiAntiDefraud)*, GitHub.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230201125331/https://github.com/MinaMichita/AntiAntiDefraud)）

[^68146]: Cveronica, *[Report that MIUI EU sends private data to China](https://xiaomi.eu/community/threads/report-that-miui-eu-sends-private-data-to-china.68146/)*, Xiaomi European Community, 2023-02-04.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230206043717/https://xiaomi.eu/community/threads/report-that-miui-eu-sends-private-data-to-china.68146/)）

[^dns617]: LoopDNS资讯播报, 《[Xiaomi.eu 开发人员在社区中回应](https://t.me/s/DNSPODT/617)》, Telegram, 2023-02-06.（参照 2023-02-06, [Internet Archive](https://web.archive.org/web/20230206063317/https://t.me/s/DNSPODT/617)）

[^60313]: Takizawa, 《[MIUI 反诈实锤](https://www.v2ex.com/t/960313)》, V2EX, 2023-07-27.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231030070224/https://www.v2ex.com/t/960313)）

[^04257]: zhangyu33159, 《[小米 MIUI14 应该会把已安装应用信息上传到反诈中心](https://www.v2ex.com/t/1004257)》, V2EX／[水深火热](../../website/V2EX.md#水深火热), 2023-12-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20231228201651/https://www.v2ex.com/t/1004257)）

[^19009]: Slice1129, 《[大早上被叔叔电话问候了](https://www.v2ex.com/t/1119009)》, V2EX／[水深火热](../../website/V2EX.md#水深火热), 2025-03-17.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/77)）

[^63610]: unshiliu, 《[小米手机无法更新 telegram 了](https://v2ex.com/t/963610)》, V2EX, 2023-08-09.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230809064733/https://v2ex.com/t/963610)）

[^xEPq6]: flik, 《[不得为未履行备案手续的 APP 提供网络接入、分发、预置等服务。这个要怎么实现啊](https://www.v2ex.com/t/964070)》, V2EX, 2023-08-10.（参照 2026-12-30, [Archive Today](https://archive.is/xEPq6)）附言：邮件截图在 haha512 的回帖里。

[^24966]: 快科技, 《[中国人喜欢用隐私换取便利？小米：隐私保护没有国界](https://mp.ofweek.com/iot/a645693724966)》, 维科网/维科号, 2020-07-02.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230811083347/https://mp.ofweek.com/iot/a645693724966)）

[^69057]: 缪特_, 「[安装未知应用权限，每张SIM卡拥有一定次数的限制，超限后无法申请该权限……](https://weibo.com/7871463520/5044565540869057 "需登录微博查看"){.login-required}」, 新浪微博, 2024-06-12.（参照 2024-06-16）

[^77805]: 帐号已注销, 《[小米sim卡申请次数超限怎么解决不能安装外来应用](https://zhidao.baidu.com/question/653878789477177805.html)》, 百度知道, 2019-01-21.（参照 2024-06-16, [Internet Archive](https://web.archive.org/web/20240615081631/https://zhidao.baidu.com/question/653878789477177805.html)）

[^xdabr]: Aamir Siddiqui, *[Researchers accuse Xiaomi web browsers of collecting browsing data](https://www.xda-developers.com/xiaomi-mi-web-browser-pro-mint-collecting-browsing-data-incognito-mode/)*, XDA Developers, 2020-05-01.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20200522055849/https://www.xda-developers.com/xiaomi-mi-web-browser-pro-mint-collecting-browsing-data-incognito-mode/)）

[^748635]: uiuiwee, 《[MIUI 的权限使用统计把学 Xi 强国屏蔽了？](https://v2ex.com/t/748635)》, V2EX, 2021-01-26.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20210326235940/https://v2ex.com/t/748635)）

[^is712]: 1phalley, 《[小米9故意内置隐藏的114DNS污染了路由器海外DNS解析结果 · Issue #712 · pymumu/smartdns](https://github.com/pymumu/smartdns/issues/712)》, GitHub, 2021-04-06.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240626073905/https://github.com/pymumu/smartdns/issues/712)）

[^51822]: loa13368, 《[安卓手机内置的 ipv6 DNS 会污染 opwrt 旁路由的 DNS，访问不了谷歌](https://v2ex.com/t/1051822)》, V2EX, 2024-06-23.（参照 2024-06-26, [Internet Archive](https://web.archive.org/web/20240623085037/https://v2ex.com/t/1051822)）

[^bP2vS]: llccd, 「[小米手机设置不存在的 DNS 仍然可以解析域名，反编译发现 MIUI 会自动添加 DNS……](https://x.com/gNodeB/status/1500500166549327877)」, X (formerly Twitter), 2022-03-06.（参照 2026-12-30, [Archive Today](https://archive.today/2024.06.26-103518/https://x.com/gNodeB/status/1500500166549327877)）

[^26785]: ESXi, 《[维沃vivo OriginOS安卓系统强制在系统夹带114 DNS导致网络卡顿](https://www.txrjy.com/thread-1326785-1-1.html "需登录通信人家园查看"){.login-required}》, 运营商·运营人 - 通信人家园 - Powered by C114, 2024-04-10.（参照 2024-06-26）

[^80960]: webdisk, 《[请问怎么能关掉 OPPO 手机自带系统的内置的额外 DNS 呢](https://www.v2ex.com/t/580960)》, V2EX, 2019-07-08.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20250224111533/https://v2ex.com/t/580960)）

[^29656]: ESXi, 《[vivo维沃夹带114 DNS,工信部答复结果.](https://www.txrjy.com/thread-1329656-1-1.html "需登录通信人家园查看"){.login-required}》, 运营商·运营人 - 通信人家园 - Powered by C114, 2024-04-28.（参照 2024-06-26）

[^it103]: 沧海, 《[MIUI发公告：中国台湾/香港MIUI论坛7月1日起停止运营](https://www.ithome.com/0/428/103.htm)》, IT之家, 2019-06-13.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20200924042706/https://www.ithome.com/0/428/103.htm)）

[^it413]: 沧海, 《[小米应用商店下架MIUI论坛，原因未知](https://www.ithome.com/0/437/413.htm)》, IT之家, 2019-08-05.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230205112253/https://www.ithome.com/0/437/413.htm)）

[^910385]: 《[米都社区改成什么(米市街社区在哪里)](https://159.75.224.178/fangchan/910385.html)》, 百科知识分享, 2023-01-11.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20230205120058/https://159.75.224.178/fangchan/910385.html)）

[^04632]: 匿名用户, 《[为什么MIUI论坛删除（屏蔽）了大量的内容？](https://www.zhihu.com/question/347404632)》, 知乎, 2019-09-23.（参照 2026-12-30, [Archive Today](https://archive.is/iMQoj)）

[^99586]: harlfIndoorsy, 《[MIUI 国际站屏蔽了大陆访问？](https://www.v2ex.com/t/899586 "需登录 V2EX 查看"){.login-required}》, V2EX, 2022-12-02.（参照 2026-12-30, [Telegram 转存](https://t.me/ggame_archive/79)）附言：未登录时会被重定向到 V2EX 主页。

[^60608]: Skymnana, 《[小米全球社区屏蔽中国 DNS](https://www.v2ex.com/t/1060608)》, V2EX, 2024-07-28.（参照 2026-12-30, [Internet Archive](https://web.archive.org/web/20240728044200/https://www.v2ex.com/t/1060608)）

[^24466]: 花贝, 「[应相关部门要求，自2024年5月31日起，中国大陆用户将无法访问海外社区……](https://x.com/0xBCD18E/status/1796630096884924466)」, X (formerly Twitter), 2024-06-01.（参照 2024-09-05, [Internet Archive](https://web.archive.org/web/20240905100151/https://nitter.privacydev.net/0xBCD18E/status/1796630096884924466)）

[^policies]: 《[GitHub - chosenecho/bootloader-unlock-policies: 中国大陆手机厂商的引导程序解锁政策与公开理由（2018—2026）](https://github.com/chosenecho/bootloader-unlock-policies)》, GitHub.（参照 2027-01-01, [Internet Archive](https://web.archive.org/web/20270101112405/https://github.com/chosenecho/bootloader-unlock-policies)）
