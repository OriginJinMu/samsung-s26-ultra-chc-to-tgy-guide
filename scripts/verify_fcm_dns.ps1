<#
.SYNOPSIS
    一键验证港版 TGY 状态、VPN IPv6 禁用状态、DNS 是否被污染以及 Google FCM 连通状态。
#>
param(
    [string]$Adb = "D:\Samsung\01_Tools\platform-tools\adb.exe"
)

Write-Host "=== 1. Device & Region Props ==="
& $Adb shell "echo model=`$(getprop ro.product.model); echo sales_code=`$(getprop ro.csc.sales_code); echo PDA=`$(getprop ro.build.PDA); echo cscver=`$(getprop ril.official_cscver); echo android=`$(getprop ro.build.version.release)"

Write-Host "`n=== 2. VPN tun0 & IPv6 Check ==="
& $Adb shell "ip addr show tun0 2>&1; dumpsys connectivity | grep -iE 'VPN:com.github.metacubex|bypassable=' | head -n 5"

Write-Host "`n=== 3. DNS Resolution Check ==="
& $Adb shell "ping -c 1 -W 2 mtalk.google.com 2>&1 | head -n 2; ping -c 1 -W 2 www.google.com 2>&1 | head -n 2; ping -c 1 -W 2 youtube.com 2>&1 | head -n 2; ping6 -c 1 -W 2 mtalk.google.com 2>&1 | head -n 2"
Write-Host "(提示：若 www.google.com 与 youtube.com 解析成同一异常 IP 如 104.244.42.197，说明 DNS 被污染；若返回 28.0.0.x 或 198.18.0.x 则为正常 Fake-IP。)"

Write-Host "`n=== 4. Google FCM GcmService Status ==="
& $Adb shell "dumpsys activity service com.google.android.gms/.gcm.GcmService | grep -E 'connected=|Is client connected|failedLogins|In-use by client|Active:' | head -n 10"
