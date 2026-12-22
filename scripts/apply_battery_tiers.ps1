<#
.SYNOPSIS
    按三档策略通过 ADB 恢复省电与后台推送白名单（可按个人需要增删包名列表）。
#>
param(
    [string]$Adb = "D:\Samsung\01_Tools\platform-tools\adb.exe"
)

# 第一档：Doze 不休眠白名单 + 允许后台 + active
$Tier1 = @(
    "com.github.metacubex.clash.meta",
    "com.tencent.mm"
)

# 第二档：不进 Doze 白名单，但保持允许后台 + working_set（严禁误入深度休眠）
$Tier2 = @(
    "com.tencent.wework",
    "org.telegram.messenger",
    "com.discord",
    "com.google.android.gm",
    "com.google.android.apps.dynamite",
    "com.google.android.apps.tachyon",
    "com.google.android.calendar",
    "com.openai.chatgpt",
    "com.valvesoftware.android.steam.community",
    "com.paypal.android.p2pmobile",
    "com.github.android",
    "com.facebook.katana",
    "com.twitter.android",
    "com.bilibili.app.in"
)

# 可选：按个人习惯恢复为受限制（ignore + restricted）
$Restricted = @(
    "com.tencent.mobileqq",
    "com.whatsapp",
    "com.microsoft.office.outlook",
    "com.google.android.apps.googlevoice",
    "com.anthropic.claude",
    "com.instagram.android",
    "com.reddit.frontpage"
)

function Test-Installed([string]$Pkg) {
    $out = (& $Adb shell "pm path $Pkg" 2>$null) -join ""
    return [bool]($out -match "package:")
}

foreach ($pkg in $Tier1) {
    if (Test-Installed $pkg) {
        & $Adb shell "dumpsys deviceidle whitelist +$pkg; cmd appops set $pkg RUN_ANY_IN_BACKGROUND allow; am set-standby-bucket $pkg active" | Out-Null
        Write-Host "[TIER1] $pkg -> whitelist + allow + active"
    }
}

foreach ($pkg in $Tier2) {
    if (Test-Installed $pkg) {
        & $Adb shell "cmd appops set $pkg RUN_ANY_IN_BACKGROUND allow; am set-standby-bucket $pkg working_set" | Out-Null
        Write-Host "[TIER2] $pkg -> allow + working_set"
    }
}

foreach ($pkg in $Restricted) {
    if (Test-Installed $pkg) {
        & $Adb shell "dumpsys deviceidle whitelist -$pkg >/dev/null 2>&1; cmd appops set $pkg RUN_ANY_IN_BACKGROUND ignore; am set-standby-bucket $pkg restricted" | Out-Null
        Write-Host "[RESTRICTED] $pkg -> ignore + restricted"
    }
}

Write-Host "`n=== Current User Doze Whitelist ==="
& $Adb shell "dumpsys deviceidle whitelist | grep -E 'user,|gms'"
