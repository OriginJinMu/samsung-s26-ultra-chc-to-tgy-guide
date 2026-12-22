# 阶段 01：刷前评估、目录归类、工具下载与 Smart Switch 排障

> **时间段**：`2026-12-22 09:58 – 11:46`（UTC+8）
> **对应发布**：`v01-prep-and-tools`
> **网络要求**：**需要联网**（下载官方工具、验证签名；部分站点需海外网络或浏览器手动下载）
> **USB 连接**：检查线材稳定性，发现扩展坞波动后改为**直连电脑主板原生 USB 3.0 口**

---

## 一、刷前决策：国行 `CHC` vs 港版 `TGY` 得失对照

动手前必须先确认型号精确为 **`SM-S9480`**，并理解三星 **Binary / Bootloader Bit** 铁律：**只能升不能降**（本次原系统为 `U6`，目标港版固件必须 `>= U6`）。

| 维度 | 刷成港版 `TGY` 获得 | 刷成港版 `TGY` 失去 / 退化 |
| :--- | :--- | :--- |
| **Google 服务 / 推送** | 原生完整 GMS、Play 商店、`*#*#426#*#*` 原生秒开 FCM 诊断页 | 在内地网络下仍受代理节点影响，需配好 VPN 绕过与防断连 |
| **AI 与系统纯净度** | 原生 Google Gemini / 完整版 Galaxy AI；告别国行预装组件 | — |
| **后台管理** | 替换为全球版设备维护 `lool`，后台逻辑更克制 | 仍有休眠/深度休眠机制，需按需配置电池白名单 |
| **本地化功能** | — | 失去国行三星钱包大陆 NFC 公交/门禁卡、国行原生通话录音、腾讯来电归属地/骚扰拦截、百度融合定位辅助、系统级地震预警 |
| **Knox 与保修** | 刷官方签名固件 **Knox 保持 `0x0`**，付费维修/换电池不受影响 | 免费官方包修建议先刷回国行官方系统 |

---

## 二、本地工作目录规范（纯英文无空格路径）

为了避免 `Odin3` 和 `ADB` 在中文/空格路径下报错，统一归类如下：

```text
D:\Samsung\
├── 01_Tools\
│   ├── platform-tools\             # Google 官方 ADB / Fastboot v37.0.3
│   ├── Odin3\                      # Odin3 v3.14.1_3B_PatcheD
│   └── Firmware_Downloader\
│       ├── samloader\              # samloader-rs v3.0.0（命令行下载+解密+校验）
│       └── Bifrost\                # Bifrost v2.1.4（图形界面固件下载器）
├── 02_Firmware_TGY\                # 港版五件套固件（约 20.33 GB，不随仓库上传）
├── 03_ADB_Backup\                  # ADB 全量 /sdcard/ 备份、清单、代理 APK
├── 04_SmartSwitch_Backup\          # 驱动备份目录
└── 05_Manual_Backups\              # Clash 订阅二维码（私密勿传）与 FCM 参考配置

D:\驱动\三星手机USB驱动(Samsung_USB_Driver)\
└── SAMSUNG_USB_Driver_for_Mobile_Phones.exe
```

---

## 三、本阶段工具清单与官方下载链接

| 工具 | 版本 | 官方来源 / 下载链接 | 用途 | 本次校验 |
| :--- | :--- | :--- | :--- | :--- |
| **Android `platform-tools`** | v37.0.3 | https://developer.android.com/tools/releases/platform-tools | ADB 连接、备份、诊断与优化 | `platform-tools-v37.0.3-win.zip`（已附 Release） |
| **Samsung USB Driver** | v1.9.9.0 | https://developer.samsung.com/android-usb-driver | 识别下载模式 `ID:COM` 端口 | Authenticode 签名 `Valid`（`Samsung Electronics CO., LTD.`） |
| **`samloader-rs`** | v3.0.0 | https://github.com/topjohnwu/samloader-rs/releases | 查询、下载、解密与校验官方固件 | `samloader-rs-v3.0.0-win.zip`（已附 Release） |
| **`Bifrost` (SamloaderKotlin)** | v2.1.4 | https://github.com/zacharee/SamloaderKotlin/releases | 图形界面三星官方固件下载器 | `Bifrost-v2.1.4-win.zip`（已附 Release） |
| **`Odin3 Patched`** | v3.14.1_3B | https://samfw.com/blog/download-odin-all-version | 跨区线刷工具（见阶段 03 Release） | 浏览器手动下载解压 |
| **Samsung Smart Switch PC** | v5.0.54.0 | https://apps.microsoft.com/detail/9NH4F7J77CPD | 微软商店新版换机助手（`winget install --id 9NH4F7J77CPD --source msstore`） | 请直接从微软商店获取最新版 |

---

## 四、本阶段真实踩坑与解决方法

1. **USB 2.0 扩展坞连接不稳定**
   * **现象**：电池/USB 日志记录到频繁插拔断连（扩展坞芯片 `VID_1A86&PID_8091`）。
   * **解决**：正式刷机前务必把数据线拔离扩展坞，**直插电脑主板后置原生 USB 3.0 口**，线刷全程 100% 稳定。
2. **2024 旧版独立安装包 Smart Switch 卡在 0%**
   * **现象**：旧版 `Smart.Switch.PC_Setup.exe`（v4.3.24094.1）里的 `AgentUpdate.exe` 无论开不开 VPN 都卡在 `0%`（0 条 TCP 连接）。
   * **解决**：彻底删除旧版目录与安装包，改用微软商店新版 **Samsung Smart Switch v5.0.54.0**。
3. **微软商店安装报错 `0x80073d21`**
   * **现象**：系统默认新应用保存位置被改到了 `D:\`，而商店版 Smart Switch 强制要求安装在系统盘 `C:\`。
   * **解决**：临时在 Windows「设置 → 系统 → 存储 → 新内容的保存位置」把「新的应用将保存到」改为 **`C:`**，执行 `winget install --id 9NH4F7J77CPD --source msstore` 安装成功后，再改回 **`D:`** 即可。
4. **新版 Smart Switch 首次运行组件 `SSSetup.msi` 超时卡死（`Error 1500`）**
   * **现象**：首次启动安装伴随服务 `Smart Switch Service` 时超时 21 秒，日志显示卡在 `Calling SRSetRestorePoint API`；重复启动会触发 MSI 互锁 `Error 1500`。
   * **解决**：先结束卡死的 `msiexec` 进程，再用跳过系统还原点的参数静默安装：
     ```powershell
     msiexec.exe /i "<SSSetup.msi路径>" MSIFASTINSTALL=7
     ```
5. **部分社区页面自动化下载受限**
   * **现象**：XDA 附件返回 HTTP 403，SamFW 有 Cloudflare 人机验证。
   * **解决**：直接在浏览器里打开官方页面手动下载 `Odin3_v3.14.1_3B_PatcheD.zip` 并解压到 `D:\Samsung\01_Tools\Odin3\`。
