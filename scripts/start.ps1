# 拾忆 · 一键启动脚本
#
# 用法：
#   .\scripts\start.ps1              # 启动全部服务（api + web + ai）
#   .\scripts\start.ps1 -NoAI        # 只起前后端（没装 Python 依赖时用）
#   .\scripts\start.ps1 -MockAI      # AI 用 mock 模式（不加载模型，秒起）
#
# 首次使用如果报"无法加载文件，因为在此系统上禁止运行脚本"，先执行：
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

param(
    [switch]$NoAI,
    [switch]$MockAI
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo

function Write-Step($msg) { Write-Host "`n[$msg]" -ForegroundColor Cyan }
function Write-Ok($msg) { Write-Host "  OK  $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "  !   $msg" -ForegroundColor Yellow }
function Write-Err($msg) { Write-Host "  X   $msg" -ForegroundColor Red }

Write-Host "==============================" -ForegroundColor Magenta
Write-Host "  拾忆 · 启动检查" -ForegroundColor Magenta
Write-Host "==============================" -ForegroundColor Magenta

# ---------- 1. Node ----------
Write-Step "1/5 检查 Node.js"
try {
    $nodeVer = (& node -v) -replace '^v', ''
    $major = [int]($nodeVer.Split('.')[0])
    if ($major -lt 20) {
        Write-Err "Node.js 版本过低：v$nodeVer（需要 20+）"
        Write-Host "     下载：https://nodejs.org/" -ForegroundColor Gray
        exit 1
    }
    Write-Ok "Node.js v$nodeVer"
} catch {
    Write-Err "未找到 node 命令"
    Write-Host "     安装 Node.js 20+ LTS：https://nodejs.org/" -ForegroundColor Gray
    Write-Host "     装完记得关掉终端重新打开（让 PATH 生效）" -ForegroundColor Gray
    exit 1
}

# ---------- 2. 依赖 ----------
Write-Step "2/5 检查依赖"
$needInstall = -not (Test-Path "$repo\node_modules\concurrently") -or
               -not (Test-Path "$repo\web\node_modules\vite") -or
               -not (Test-Path "$repo\api\node_modules\tsx")
if ($needInstall) {
    Write-Warn "依赖不完整，开始安装（首次约 2~5 分钟）…"
    & npm run setup
    if ($LASTEXITCODE -ne 0) { Write-Err "依赖安装失败"; exit 1 }
} else {
    Write-Ok "根目录 / web / api 依赖齐全"
}

# ---------- 3. 数据库 ----------
Write-Step "3/5 检查数据库"
if (-not (Test-Path "$repo\data\app.db")) {
    Write-Warn "数据库不存在，正在初始化…"
    Push-Location "$repo\api"
    & npx prisma db push --skip-generate
    Pop-Location
    if (-not (Test-Path "$repo\data\app.db")) { Write-Err "数据库初始化失败"; exit 1 }
    Write-Ok "数据库已创建（演示账号 demo@shiyi.local / demo1234 会在后端启动时自动建）"
} else {
    $size = [math]::Round((Get-Item "$repo\data\app.db").Length / 1KB, 0)
    Write-Ok "数据库存在（$size KB）"
}

# ---------- 4. AI 依赖与模型 ----------
Write-Step "4/5 检查 AI 服务"
$aiMode = "real"
if ($NoAI) {
    $aiMode = "skip"
    Write-Warn "已指定 -NoAI，只启动前后端（人物页会为空、搜索降级为文件名匹配）"
} elseif ($MockAI) {
    $aiMode = "mock"
    Write-Warn "已指定 -MockAI，AI 使用假向量（不加载模型）"
} else {
    try {
        & python -c "import fastapi, uvicorn, numpy" 2>$null
        if ($LASTEXITCODE -ne 0) { throw "缺少依赖" }
        Write-Ok "Python 依赖齐全"
    } catch {
        Write-Warn "缺少 Python 依赖，AI 服务可能起不来"
        Write-Host "     安装：npm run setup:ai" -ForegroundColor Gray
        Write-Host "     或改用 -NoAI 跳过" -ForegroundColor Gray
    }

    $faceModel = "$repo\ai\models\models\buffalo_l"
    $clipModel = "$repo\ai\models\chinese-clip\config.json"
    if ((Test-Path $faceModel) -and (Test-Path $clipModel)) {
        Write-Ok "模型文件齐全（真实模式）"
    } else {
        Write-Warn "模型文件不完整，回退到 mock 模式"
        Write-Host "     下载模型：cd ai; python download_models.py" -ForegroundColor Gray
        $aiMode = "mock"
    }
}

# ---------- 5. 启动 ----------
Write-Step "5/5 启动服务"
Write-Host "  前端  http://localhost:5173"
Write-Host "  后端  http://localhost:3000/api/health"
if ($aiMode -ne "skip") { Write-Host "  AI    http://localhost:8000/health  (mode: $aiMode)" }
Write-Host ""
Write-Host "  登录账号：demo@shiyi.local  /  demo1234" -ForegroundColor Yellow
Write-Host "  AI 冷启动约 25~35 秒，等三个端口都通再打开页面" -ForegroundColor Gray
Write-Host "  按 Ctrl+C 停止全部服务" -ForegroundColor Gray
Write-Host ""

switch ($aiMode) {
    "skip" { & npm run dev:webapi }
    "mock" {
        $env:MOCK_AI = "1"
        & npm run dev
    }
    default {
        $env:MOCK_AI = "0"
        & npm run dev
    }
}