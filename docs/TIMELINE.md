# 三星 Galaxy S26 Ultra 国行（CHC）转港版（TGY）完整时间轴总览

> **日期**：`2026-12-22`（UTC+8，全程约 6 小时 15 分钟）
> **机型与固件**：`SM-S9480` · 原 `CHC`（`U6`）→ 目标港版 `TGY`（`S9480ZHS6BZL3` / `OZS`，Android 17 / One UI 9.0，**Knox `0x0`**）
> **说明**：本表完整合并了刷机实操记录与 `s26.md`（14:53–15:35）的问答排障内容，重叠部分已合并去重，并已清除全部个人信息。

---

## 全流程 7 阶段总表

| 阶段 | 时间段（UTC+8） | 对应 Release | 网络状态 | 核心动作 | 遇到的问题与最终解法 | 详情文档 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | `09:58 – 11:46` | `v01-prep-and-tools` | 联网 + USB 调试 | 评估 CHC/TGY 利弊、规划 `D:\Samsung` 目录、下载 ADB / 驱动 / `samloader-rs` / `Bifrost` / 商店版 Smart Switch | 扩展坞断连→改插主板 USB 3.0；旧版 Smart Switch 卡 0%→换商店版 v5.0.54.0；`0x80073d21`→临时改应用盘至 `C:`；`SSSetup.msi` 超时→加 `MSIFASTINSTALL=7` | [01-prep-and-tools.md](01-prep-and-tools.md) |
| **02** | `11:24 – 12:35` | `v02-dual-backup` | 局域网 Wi-Fi + 联网核对云端 + USB 3.0 | 保存 Clash 二维码、核对 Google 2FA/密码云同步、PC 微信全量备份、Smart Switch 备份（44.34 GB / 85 类）、ADB `/sdcard/` 备份（17.29 GB / 1,966 文件）与清单导出 | PowerShell 单字符串索引 Bug→改 `@(...)`；CP936 下 `adb pull` 中文报错→改用 Python UTF-8 tar 流式拉取，0 错误 | [02-dual-backup.md](02-dual-backup.md) |
| **03** | `12:35 – 13:12` | `v03-firmware-and-odin-flash` | 下载需联网 / 刷机断网直连 USB 3.0 | `samloader-rs` 下载并 MD5 校验港版五件套（20.33 GB）、退 Google 与三星账号、关锁屏、Odin3 四槽位选 `CSC_OZS` 线刷 | `[Reboot Device - D2]` 蓝屏拦截→关锁屏再进；误把 `CP` 放进 `AP`→`Start` 前核对纠正；`AP` 哈希校验「未响应」1～3 分钟属正常；**`08:15` 绿灯 `PASS!`** | [03-firmware-and-odin-flash.md](03-firmware-and-odin-flash.md) |
| **04** | `13:12 – 14:50` | `v04-offline-setup-and-restore` | **向导彻底断网** → 更新换机助手连 Wi-Fi → 有线恢复 | 跳过向导进港版桌面、关自动封锁、更新手机版 Smart Switch、有线恢复 44.34 GB 备份（连主题/80% 电池保护/Clash 订阅/微信记录全带回）、重设锁屏密码 | 插内地 SIM 卡触发 Google 验证转圈→临时弹出卡托离线跳过；电脑 100% 后手机显示「整理数据 30 分钟」→实为静默装 108 个 App + 建索引 | [04-offline-setup-and-restore.md](04-offline-setup-and-restore.md) |
| **05** | `14:53 – 15:40` | `v05-tgy-ecosystem-ai-knox` | 开海外代理调 Google/AI；查三星账号可直连 | 识别港版新预装、Bixby/Gemini 共存与侧键映射、相册同步与 Voice Match 排查、保修政策、STK 图标、Knox 排查、切换 Google 密码管理工具（合并 `s26.md` 12 项） | `Samsung Pass` 变简体「智能密码管家 暂时不可用」→定位为大陆三星账号跨区隔离而非 Knox 熔断；确立「三星硬件 + Google 生态」方案 | [05-tgy-ecosystem-ai-knox.md](05-tgy-ecosystem-ai-knox.md) |
| **06** | `15:41 – 15:56` | `v06-adb-diff-restore-and-battery` | USB 3.0 有线 ADB | 验证 `TGY` + `S9480ZHS6BZL3`、核对 151/166 应用、零重复差量补回 118 个遗漏文件（1.31 GB）、恢复第一/二档与 7 个受限制 App | `adb shell -T tar` 管道 seek 报错→改用纯英文临时 tar + `adb push`（57.1 MB/s）+ 解压校验 `still_missing=0`；按需把 QQ/WhatsApp/Outlook/Google Voice/Claude/Ins/Reddit 恢复为 `ignore` | [06-adb-diff-restore-and-battery.md](06-adb-diff-restore-and-battery.md) |
| **07** | `15:56 – 16:15` | `v07-clash-dns-fcm-verification` | Wi-Fi + Clash Meta + ADB | 验证 `tun0` 仅 IPv4、`bypassable=true`、港版 FCM 直连 `CONNECTED`；实测并纠正 `DNS → 策略 = 强制启用` 导致的 DNS 污染 | 强制启用 DNS 覆写顶掉机场防污染 DNS，导致 Google/YouTube 解析成同一假 IP `104.244.42.197`→立即改回 **`不修改`** 恢复正常；完成整套经验复盘 | [07-clash-dns-fcm-verification.md](07-clash-dns-fcm-verification.md) |

---

## 最终验收结果快照
* **系统与地区**：`SM-S9480` · `TGY` · `S9480ZHS6BZL3` · Android 17 / One UI 9.0 · **Knox `0x0`**
* **数据完整性**：Smart Switch 44.34 GB 全量恢复 + ADB 零重复补齐 118 个遗漏文件（1.31 GB，0 缺失 / 0 重复 / 0 大小不一致）
* **网络与推送**：IPv6 已禁用、`bypassable=true`、`DNS → 策略 = 不修改`（机场防污染 DNS 正常）、Google FCM `connected` 且 `failedLogins=0`
* **电源与后台**：Clash Meta + 微信（Doze 白名单 + 豁免桶 `5`）、核心通知应用 `allow`、7 个指定非刚需应用 `ignore`
