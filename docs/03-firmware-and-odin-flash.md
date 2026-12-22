# 阶段 03：港版 `TGY` 固件下载校验与 Odin3 线刷

> **时间段**：`2026-12-22 12:35 – 13:12`（UTC+8）
> **对应发布**：`v03-firmware-and-odin-flash`
> **网络要求**：下载固件阶段 **需要联网**；进入 Download Mode 及 Odin3 线刷阶段 **无需联网**（务必直连主板原生 USB 3.0 口，笔记本接电源）
> **配套工具**：`Odin3_v3.14.1_3B_PatcheD.zip`（已附 Release）、[`scripts/download_verify_tgy.ps1`](../scripts/download_verify_tgy.ps1)

---

## 一、获取与校验港版 `TGY` 五件套固件

> **为什么不在 GitHub Release 上传固件？**
> 港版五件套体积高达 **20.33 GB**（单个 `AP_*.tar.md5` 就达 19.90 GB），远超 GitHub Release 单文件 2 GB 上限，且固件版权归三星电子所有。请用本仓库附带的 `samloader-rs` / `Bifrost` 或 SamFw 直接从官方服务器拉取最新校验包。

* **网页查询入口**：https://samfw.com/firmware/SM-S9480/TGY
* **本次实刷版本**：`S9480ZHS6BZL3 / S9480OZS6BZL3 / S9480ZCS6BZL3`（Android 17 / One UI 9.0，Binary **`U6`**，满足 `>= 原系统 U6` 要求）
* **命令行一键下载 + 解密 + MD5 校验**：
  ```powershell
  .\scripts\download_verify_tgy.ps1 -Model SM-S9480 -Region TGY -OutDir "D:\Samsung\02_Firmware_TGY"
  ```
* **校验完成的五件套体积**：
  * `BL_S9480ZHS6BZL3...tar.md5`：135.33 MB
  * `AP_S9480ZHS6BZL3...tar.md5`：19.90 GB（20,382.7 MB）
  * `CP_S9480ZCS6BZL3...tar.md5`：98.11 MB
  * `CSC_OZS_S9480OZS6BZL3...tar.md5`：107.05 MB（**跨区必须选它！**）
  * `HOME_CSC_OZS_S9480OZS6BZL3...tar.md5`：107.02 MB（**跨区严禁选它！**）

---

## 二、刷机前三条红线检查

1. **退出账号（防 FRP 锁）**：移除 **所有 Google 账号** 并退出 **三星账号**。
2. **关闭锁屏密码（防 One UI 8/9 蓝屏拦截）**：将锁屏方式改为 **「不锁屏 / 无」**，关闭自动封锁工具（Auto Blocker）。
3. **硬件直连**：电量 > 50%，数据线直插**电脑主板后置原生 USB 3.0 口**，绕开一切扩展坞。

---

## 三、进入 Download Mode 与 Odin3 四槽位线刷

1. **进入下载模式（挖煤模式）**：
   * 完全关机并等待数秒黑屏；
   * **同时按住 `音量加 (+)` + `音量减 (-)`**，插入已连电脑的 USB-C 线；
   * 出现青蓝色警告页面后松手，按一下 **`音量加 (+)`** 进入 `Downloading...`。
   * *(注：无需担心拔线影响 USB 调试——Download Mode 是底层 Bootloader 模式，不依赖系统里的 USB 调试开关。)*
2. **打开 Odin3**：右键以管理员身份运行 `D:\Samsung\01_Tools\Odin3\Odin3 v3.14.1_3B_PatcheD.exe`，确认左上角 **`ID:COM`** 变淡蓝且 Log 显示 `Added!!`。
   * `Options` 保持默认（仅勾选 `Auto Reboot` 与 `F. Reset Time`，**绝不勾选 `Re-Partition` / `Nand Erase`**）。
3. **严格按前缀填入 4 个槽位**：
   * `BL` → `BL_...tar.md5`
   * `AP` → `AP_...tar.md5`（加载 19.9 GB 文件时 Odin3 会 **「未响应」1～3 分钟** 做单线程 MD5 校验，**完全正常，千万不要强关！**）
   * `CP` → `CP_...tar.md5`
   * `CSC` → **`CSC_OZS_...tar.md5`**（⚠️ **跨区必须选 `CSC_OZS`，绝不能选 `HOME_CSC_OZS`！**）
   * `USERDATA` → **留空**。
4. **点击 `Start`**：耐心等待进度条走完，切勿触碰线材或断电。
   * **本次实测**：**`08:15` 出现绿色 `PASS!`（`succeed 1 / failed 0`）**，手机自动重启进入港版欢迎向导。

---

## 四、本阶段真实踩坑与解决方法

1. **One UI 8/9 进下载模式出现 `[Reboot Device - D2]` 蓝屏（电脑零枚举）**
   * **原因**：手机仍开启锁屏密码，触发三星 Bootloader D2 安全拦截。
   * **解决**：长按 **`音量减 + 电源键` 7 秒** 强制重启 → 进系统把锁屏改为 **`不锁屏`** → 关机后再按双音量键插线进 Download Mode。
2. **误把 `CP_...` 填进 `AP` 槽位**
   * **解决**：点击 `Start` 前逐槽位核对文件名前缀与体积（`AP` 文件高达 19.9 GB，绝不可能只有 98 MB），重新载入正确的 `AP_*.tar.md5` 后再刷。
3. **Odin3 加载 `AP` 时标题栏显示「未响应」**
   * **原因**：单线程校验 19.9 GB `.tar.md5` 哈希的正常现象。
   * **解决**：静候 1～3 分钟即可自动恢复响应并显示文件路径。
