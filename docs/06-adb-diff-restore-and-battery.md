# 阶段 06：ADB 状态验收、零重复补漏 118 个文件与三档省电恢复

> **时间段**：`2026-12-22 15:41 – 15:56`（UTC+8）
> **对应发布**：`v06-adb-diff-restore-and-battery`
> **网络要求**：**USB 3.0 有线 ADB**（无需额外联网）
> **配套脚本**：[`scripts/adb_diff_restore.py`](../scripts/adb_diff_restore.py)、[`scripts/apply_battery_tiers.ps1`](../scripts/apply_battery_tiers.ps1)

---

## 一、重新启用 USB 调试并验收港版系统

1. `设置 → 关于手机 → 软件信息` 连点 7 次「版本号」开启开发者选项。
2. `开发者选项 → 开启「USB 调试」`，插线后手机弹窗勾选 **「一律允许使用这台计算机进行调试」** 并点允许（状态从 `unauthorized` 变为 `device`）。
3. **系统属性验收结果**：
   * `ro.csc.sales_code` = **`TGY`**
   * `ro.build.PDA` = **`S9480ZHS6BZL3`**
   * `ril.official_cscver` = **`S9480OZS6BZL3`**
   * `ro.build.version.release` = **`17`**（Android 17 / One UI 9.0）
4. **应用完整性对比**（对比刷前 `installed_apps.txt` 的 166 个第三方应用）：
   * **151 个已自动还原**；
   * 仅 **15 个未还原**：其中 13 个为三星可选模块（Good Guardians 系列 `appbooster`/`mediaguardian`/`memoryguardian`/`thermalguardian`、`soundassistant`、`batteryusage`、`utilityagent`、`searchwidget`、`sreminder`、`aremojieditor`、`globalroaming`、`statsd`、`swsportplugin`，按需从 Galaxy Store 装回），另 2 个为 `Microsoft 365` 与 `Google 运营商服务`。

---

## 二、ADB 零重复差量补回 118 个文件（1.31 GB）

对比本地 ADB 备份（1,966 文件 / 17.29 GB）与手机 Smart Switch 恢复后的 `/sdcard/`：

* **1,314 个文件完全匹配**（0 大小差异，无需重传）；
* **534 个差异文件为隐藏缓存/回收站**（`.thumbnails`、`.trashed-*`、`.gs`、`.gs_fs0`、`.outside`、`.obb`、`.exmu-cfg1.data`）——**刻意跳过，避免污染新系统**；
* **118 个真实用户文件（1,343.16 MB ≈ 1.31 GB）被 Smart Switch 漏掉**，全部位于 `Documents/` 下（`Download` 目录没有任何正常文件遗漏）：
  * **106 个 `.ttf` 阅读字体**（1,286.24 MB）
  * **11 个 `.json` 书源与净化/目录/字典规则**（53.58 MB）
  * **1 个 `.rar` 压缩包**（3.33 MB）

### 本阶段踩坑与解决方法
* **坑**：尝试用 `adb shell -T "tar -xf - -C /sdcard"` 直接从 stdin 流式解包时，触发 `[Errno 22] Invalid argument` / `tar: EOF: Illegal seek`（Android toybox `tar` 对管道 seek 兼容性问题）。
* **解**：[`scripts/adb_diff_restore.py`](../scripts/adb_diff_restore.py) 改用**纯英文临时 PAX UTF-8 tar 包** + `adb push`（实测 **57.1 MB/s**，23.5 秒推完 1.31 GB）+ 远端 `tar -xf` 解压 + 自动清理两端临时包，复核结果：**`still_missing=0, size_mismatch=0`（0 缺失、0 重复）**。

---

## 三、三档省电与后台推送策略恢复

> **无需重做的事**：国行精简的那 9 个商业/冗余组件在港版固件里根本不存在，无需再执行精简脚本。

使用 [`scripts/apply_battery_tiers.ps1`](../scripts/apply_battery_tiers.ps1) 分三档精确控制：

* **第一档（Doze 白名单 + `RUN_ANY_IN_BACKGROUND: allow` + `BUCKET=5` 豁免）**：
  * `com.github.metacubex.clash.meta`（Clash Meta）
  * `com.tencent.mm`（微信）
  * `com.google.android.gms`（系统 GMS，原已在系统白名单）
* **第二档（不进 Doze 白名单，但保持 `allow` + `working_set`，防止误休眠漏通知）**：
  * 企业微信、Telegram、Discord、Gmail、Google Chat / Meet / 日历、ChatGPT、Steam、PayPal、GitHub、Facebook、X、B 站国际版等。
* **按个人习惯设为受限制（`ignore` + `restricted` 桶，省电防偷跑）**：
  * QQ、WhatsApp、Outlook、Google Voice、Claude、Instagram、Reddit（7 个全部核验为 `RUN_ANY_IN_BACKGROUND: ignore`）。
  * *(说明：QQ 与 Outlook 因刚被使用或有系统绑定，待机桶可能暂时停在 `20`，但后台运行权限已锁为 `ignore`，闲置后会自动降至 `45`。)*
