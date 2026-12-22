# 阶段 07：Clash Meta 覆写、DNS 污染踩坑实测与港版 FCM 验收

> **时间段**：`2026-12-22 15:56 – 16:15`（UTC+8）
> **对应发布**：`v07-clash-dns-fcm-verification`
> **网络要求**：**Wi-Fi + Clash Meta 代理开启 + USB 3.0 ADB 诊断**
> **配套文件**：[`scripts/verify_fcm_dns.ps1`](../scripts/verify_fcm_dns.ps1)、[`configs/cmfa-fake-ip-filter.txt`](../configs/cmfa-fake-ip-filter.txt)、[`configs/cmfa-fcm-template.yaml`](../configs/cmfa-fcm-template.yaml)

---

## 一、初始系统网络与 FCM 实测结果

运行 [`scripts/verify_fcm_dns.ps1`](../scripts/verify_fcm_dns.ps1) 检测结果如下：

* ✅ **IPv6 已正确禁用**：`tun0` 仅分配 IPv4 `172.19.0.1/30`，路由表含 `::/0 unreachable`，`ping6 mtalk.google.com` 与 `www.google.com` 均返回 `unknown host`。
* ✅ **允许应用绕过 VPN 已开启**：`VpnTransportInfo{bypassable=true}`，内网与局域网段在绕过列表中。
* ✅ **港版原生 FCM 推送已稳定连通**：
  ```text
  connected=mtalk.google.com/<real-google-ip>,port=5228
  Is client connected: true
  failedLogins=0
  wasVpnBypassed=true
  ```

---

## 二、真实踩坑：`FakeIP 过滤器` 与 `DNS → 策略 = 强制启用` 导致 DNS 污染

这一段是整次折腾中最有价值的实测避坑案例：

| 尝试状态 | `FakeIP 过滤器` 是否生效 | `ping www.google.com` / `youtube.com` | 结论 |
| :--- | :--- | :--- | :--- |
| **`DNS → 策略 = 不修改`**（默认） | 否（`mtalk` 和 `foo.lan` 均返回机场分配的 Fake-IP `28.0.0.x`） | 正常走机场防污染 Fake-IP，秒开 | **✅ 最优！推荐保持** |
| 只把 `FakeIP 过滤器模式` 改为 `黑名单`（策略仍 `不修改`） | 否（策略开关是总控，依然返回 `28.0.0.x`） | 正常走机场防污染 Fake-IP | 无副作用但无效 |
| **把 `DNS → 策略` 改为 `强制启用`**（其他 Name Server 仍 `不修改`） | 是（`mtalk` 解析出真实 IP，`foo.lan` 返回 `unknown host`） | **⚠️ 灾难！** `google.com` 和 `youtube.com` 全被污染成同一假 IP **`104.244.42.197`** | **❌ 严禁！必须立刻改回 `不修改`** |

### 为什么推荐直接保持 `DNS → 策略 = 不修改`？
* 当你开启了 **`允许应用绕过 VPN`** 后，港版系统的 GMS 会主动绕过 Clash 隧道直接连真实的 `mtalk.google.com:5228`（`wasVpnBypassed=true`，`failedLogins=0`），**根本不受 Clash 内部 `28.0.0.x` Fake-IP 的影响**。
* 如果只把 `DNS → 策略` 改成 `强制启用` 而不配合完整的自定义 DoH `Name Server` 与 `增强模式 = fake-ip`，会把机场订阅自带的防污染 DNS 顶掉，反而导致 Google / YouTube 被 DNS 污染！

### 港版 S26 Ultra + Clash Meta 最终推荐设置
* `设置 → 覆写 → 常规 → IPv6`：**已禁用**
* `设置 → 覆写 → DNS → IPv6`：**已禁用**
* `设置 → 覆写 → DNS → 策略`：**不修改**（保留机场防污染 DNS）
* `设置 → 网络 → 允许应用绕过 VPN`：**开**
* `设置 → 网络 → 允许 IPv6`：**关**
* `设置 → 网络 → 绕过私有网络 / 系统代理 / DNS 劫持`：**开**

*(如果你以后使用自己维护的完整 YAML 文件，再参考 [`configs/cmfa-fcm-template.yaml`](../configs/cmfa-fcm-template.yaml)。)*

---

## 三、总复盘：折腾这一大圈，到底哪些真正有用？

| 事项 | 实际价值 | 说明 |
| :--- | :---: | :--- |
| **国行 `CHC` 刷港版 `TGY`** | ⭐⭐⭐⭐⭐ | 核心质变：原生 GMS + FCM 秒连 + Gemini/Galaxy AI + 告别国行冗余组件 |
| **Clash 禁 IPv6 + 开绕过 VPN** | ⭐⭐⭐⭐⭐ | 防止 5G 蜂窝切网断流，保证 FCM 5228 心跳绕过节点波动稳定直连 |
| **ADB 补回 118 个遗漏文件（1.31 GB）** | ⭐⭐⭐⭐ | 救回三星换机助手漏掉的 `.ttf` 字体、`.json` 书源与 `.rar` |
| **分级省电（Clash + 微信不休眠，7 个非刚需限制）** | ⭐⭐⭐⭐ | 锁屏不断代理、微信不延迟，同时省电防后台偷跑 |
| **强行覆写 `DNS → 策略` / `FakeIP 过滤器`** | ❌ 无需折腾 | 开了绕过 VPN 后对港版 FCM 已无增益，改错反而污染 Google/YouTube DNS |
