# 部署与运行指南

> 面向"第一次拿到这个项目的机器"。按本文档从零跑起来，预计 15~30 分钟（主要花在装依赖和下载模型）。

---

## 一、环境要求

| 组件 | 版本 | 说明 |
|---|---|---|
| **Node.js** | **20+**（推荐 22 LTS） | 前后端运行时 |
| **Python** | **3.10+**（推荐 3.12） | AI 服务运行时 |
| 磁盘 | ≥ 3 GB 空闲 | 依赖 ~500MB + 模型 ~1.3GB |
| 网络 | 首次安装需要 | 下依赖 + 下模型；之后可断网运行 |

> 检查版本：
> ```powershell
> node -v        # 应 ≥ v20
> npm -v
> python --version   # 应 ≥ 3.10
> ```

---

## 二、快速启动（已有依赖和数据）

```powershell
# 1. 拉代码
git clone https://github.com/blihio/shiyi.git
cd shiyi

# 2. 一键启动（自动检查环境、装缺失依赖、初始化数据库）
.\scripts\start.ps1
```

如果提示"无法加载文件，因为在此系统上禁止运行脚本"：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

启动脚本会依次检查 Node / 依赖 / 数据库 / Python / 模型，然后启动三个服务。

**启动参数**：

| 参数 | 用途 |
|---|---|
| （无） | 全部服务，AI 真实模型 |
| `-NoAI` | 只起前后端（没装 Python 时用，人物页为空、搜索降级） |
| `-MockAI` | AI 用假向量（不加载模型，秒起，用于快速调前端） |

---

## 三、从零完整安装（新机器）

### 1. 安装 Node.js 与 Python

- Node.js 20+ → <https://nodejs.org/>（装 LTS 版，**勾选 Add to PATH**）
- Python 3.10+ → <https://www.python.org/>（装的时候**勾选 Add to PATH**）

装完**关掉所有终端重新打开**，再验证 `node -v` / `python --version`。

### 2. 安装项目依赖

```powershell
cd shiyi
npm run setup          # 根目录 + web + api 依赖，并初始化数据库
npm run setup:ai       # Python 基础依赖（约 30MB）
```

### 3. 下载 AI 模型（约 1.3 GB）

```powershell
cd ai

# 人脸模型（约 280MB）
python download_models.py --face-only

# 中文 CLIP（约 700MB）
python download_models.py --clip-only

# 或者两个一起
python download_models.py
```

> **国内下载慢**：先设镜像再下
> ```powershell
> $env:HF_ENDPOINT = "https://hf-mirror.com"
> python download_models.py --clip-only
> ```

模型会存到 `ai/models/`（已 gitignore，不进仓库）。

### 4. 环境自检

```powershell
cd ai
python check_env.py
```

会逐项检查依赖、模型、服务、索引，并给出"下一步做什么"。

### 5. 启动

```powershell
cd ..
.\scripts\start.ps1
```

### 6. 验证

| 检查项 | 地址 | 期望 |
|---|---|---|
| 前端 | <http://localhost:5173> | 出现登录页 |
| 后端 | <http://localhost:3000/api/health> | `{"data":{"status":"ok","ai":{"status":"ok","mode":"real"}}}` |
| AI | <http://localhost:8000/health> | `{"status":"ok","mode":"real"}` |

**登录**：`demo@shiyi.local` / `demo1234`（后端首次启动自动创建）

> AI 冷启动要等 **25~35 秒**加载模型，期间 `/health` 会连不上，属正常。

---

## 四、手动启动（不用脚本）

```powershell
# 三个一起
npm run dev

# 分别启动
npm run dev:web      # 只前端 5173
npm run dev:api      # 只后端 3000
npm run dev:ai       # 只 AI  8000（真实模型）
npm run dev:ai:mock  # AI mock 模式
```

**停止**：`Ctrl + C`。若进程残留：

```powershell
Get-NetTCPConnection -LocalPort 3000,5173,8000 -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

---

## 五、数据与备份

| 内容 | 位置 | 是否进仓库 |
|---|---|---|
| 数据库（照片记录/人物/相册/分享） | `data/app.db` | ❌ |
| 照片原图 | `data/uploads/` | ❌ |
| 缩略图 | `data/thumbs/` | ❌ |
| AI 向量索引 | `ai/data/` | ❌ |
| AI 模型 | `ai/models/` | ❌（1.3GB） |

> ⚠️ **clone 下来是空库**：没有照片、没有人物、没有相册。演示前需要自己上传照片。

### 备份 / 恢复

```powershell
# 备份（自动压缩，保留最近 10 份）
.\scripts\backup.ps1

# 恢复
.\scripts\backup.ps1 -Restore backups\20261207-193000.zip
```

备份包含数据库 + 照片 + 缩略图 + AI 索引，**不含模型文件**（可用 `download_models.py` 重下）。

---

## 六、断网运行验证

项目设计为**部署后可完全离线运行**（模型本地化）：

```powershell
# 1. 断开网络（禁用网卡 / 拔网线）
# 2. 确认模型文件齐全
Test-Path ai\models\models\buffalo_l
Test-Path ai\models\chinese-clip\config.json

# 3. 启动
.\scripts\start.ps1

# 4. 验证：health 返回 real，上传一张照片能识别出人物
```

> 如果启动时 AI 服务报"下载模型失败"，说明模型没下全，回到第三节重新下载。

---

## 七、常见问题

| 现象 | 原因 | 解决 |
|---|---|---|
| `node: 无法将"node"项识别为...` | Node 没装或 PATH 没生效 | 重装 Node LTS，**关掉终端重开** |
| `npm run setup` 报 EPERM / 权限 | 文件被占用 | 关掉 IDEA / 编辑器重试 |
| 登录报"连不上后端" | 后端没起来 | 看终端 `[api]` 输出；先单独 `npm run dev:api` 排查 |
| 人物页空白 | AI 服务没起 / mock 模式 | 检查 `http://localhost:8000/health` 是否为 `real` |
| 上传后不进时间轴 | 后端或数据库问题 | 打开 `data/app.db` 看 `Asset` 表有没有记录 |
| 地图上没有照片 | 照片没有 GPS EXIF | 手机照片通常带 GPS；截图/下载图没有，属正常 |
| AI 启动报 `ModuleNotFoundError` | Python 依赖没装 | `cd ai; python -m pip install -r requirements.txt` |
| AI 启动报 `no file named pytorch_model.bin` | 模型没下全 | 删 `ai/models/chinese-clip/` 重新下载 |
| 端口被占用 | 上次进程没退 | 用第四节末尾的命令清理端口 |
| 地图底图加载不出来 | 无法访问 OpenStreetMap | 检查网络/代理；点位与下钻不受影响 |

---

## 八、目录结构

```
shiyi/
├── web/         前端（React + Vite + Tailwind）
├── api/         后端（Express + Prisma + SQLite）
├── ai/          AI 服务（FastAPI + insightface + Chinese-CLIP）
│   ├── models/  模型文件（本地，不进 git）
│   └── data/    向量索引（本地，不进 git）
├── data/        运行时数据（数据库 + 照片，不进 git）
├── scripts/     启动 / 备份脚本
└── docs/        所有文档
```