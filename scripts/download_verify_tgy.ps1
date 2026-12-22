<#
.SYNOPSIS
    使用 samloader-rs 查询、下载、解密并校验三星官方固件（默认 SM-S9480 / TGY）。
    提示：请先确认目标固件 Binary/Bit >= 当前手机 Bit（例如 U6），严禁降级！
#>
param(
    [string]$Samloader = "D:\Samsung\01_Tools\Firmware_Downloader\samloader\samloader.exe",
    [string]$Model = "SM-S9480",
    [string]$Region = "TGY",
    [string]$OutDir = "D:\Samsung\02_Firmware_TGY"
)

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

Write-Host "[1/3] Checking latest official firmware for $Model / $Region ..."
$latest = & $Samloader checkupdate -m $Model -r $Region
Write-Host $latest

Write-Host "[2/3] Downloading & decrypting firmware into $OutDir ..."
& $Samloader download -m $Model -r $Region -O $OutDir
if ($LASTEXITCODE -ne 0) {
    throw "samloader download failed with exit code $LASTEXITCODE"
}

Write-Host "[3/3] Verifying .tar.md5 checksums ..."
Get-ChildItem -Path $OutDir -Filter "*.tar.md5" | ForEach-Object {
    Write-Host "Verifying $($_.Name) ..."
    & $Samloader verify-md5 -i $_.FullName
    if ($LASTEXITCODE -ne 0) {
        throw "MD5 verification failed for $($_.Name)"
    }
}

Write-Host "ALL DONE & VERIFIED OK."
