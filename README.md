# 三星 Galaxy S26 Ultra（`SM-S9480`）国行 `CHC` 转港版 `TGY` 完整时间轴与工具归档

> 一次**完整、可复现、零数据丢失、已彻底脱敏**的实战记录：从刷前评估与工具排障、双备份、港版五件套线刷、断网绕过向导、One UI 9.0 + Google/Gemini 生态调优、ADB 零重复补漏，一直到 Clash Meta DNS 污染踩坑与港版原生 FCM 推送验收。
> 合并自实战全程对话与 `s26.md`（14:53–15:35 问答排查记录），所有重叠问题已去重归并。

[![Platform](https://img.shields.io/badge/Device-Galaxy%20S26%20Ultra%20(SM--S9480)-1428A0?style=flat-square)](#)
[![Firmware](https://img.shields.io/badge/Firmware-CHC%20U6%20%E2%86%92%20TGY%20S9480ZHS6BZL3-0B8043?style=flat-square)](#)
[![Knox](https://img.shields.io/badge/Knox-0x0%20(Official%20Firmware)-2EA44F?style=flat-square)](#)
[![Releases](https://img.shields.io/badge/Releases-7%20Chronological%20Stages-0969DA?style=flat-square)](../../releases)

---

## 全流程时间轴一览

```mermaid
flowchart LR
    S1["01 准备与工具<br/>09:58-11:46"] --> S2["02 双重全量备份<br/>11:24-12:35"]
    S2 --> S3["03 固件校验与线刷<br/>12:35-13:12"]
    S3 --> S4["04 断网向导与恢复<br/>13:12-14:50"]
    S4 --> S5["05 AI/Knox/账号生态<br/>14:53-15:40"]
    S5 --> S6["06 ADB补漏与省电<br/>15:41-15:56"]
    S6 --> S7["07 Clash DNS/FCM验收<br/>15:56-16:15"]
```

---

## 7 个时间段分期发布（GitHub Releases）

每个时间段独立打包为一个 Release，附带该阶段用到的文档、自动化脚本与合法可分发的工具包：

| 阶段 | 时间段（UTC+8） | Release 标签 | 包含内容与工具资产 | 文档链接 |
| :---: | :--- | :--- | :--- | :--- |
| **01** | `09:58 – 11:46` | [`v01-prep-and-tools`](../../releases/tag/v01-prep-and-tools) | `platform-tools` v37.0.3、Samsung USB Driver、`samloader-rs` v3.0.0、`Bifrost` v2.1.4、阶段指南 | [01-prep-and-tools.md](docs/01-prep-and-tools.md) |
| **02** | `11:24 – 12:35` | [`v02-dual-backup`](../../releases/tag/v02-dual-backup) | `adb_tar_backup.py`、`export_device_lists.ps1`、双备份指南 | [02-dual-backup.md](docs/02-dual-backup.md) |
| **03** | `12:35 – 13:12` | [`v03-firmware-and-odin-flash`](../../releases/tag/v03-firmware-and-odin-flash) | `Odin3_v3.14.1_3B_PatcheD.zip`、`download_verify_tgy.ps1`、线刷指南 | [03-firmware-and-odin-flash.md](docs/03-firmware-and-odin-flash.md) |
| **04** | `13:12 – 14:50` | [`v04-offline-setup-and-restore`](../../releases/tag/v04-offline-setup-and-restore) | 断网拔卡跳过向导与 Smart Switch 44.34 GB 恢复指南 | [04-offline-setup-and-restore.md](docs/04-offline-setup-and-restore.md) |
| **05** | `14:53 – 15:40` | [`v05-tgy-ecosystem-ai-knox`](../../releases/tag/v05-tgy-ecosystem-ai-knox) | 港版新应用、Gemini/侧键/Voice Match、保修、Knox、账号生态（合并 `s26.md` 12 项） | [05-tgy-ecosystem-ai-knox.md](docs/05-tgy-ecosystem-ai-knox.md) |
| **06** | `15:41 – 15:56` | [`v06-adb-diff-restore-and-battery`](../../releases/tag/v06-adb-diff-restore-and-battery) | `adb_diff_restore.py`、`apply_battery_tiers.ps1`、ADB 补漏与三档省电指南 | [06-adb-diff-restore-and-battery.md](docs/06-adb-diff-restore-and-battery.md) |
| **07** | `15:56 – 16:15` | [`v07-clash-dns-fcm-verification`](../../releases/tag/v07-clash-dns-fcm-verification) | `verify_fcm_dns.ps1`、CMFA 参考配置、完整 `TIMELINE.md`、DNS/FCM 实测指南 | [07-clash-dns-fcm-verification.md](docs/07-clash-dns-fcm-verification.md) |

> 完整一页版合并时间轴：[docs/TIMELINE.md](docs/TIMELINE.md)

---

## 联网 / 断网 / 代理状态全景表

| 阶段 | 手机端网络要求 | 电脑端网络要求 | 关键提醒 |
| :---: | :--- | :--- | :--- |
| **01 准备工具** | 无需 | **联网**（部分需海外网络/浏览器） | 切勿插 USB 2.0 扩展坞，直连主板 USB 3.0 |
| **02 双重备份** | **局域网 Wi-Fi**（微信）+ 核对云同步 | 同局域网 Wi-Fi | 备份完成刷机前勿在备用机登录微信 |
| **03 下载与线刷** | 下载时无关；**刷机为 Download Mode 离线** | 下载**联网**；刷机无需 | **必须退账号 + 关锁屏 + 选 `CSC_OZS`** |
| **04 开机与恢复** | **开机向导必须彻底断网（临时弹出 SIM 卡托）** → 进桌面后连 Wi-Fi 更新换机助手 | 无需 | 电脑传完 100% 后手机仍需整理安装约 5～15 分钟 |
| **05 生态与 AI** | 调 Google/Gemini/相册 **开海外代理（非香港节点）**；查大陆三星 Pass **临时关代理直连** | 无需 | `Samsung News` 会查 SIM 卡地区，开全局也报 400 |
| **06 ADB 补漏** | USB 3.0 有线连接即可 | 无需 | 需重新开 USB 调试并点允许授权 |
| **07 DNS/FCM** | **Wi-Fi + Clash 代理开启** | USB 3.0 ADB 诊断 | **`DNS → 策略` 务必保持 `不修改`** |

---

## 工具下载、官方链接与 SHA-256 校验值

| 文件名 | 版本 / 大小 | 所属 Release | 官方原始链接 | SHA-256 |
| :--- | :--- | :---: | :--- | :--- |
| `platform-tools-v37.0.3-win.zip` | v37.0.3 / 7.81 MB | `v01` | [Google Android](https://developer.android.com/tools/releases/platform-tools) | `1E5EC9078CC8CDAB85D8D9205F26AEB591E628071520E5A8DBE17432EBA42BA0` |
| `SAMSUNG_USB_Driver_for_Mobile_Phones.exe` | v1.9.9.0 / 31.28 MB | `v01` | [Samsung Developers](https://developer.samsung.com/android-usb-driver) | `19FAACA58D4E5FF44730C968FCA2217EEA96779C1C52BA5D4C1AF4307A80B9C1` |
| `samloader-rs-v3.0.0-win.zip` | v3.0.0 / 1.80 MB | `v01` | [topjohnwu/samloader-rs](https://github.com/topjohnwu/samloader-rs/releases) | `33D7142C4CFA9ADFDF57CFF1D77A5304D4795FC505AB0DB127367E481C78BD4D` |
| `Bifrost-v2.1.4-win.zip` | v2.1.4 / 105.68 MB | `v01` | [zacharee/SamloaderKotlin](https://github.com/zacharee/SamloaderKotlin/releases) | `DEC7BD91C48466661BDA071E8F13DBF80B92AFD2336BE66A99E36DD66649F61B` |
| `Odin3_v3.14.1_3B_PatcheD.zip` | v3.14.1_3B / 1.34 MB | `v03` | [SamFW Odin](https://samfw.com/blog/download-odin-all-version) | `AAAF67F654F8FA28806B70BB49A188A7D8048B46CBEE637C80E91F01BC8EDE28` |
| **Samsung Smart Switch PC** | v5.0.54.0 | — | [Microsoft Store](https://apps.microsoft.com/detail/9NH4F7J77CPD) | 推荐直接从微软商店获取最新版 |
| **港版 `TGY` 五件套固件** | `S9480ZHS6BZL3` / 20.33 GB | — | [SamFw SM-S9480/TGY](https://samfw.com/firmware/SM-S9480/TGY) | 体积超 GitHub 2 GB 限制，请用 `samloader-rs` 下载 |

---

## 13 个真实踩坑与秒解速查表

| # | 现象 | 原因 | 一句话解法 |
| :---: | :--- | :--- | :--- |
| 1 | USB 频繁断连 | 经由 USB 2.0 扩展坞 | 改为直插电脑主板原生 USB 3.0 口 |
| 2 | 2024 旧版 Smart Switch 卡 0% | 旧版更新器失效 | 改用微软商店新版 v5.0.54.0 |
| 3 | 微软商店安装报 `0x80073d21` | 默认应用盘设在 `D:` | 临时改为 `C:` 装完再改回 `D:` |
| 4 | 新版 Smart Switch 首次运行卡死 / `Error 1500` | `SSSetup.msi` 还原点挂起 21s | 杀 `msiexec` 后加 `MSIFASTINSTALL=7` 安装 |
| 5 | PowerShell `adb pull /` 误操作 | 单行结果未转数组导致 `[0]` 取 `'/'` | 强制 `@(...)` 并过滤 `/*.apk` |
| 6 | Windows `adb pull` 中文路径失败 | PowerShell CP936 (GBK) 编码限制 | 改用 `scripts/adb_tar_backup.py` 流式拉取 |
| 7 | One UI 8/9 蓝屏 `[Reboot Device - D2]` | 进下载模式前未关锁屏密码 | 强启后设「不锁屏」，关机再进 |
| 8 | Odin3 `AP` 槽位载入后「未响应」 | 校验 19.9 GB MD5（正常现象） | 静等 1～3 分钟，切勿强关 |
| 9 | 跳过 Wi-Fi 后仍卡「正在準備你的手機」 | 内地 5G SIM 卡触发 Google 验证 | 临时轻微弹出 SIM 卡托彻底断网 |
| 10 | 电脑 100% 后手机显示「整理数据 30 分钟」 | 本地解包安装 108 个 App + 建索引 | 保持 Wi-Fi 静置 5～15 分钟即可 |
| 11 | `Samsung Pass` 变简体「暂时不可用」 | 大陆三星账号跨区隔离（非 Knox 熔断） | 改用 Google 密码管理工具作为默认自动填充 |
| 12 | `adb shell -T tar -xf -` 管道报错 | Android toybox `tar` seek 兼容问题 | 改用纯英文临时 tar + `adb push` 解压并清理 |
| 13 | Clash `DNS → 策略 = 强制启用` 打不开 Google | 顶掉机场防污染 DNS（`104.244.42.197`） | 改回 `不修改`，保持「允许应用绕过 VPN」开启 |

---

## Knox 不熔断三条红线 & 保修说明

1. **只刷三星官方签名固件**（`BL` / `AP` / `CP` / `CSC_OZS`）；
2. **绝不解锁 Bootloader（BL 锁）**；
3. **不刷第三方 Recovery、不 Root**。

满足以上三条，Knox 保持 **`0x0`**，付费维修与官方换电池不受影响；若在 1 年免费包修期内送修，建议先刷回国行官方系统。

---

## 仓库目录结构

```text
samsung-s26-ultra-chc-to-tgy-guide/
├── README.md                                  # 项目主页（本文件）
├── LICENSE                                    # MIT 协议（文档与脚本）
├── docs/
│   ├── TIMELINE.md                            # 合并去重完整时间轴总览
│   ├── 01-prep-and-tools.md                   # 阶段 01：评估、目录、工具与 Smart Switch 排障
│   ├── 02-dual-backup.md                      # 阶段 02：双重全量备份
│   ├── 03-firmware-and-odin-flash.md          # 阶段 03：固件校验与 Odin3 线刷
│   ├── 04-offline-setup-and-restore.md        # 阶段 04：断网向导与 Smart Switch 恢复
│   ├── 05-tgy-ecosystem-ai-knox.md            # 阶段 05：港版 AI/Knox/账号生态（合并 s26.md）
│   ├── 06-adb-diff-restore-and-battery.md     # 阶段 06：ADB 补漏与三档省电
│   └── 07-clash-dns-fcm-verification.md       # 阶段 07：Clash DNS 踩坑与 FCM 验收
├── scripts/
│   ├── adb_tar_backup.py                      # UTF-8 tar 流式全量备份脚本
│   ├── adb_diff_restore.py                    # 零重复差量补回脚本
│   ├── export_device_lists.ps1                # 导出已装/精简应用包名列表
│   ├── download_verify_tgy.ps1                # samloader-rs 查询/下载/校验辅助脚本
│   ├── apply_battery_tiers.ps1                # 三档省电与推送白名单脚本
│   └── verify_fcm_dns.ps1                     # 港版/VPN/IPv6/DNS/FCM 一键诊断脚本
└── configs/
    ├── cmfa-fake-ip-filter.txt                # CMFA Fake-IP 过滤器参考清单
    └── cmfa-fcm-template.yaml                 # CMFA FCM 防断连参考 YAML 模板
```

---

## 隐私脱敏说明 & 免责声明

* 本公开仓库及全部 7 个 Release **已彻底移除所有个人隐私信息**（包括个人姓名、本机用户名路径、邮箱、设备序列号、IMEI、Wi-Fi SSID、局域网 IP、MAC 地址、私人文件夹与书名、Clash 订阅二维码、个人应用列表与备份数据）。
* 刷机存在一定风险，**操作前务必做好双重备份并核对机型与 Binary/Bit 版本**；本文仅作经验记录与技术交流，不对因操作失误造成的数据丢失或设备故障承担责任。
* GitHub Releases 中附带的第三方工具（Google `platform-tools`、Samsung USB Driver、`samloader-rs`、`Bifrost`、`Odin3`）版权归各自作者/机构所有，遵循其原始许可条款。
