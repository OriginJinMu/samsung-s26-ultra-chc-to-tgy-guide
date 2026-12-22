# 阶段 02：双重全量备份（Smart Switch + ADB UTF-8 + 微信 + 云端 2FA）

> **时间段**：`2026-12-22 11:24 – 12:35`（UTC+8）
> **对应发布**：`v02-dual-backup`
> **网络要求**：**局域网 Wi-Fi**（PC 微信备份）+ **联网**（核对 Google 云端同步）+ **USB 3.0 直连**（Smart Switch 与 ADB 备份）
> **配套脚本**：[`scripts/adb_tar_backup.py`](../scripts/adb_tar_backup.py)、[`scripts/export_device_lists.ps1`](../scripts/export_device_lists.ps1)

---

## 一、为什么要做「双重备份」？

| 备份渠道 | 备份内容 | 优势 | 盲区 |
| :--- | :--- | :--- | :--- |
| **Smart Switch v5.0.54.0** | 44.34 GB / 1,900 文件 / 85 类目（108 个 App、主题、ThemePark、壁纸、主屏幕布局、Good Lock 模块、闹钟、短信、通话记录、Wi-Fi、蓝牙、系统设置如 80% 电池保护） | 还原体验最完整，连微调设置和主题都能带回 | 会漏掉未进入媒体库或扩展名不支持的非索引文件（本次实测漏掉约 1.31 GB 文档文件） |
| **ADB UTF-8 tar 流式备份** | `/sdcard/` 下除 `Android` 外的全部目录（实测 1,966 个文件、17.29 GB、0 错误）+ 第三方/精简包名列表 + 代理 APK | 字节级完整，能补齐 Smart Switch 的所有遗漏 | 无法读取未 Root 设备的 `/data/data/` 私有数据 |
| **PC 微信聊天记录备份** | 微信全部聊天记录 | 独立兜底，万一换机助手没还原成功也能秒回传 | 仅存 PC 端，备份完成后刷机前勿切到备用机登微信 |
| **云端同步检查** | Google Authenticator 2FA 验证码、Google 密码管理器 | 跨设备自动同步，防丢失 | 必须提前确认已开启云端同步并保留备用代码 |
| **Clash 订阅二维码截图** | 3 个订阅分享二维码（本地私密保存，**勿上传公开仓库**） | 无需 Root 也能快速重建全部订阅 | 私有覆写配置建议拍照/文字记录 |

---

## 二、标准操作流程

1. **检查云端 2FA 与密码**：确认 Google Authenticator 显示已同步到云端、Google 密码管理器已同步，记住主密码并保留备用验证码。
2. **保存 Clash 订阅二维码**：在 Clash Meta 的订阅分享页保存二维码图片到电脑私密目录（如 `D:\Samsung\05_Manual_Backups\Clash_QR\`）。
3. **PC 微信全量备份**：手机与电脑连同一稳定 Wi-Fi，PC 微信 → `更多 → 迁移与备份 → 备份与恢复 → 备份聊天记录至电脑` → 全选并确认完成。
4. **导出应用清单与代理 APK**：运行 [`scripts/export_device_lists.ps1`](../scripts/export_device_lists.ps1) 导出：
   * `installed_apps.txt`（166 个第三方应用）
   * `debloated_packages.txt`（24 个已停用 + 7 个为当前用户卸载的系统包）
   * `device_info.txt`（刷前国行系统快照）
   * 提取备用代理 APK（`Clash Meta`、`FlClash`、`v2rayNG`）。
5. **运行 ADB UTF-8 tar 流式备份**：
   ```powershell
   python scripts\adb_tar_backup.py `
     --adb "D:\Samsung\01_Tools\platform-tools\adb.exe" `
     --out "D:\Samsung\03_ADB_Backup\backup_files" `
     --folders DCIM Pictures Download Documents Movies Music
   ```
   **本次实测结果**：`Pictures`（1,497 文件 / 11,351.27 MB）、`Documents`（434 文件 / 6,342.21 MB）、`Download`（8 文件 / 11.19 MB）、`Movies`（25 文件 / 1.73 MB）、`Music`（2 文件），合计 **1,966 个文件、17.291 GB、0 错误、0 路径改写**。
6. **Smart Switch 全量备份**：连上手机后选择全量备份，确认备份历史显示 **44.34 GB / 1,900 文件 / 85 类目** 完整无报错。

---

## 三、本阶段真实踩坑与解决方法

1. **PowerShell 单字符串索引 Bug**
   * **现象**：`$paths = & $adb shell pm path $pkg` 在只有一行输出时返回字符串而非数组，导致 `$paths[0]` 取成 `'/'`，差点触发 `adb pull /`。
   * **解决**：强制用 `@(...)` 包裹结果并过滤 `Where-Object { $_ -like '/*.apk' }`。
2. **Windows CP936 (GBK) 下 `adb pull` 中文路径失败**
   * **现象**：拉取 `Documents`、`Download`、`Pictures` 时遇到中文文件夹/文件名报错 `Illegal byte sequence` / `No such file or directory`。
   * **解决**：改用 [`scripts/adb_tar_backup.py`](../scripts/adb_tar_backup.py)，通过 `adb exec-out tar -cf - -C /sdcard <folder>` 走 UTF-8 二进制流直接解包到本地（支持 Windows `\\?\` 长路径），实现 **1,966 个文件字节级精确匹配、0 错误**。
