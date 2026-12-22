<#
.SYNOPSIS
    导出已安装第三方应用包名列表、已停用/精简包名列表，以及设备固件基础信息（脱敏版）。
#>
param(
    [string]$Adb = "D:\Samsung\01_Tools\platform-tools\adb.exe",
    [string]$OutDir = "D:\Samsung\03_ADB_Backup\lists"
)

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$state = (& $Adb get-state 2>&1) -join ""
if ($state -ne "device") {
    throw "ADB device not ready: $state"
}

& $Adb shell "getprop ro.product.model; getprop ro.csc.sales_code; getprop ro.build.PDA; getprop ro.build.version.release; getprop ril.official_cscver" |
    Set-Content -Encoding UTF8 (Join-Path $OutDir "device_info.txt")

(& $Adb shell "pm list packages -3" | ForEach-Object { ($_ -replace '^package:', '').Trim() } | Where-Object { $_ } | Sort-Object) |
    Set-Content -Encoding UTF8 (Join-Path $OutDir "installed_apps.txt")

$disabled = (& $Adb shell "pm list packages -d" | ForEach-Object { ($_ -replace '^package:', '').Trim() } | Where-Object { $_ } | Sort-Object)
$all = @(& $Adb shell "pm list packages -u" | ForEach-Object { ($_ -replace '^package:', '').Trim() } | Where-Object { $_ })
$active = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($p in (& $Adb shell "pm list packages" | ForEach-Object { ($_ -replace '^package:', '').Trim() })) {
    if ($p) { [void]$active.Add($p) }
}
$uninstalled = $all | Where-Object { -not $active.Contains($_) } | Sort-Object

@(
    "# Disabled packages"
    $disabled
    ""
    "# Uninstalled for user 0"
    $uninstalled
) | Set-Content -Encoding UTF8 (Join-Path $OutDir "debloated_packages.txt")

Write-Host "Exported lists to $OutDir"
