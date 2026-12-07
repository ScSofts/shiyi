# 拾忆 · 数据备份 / 恢复脚本
#
# 备份内容：
#   data/app.db      数据库（照片记录、人物、相册、分享）
#   data/uploads/    照片原图
#   data/thumbs/     缩略图
#   ai/data/         AI 向量索引（人脸/图片向量、人物分组）
#
# 不备份：ai/models/（1.3GB 模型文件，可用 ai/download_models.py 重新下载）
#         node_modules/（可用 npm run setup 重装）
#
# 用法：
#   .\scripts\backup.ps1                 # 备份到 backups\<时间戳>\ 并压缩
#   .\scripts\backup.ps1 -NoZip          # 只复制不压缩
#   .\scripts\backup.ps1 -Restore <路径>  # 从备份恢复（会覆盖当前数据）

param(
    [switch]$NoZip,
    [string]$Restore
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo

$dataDir = Join-Path $repo 'data'
$aiDataDir = Join-Path $repo 'ai\data'
$backupRoot = Join-Path $repo 'backups'

function Write-Step($msg) { Write-Host "`n[$msg]" -ForegroundColor Cyan }
function Write-Ok($msg) { Write-Host "  OK  $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "  !   $msg" -ForegroundColor Yellow }
function Write-Err($msg) { Write-Host "  X   $msg" -ForegroundColor Red }

# ============ 恢复模式 ============
if ($Restore) {
    if (-not (Test-Path $Restore)) { Write-Err "备份路径不存在：$Restore"; exit 1 }

    # 支持传入 .zip
    $srcDir = $Restore
    if ($Restore -like '*.zip') {
        Write-Step "解压备份"
        $tmp = Join-Path $env:TEMP ("shiyi-restore-" + (Get-Date -Format 'yyyyMMddHHmmss'))
        Expand-Archive -Path $Restore -DestinationPath $tmp -Force
        $srcDir = (Get-ChildItem $tmp -Directory | Select-Object -First 1).FullName
        Write-Ok "已解压到 $srcDir"
        $cleanup = $tmp
    }

    Write-Warn "恢复会覆盖当前 data/ 和 ai/data/，请确认服务已停止"
    $ans = Read-Host "继续？(y/N)"
    if ($ans -ne 'y') { Write-Host "已取消"; exit 0 }

    Write-Step "恢复数据"
    if (Test-Path (Join-Path $srcDir 'app.db')) {
        Copy-Item (Join-Path $srcDir 'app.db') (Join-Path $dataDir 'app.db') -Force
        Write-Ok "app.db"
    }
    foreach ($sub in @('uploads', 'thumbs')) {
        $s = Join-Path $srcDir $sub
        if (Test-Path $s) {
            $d = Join-Path $dataDir $sub
            New-Item -ItemType Directory -Force -Path $d | Out-Null
            Copy-Item "$s\*" $d -Recurse -Force
            $n = (Get-ChildItem $d -File -Recurse | Measure-Object).Count
            Write-Ok "$sub（$n 个文件）"
        }
    }
    if (Test-Path (Join-Path $srcDir 'ai-data')) {
        New-Item -ItemType Directory -Force -Path $aiDataDir | Out-Null
        Copy-Item (Join-Path $srcDir 'ai-data\*') $aiDataDir -Recurse -Force
        Write-Ok "ai/data（AI 向量索引）"
    }
    if ($cleanup) { Remove-Item $cleanup -Recurse -Force -ErrorAction SilentlyContinue }

    Write-Host "`n恢复完成。重新启动：.\scripts\start.ps1" -ForegroundColor Yellow
    exit 0
}

# ============ 备份模式 ============
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$target = Join-Path $backupRoot $stamp

Write-Host "==============================" -ForegroundColor Magenta
Write-Host "  拾忆 · 数据备份" -ForegroundColor Magenta
Write-Host "==============================" -ForegroundColor Magenta
Write-Host "  目标：$target"

if (-not (Test-Path $dataDir)) { Write-Err "data 目录不存在，无法备份"; exit 1 }
New-Item -ItemType Directory -Force -Path $target | Out-Null

Write-Step "1/3 备份数据库与照片"
if (Test-Path "$dataDir\app.db") {
    Copy-Item "$dataDir\app.db" $target -Force
    $kb = [math]::Round((Get-Item "$dataDir\app.db").Length / 1KB, 0)
    Write-Ok "app.db（$kb KB）"
} else {
    Write-Warn "app.db 不存在（跳过）"
}

foreach ($sub in @('uploads', 'thumbs')) {
    $s = Join-Path $dataDir $sub
    if (Test-Path $s) {
        $d = Join-Path $target $sub
        New-Item -ItemType Directory -Force -Path $d | Out-Null
        Copy-Item "$s\*" $d -Recurse -Force -ErrorAction SilentlyContinue
        $n = (Get-ChildItem $d -File -Recurse | Measure-Object).Count
        $mb = [math]::Round((Get-ChildItem $d -File -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB, 2)
        Write-Ok "$sub（$n 个文件，$mb MB）"
    }
}

Write-Step "2/3 备份 AI 向量索引"
if (Test-Path $aiDataDir) {
    $aiTarget = Join-Path $target 'ai-data'
    New-Item -ItemType Directory -Force -Path $aiTarget | Out-Null
    Copy-Item "$aiDataDir\*" $aiTarget -Recurse -Force -ErrorAction SilentlyContinue
    $n = (Get-ChildItem $aiTarget -File -Recurse | Measure-Object).Count
    Write-Ok "ai/data（$n 个文件）"
} else {
    Write-Warn "ai/data 不存在（AI 未运行过，跳过）"
}

Write-Step "3/3 压缩"
if (-not $NoZip) {
    $zip = "$target.zip"
    Compress-Archive -Path "$target\*" -DestinationPath $zip -Force
    $mb = [math]::Round((Get-Item $zip).Length / 1MB, 2)
    Remove-Item $target -Recurse -Force
    Write-Ok "已压缩：$zip（$mb MB）"
    $final = $zip
} else {
    $mb = [math]::Round((Get-ChildItem $target -Recurse -File | Measure-Object -Property Length -Sum).Sum / 1MB, 2)
    Write-Ok "未压缩：$target（$mb MB）"
    $final = $target
}

# 只保留最近 10 份
$old = Get-ChildItem $backupRoot -Filter '*.zip' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -Skip 10
if ($old) {
    $old | ForEach-Object {
        Remove-Item $_.FullName -Force
        Write-Warn "已清理旧备份：$($_.Name)"
    }
}

Write-Host "`n备份完成" -ForegroundColor Green
Write-Host "  文件：$final"
Write-Host "  恢复：.\scripts\backup.ps1 -Restore `"$final`"" -ForegroundColor Gray
Write-Host "`n提示：备份里含个人照片，不要提交到 git 或发给外部" -ForegroundColor Yellow