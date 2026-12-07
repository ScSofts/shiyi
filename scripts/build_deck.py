"""生成《拾忆》课堂展示 PPT。"""

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\shiyi\docs\shiyi-deck.pptx"

# 配色（与前端界面一致的深色 + 靛蓝强调色）
BG = RGBColor(0x0B, 0x0F, 0x14)
CARD = RGBColor(0x1A, 0x21, 0x2A)
CARD2 = RGBColor(0x23, 0x2C, 0x37)
TEXT = RGBColor(0xE6, 0xEA, 0xF0)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
ACCENT = RGBColor(0x63, 0x66, 0xF1)
ACCENT2 = RGBColor(0x81, 0x8C, 0xF8)
GREEN = RGBColor(0x34, 0xD3, 0x99)
AMBER = RGBColor(0xFB, 0xBF, 0x24)
ROSE = RGBColor(0xFB, 0x71, 0x85)

W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def add_slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(W), Inches(H))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()
    bg.shadow.inherit = False
    return s


def text(slide, left, top, width, height, content, size=18, color=TEXT, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.25, font="微软雅黑"):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        # 支持 (文本, 颜色, 字号, 加粗) 元组
        if isinstance(line, tuple):
            raw, c, sz, bd = (list(line) + [None, None, None])[:4]
            r = p.add_run()
            r.text = raw
            r.font.size = Pt(sz or size)
            r.font.bold = bd if bd is not None else bold
            r.font.color.rgb = c or color
            r.font.name = font
        else:
            r = p.add_run()
            r.text = line
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
            r.font.name = font
    return box


def card(slide, left, top, width, height, fill=CARD, radius=0.06):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    try:
        sh.adjustments[0] = radius
    except Exception:  # noqa: BLE001
        pass
    return sh


def bar(slide, left, top, width, height, color=ACCENT):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def header(slide, kicker, title, sub=None):
    bar(slide, 0.9, 0.62, 0.09, 0.62, ACCENT)
    text(slide, 1.15, 0.56, 10, 0.34, kicker, 13, ACCENT2, bold=True)
    text(slide, 1.15, 0.86, 11, 0.6, title, 32, TEXT, bold=True)
    if sub:
        text(slide, 1.15, 1.52, 11.2, 0.4, sub, 15, MUTED)


def footer(slide, idx, total):
    text(slide, 0.9, H - 0.55, 6, 0.3, "拾忆 · 像素合伙人", 11, RGBColor(0x47, 0x55, 0x69))
    text(slide, W - 2.2, H - 0.55, 1.3, 0.3, f"{idx} / {total}", 11, RGBColor(0x47, 0x55, 0x69), align=PP_ALIGN.RIGHT)


TOTAL = 14

# ============ 1. 封面 ============
s = add_slide()
card(s, 0, 0, W, H, BG)
bar(s, 0, 0, W, 0.09, ACCENT)
text(s, 1.2, 1.85, 11, 0.5, "个人影像管理与智能检索平台", 20, ACCENT2, bold=True)
text(s, 1.2, 2.35, 11, 1.4, "拾  忆", 84, TEXT, bold=True)
text(s, 1.22, 3.75, 11, 0.5, "让照片能按「和谁、在哪里、拍过什么」找回来", 24, MUTED)
bar(s, 1.22, 4.55, 2.2, 0.045, ACCENT)
text(s, 1.2, 4.85, 11, 0.4, "像素合伙人  ·  课程设计中期检查", 18, TEXT, bold=True)
text(s, 1.2, 5.32, 11, 0.4, "React + Express + Prisma/SQLite + InsightFace + Chinese-CLIP", 14, RGBColor(0x64, 0x74, 0x8B))
text(s, 1.2, 5.75, 11, 0.4, "2026.12", 14, RGBColor(0x47, 0x55, 0x69))

# ============ 2. 问题与目标 ============
s = add_slide()
header(s, "WHY", "问题：照片越来越多，却越来越找不回来", "手机里存了几千张照片，想找某次旅行、某位朋友、某个瞬间，只能一张张往前翻。")

card(s, 0.9, 2.15, 5.6, 2.0)
text(s, 1.25, 2.45, 4.9, 0.35, "现状", 16, ROSE, bold=True)
text(s, 1.25, 2.85, 4.9, 1.1, ["· 照片按拍摄时间堆在一起", "· 只能靠记忆翻找，越久越难找", "· 内容、人物、地点都没有被利用"], 15, MUTED)

card(s, 6.85, 2.15, 5.6, 2.0)
text(s, 7.2, 2.45, 4.9, 0.35, "我们要做的", 16, GREEN, bold=True)
text(s, 7.2, 2.85, 4.9, 1.1, ["· 集中存储，自动提取拍摄时间与位置", "· 识别照片里的人并归类", "· 用一句中文描述就能搜到照片"], 15, MUTED)

card(s, 0.9, 4.45, 11.55, 1.65, CARD2)
text(s, 1.25, 4.75, 10.9, 0.4, "核心命题：把「照片」变成可被四种索引检索的资产", 19, ACCENT2, bold=True)
text(s, 1.25, 5.25, 10.9, 0.7, "时间索引（拍摄时间） · 人物索引（人脸向量） · 空间索引（GPS） · 语义索引（图文向量）", 15, MUTED)
footer(s, 2, TOTAL)

# ============ 3. 技术架构 ============
s = add_slide()
header(s, "ARCHITECTURE", "架构：三个进程，两个数据位置", "刻意不引入 Redis / MinIO / 向量数据库——只在必要处引入复杂度。")

# 三个进程卡片
procs = [
    ("前端 Web", "React 18 + Vite + Tailwind", "5173", ACCENT),
    ("后端 API", "Express + Prisma", "3000", ACCENT2),
    ("AI 服务", "FastAPI · 本地 CPU 推理", "8000", GREEN),
]
x = 0.9
for name, tech, port, color in procs:
    card(s, x, 2.15, 3.55, 1.55)
    bar(s, x, 2.15, 3.55, 0.06, color)
    text(s, x + 0.3, 2.42, 3.0, 0.35, name, 17, TEXT, bold=True)
    text(s, x + 0.3, 2.82, 3.0, 0.3, tech, 12, MUTED)
    text(s, x + 0.3, 3.15, 3.0, 0.3, f"端口 {port}", 12, color, bold=True)
    x += 3.85

text(s, 5.55, 3.8, 2.2, 0.35, "HTTP / JSON", 12, RGBColor(0x64, 0x74, 0x8B), align=PP_ALIGN.CENTER)

# 数据位置
card(s, 0.9, 4.35, 5.6, 1.75)
text(s, 1.25, 4.6, 4.9, 0.32, "数据位置 ①  结构化 + 文件", 15, TEXT, bold=True)
text(s, 1.25, 5.0, 4.9, 0.95, ["data/app.db   （SQLite，7 张表）", "data/uploads/  原图      data/thumbs/  缩略图"], 13, MUTED)

card(s, 6.85, 4.35, 5.6, 1.75)
text(s, 7.2, 4.6, 4.9, 0.32, "数据位置 ②  向量索引", 15, TEXT, bold=True)
text(s, 7.2, 5.0, 4.9, 0.95, ["ai/data/index.real.json", "人脸 512 维 + 图片 512 维，按用户隔离"], 13, MUTED)

text(s, 0.9, 6.35, 11.5, 0.4, "新机器 clone → 安装 → 启动，全程不需要装数据库服务", 13, RGBColor(0x64, 0x74, 0x8B))
footer(s, 3, TOTAL)

# ============ 4. 分工 ============
s = add_slide()
header(s, "TEAM", "分工：按数据链路纵向切分，一人一段端到端负责", "四个人的文件互不重叠，只有 3 处共享文件采用单点负责制。")

rows = [
    ("A", "blihio", "前端交互与主视图", "时间轴、大图查看器、上传、登录注册、公共照片网格组件、相册与分享页", ACCENT),
    ("B", "davonte60", "查找入口页面", "人物页、搜索页、地图页、前端数据请求层与分页", ACCENT2),
    ("C", "superikun89562", "后端与数据管理", "7 张表数据模型、登录注册、上传与缩略图、EXIF 提取、9 个自动化测试", GREEN),
    ("D", "ScSofts", "智能与效果验证", "AI 服务、人脸归组、中文 CLIP 检索、按用户隔离的向量索引", AMBER),
]
y = 2.05
for who, gh, role, detail, color in rows:
    card(s, 0.9, y, 11.55, 1.12)
    bar(s, 0.9, y, 0.075, 1.12, color)
    text(s, 1.2, y + 0.18, 0.7, 0.4, who, 24, color, bold=True)
    text(s, 1.95, y + 0.16, 2.6, 0.32, role, 16, TEXT, bold=True)
    text(s, 1.95, y + 0.53, 2.6, 0.3, gh, 12, RGBColor(0x64, 0x74, 0x8B))
    text(s, 4.6, y + 0.2, 7.6, 0.75, detail, 13, MUTED)
    y += 1.24

text(s, 0.9, 6.55, 11.5, 0.4, "协作规则：接口契约先行 · 主干必须走 PR + 1 人评审 · 共享文件单人负责", 13, ACCENT2)
footer(s, 4, TOTAL)

# ============ 5. 功能总览 ============
s = add_slide()
header(s, "FEATURES", "功能总览：8 个模块，全部已打通")

feats = [
    ("账户", "登录 / 注册 / JWT / 多租户隔离", GREEN),
    ("上传", "多选 / 进度条 / 类型校验 / EXIF 方向纠正", GREEN),
    ("时间轴", "按月分组 / 无限滚动 / 往年今日", GREEN),
    ("大图查看", "键盘切换 / 缩放 / EXIF 侧栏", GREEN),
    ("人物", "人脸检测 / 自动归组 / 命名 / 人脸头像", GREEN),
    ("地图", "GPS 打点 / 景点级下钻", GREEN),
    ("搜索", "中文语义检索 / 阈值过滤", GREEN),
    ("相册分享", "新建 / 删照片 / 免登录分享链接", GREEN),
]
x, y = 0.9, 2.05
for i, (name, desc, color) in enumerate(feats):
    card(s, x, y, 2.75, 1.55)
    text(s, x + 0.25, y + 0.22, 2.3, 0.35, name, 17, TEXT, bold=True)
    text(s, x + 0.25, y + 0.68, 2.3, 0.7, desc, 12, MUTED)
    bar(s, x + 0.25, y + 1.28, 0.45, 0.045, color)
    x += 2.92
    if i == 3:
        x, y = 0.9, 3.75

card(s, 0.9, 5.55, 11.55, 0.95, CARD2)
text(s, 1.25, 5.75, 11, 0.6, ["技术验证：前后端类型检查 0 error · 前端构建通过 · API 自动化测试 9 个全过",
                              "干净机器 clone → 安装 → 启动 全流程验证通过；断网可运行（模型本地化）"], 13, MUTED)
footer(s, 5, TOTAL)

# ============ 6. 演示 1-2：时间轴 + 人物 ============
s = add_slide()
header(s, "DEMO 1 / 2", "演示① 时间轴　② 人物「和谁」")

card(s, 0.9, 2.0, 5.6, 4.1)
text(s, 1.25, 2.25, 4.9, 0.4, "① 时间轴", 20, ACCENT2, bold=True)
text(s, 1.25, 2.7, 4.9, 3.2, [
    "· 照片按拍摄时间自动分组",
    "· 往下滚自动加载（无限滚动）",
    "· 顶部「往年今日」自动回顾",
    "· 点开大图，键盘切换 + EXIF 信息",
    "",
    "上传即自动：生成缩略图、提取拍摄时间、",
    "提取 GPS、交给 AI 做人脸与语义编码",
], 14, MUTED, line_spacing=1.5)

card(s, 6.85, 2.0, 5.6, 4.1)
text(s, 7.2, 2.25, 4.9, 0.4, "② 人物「和谁」", 20, GREEN, bold=True)
text(s, 7.2, 2.7, 4.9, 3.2, [
    "· 自动检测人脸并归组",
    "· 头像从照片里裁到人脸，不是整图缩略",
    "· 每个人物文件夹里都是同一个人",
    "· 只有检出人脸的单人肖像才进人物库",
    "  风景照和合照都不会进来",
    "",
    "现有数据：9 个人物，如 Mae Jemison 5 张",
], 14, MUTED, line_spacing=1.5)

text(s, 0.9, 6.35, 11.5, 0.4, "技术：insightface buffalo_l（检测 + 512 维特征）→ 与已有人物质心比余弦距离 → 归组", 13, RGBColor(0x64, 0x74, 0x8B))
footer(s, 6, TOTAL)

# ============ 7. 演示 3-4：地图 + 搜索 ============
s = add_slide()
header(s, "DEMO 3 / 4", "演示③ 地图「在哪里」　④ 搜索「拍过什么」")

card(s, 0.9, 2.0, 5.6, 4.1)
text(s, 1.25, 2.25, 4.9, 0.4, "③ 地图「在哪里」", 20, ACCENT2, bold=True)
text(s, 1.25, 2.7, 4.9, 3.2, [
    "· GPS 从照片 EXIF 里读出来，不是写死的",
    "· 按网格聚合：11 个点位、13 张照片",
    "· 点位覆盖北京 / 杭州 / 成都 / 厦门",
    "· 点开某个点位 = 只显示那里拍的照片",
    "",
    "示例：故宫 → 北京_故宫，颐和园 → 北京_颐和园",
    "人像照没有拍摄地点，不会出现在地图上",
], 14, MUTED, line_spacing=1.5)

card(s, 6.85, 2.0, 5.6, 4.1)
text(s, 7.2, 2.25, 4.9, 0.4, "④ 搜索「拍过什么」", 20, GREEN, bold=True)
text(s, 7.2, 2.7, 4.9, 3.2, [
    "· 中文一句话描述，不是关键词匹配",
    "· Chinese-CLIP 把中文与图片编码到同一向量空间",
    "· 算余弦相似度取 Top-K，按阈值过滤",
    "· 库里没有的东西直接说「没找到」",
    "",
    "实测：「大熊猫」0.450  「故宫」0.469",
    "　　　「四川火锅」0.432  「海边日落」0.426",
], 14, MUTED, line_spacing=1.5)

text(s, 0.9, 6.35, 11.5, 0.4, "为什么不用原生 CLIP：它的文本塔是英文语料训练的，对中文 query 几乎无效", 13, RGBColor(0x64, 0x74, 0x8B))
footer(s, 7, TOTAL)

# ============ 8. 演示 5：相册分享 ============
s = add_slide()
header(s, "DEMO 5", "演示⑤ 相册与分享")

card(s, 0.9, 2.05, 5.6, 1.9)
text(s, 1.25, 2.3, 4.9, 0.36, "相册", 19, ACCENT2, bold=True)
text(s, 1.25, 2.75, 4.9, 1.0, ["新建 / 加照片 / 删除", "把一次旅行、一场聚会的照片整理到一起"], 14, MUTED)

card(s, 6.85, 2.05, 5.6, 1.9)
text(s, 7.2, 2.3, 4.9, 0.36, "分享", 19, GREEN, bold=True)
text(s, 7.2, 2.75, 4.9, 1.0, ["生成随机 key 的链接", "对方不用注册、不用登录，打开就能看"], 14, MUTED)

card(s, 0.9, 4.25, 11.55, 1.9, CARD2)
text(s, 1.25, 4.5, 11, 0.36, "安全与隔离", 17, TEXT, bold=True)
text(s, 1.25, 4.95, 11, 1.0, [
    "· 所有查询强制带 ownerId，越权访问返回 404（不泄露资源是否存在）",
    "· AI 向量索引同样按用户隔离，不同用户的照片不会互相污染检索结果",
    "· 分享链接 key 由后端 crypto 随机生成，不可递增猜测",
], 14, MUTED, line_spacing=1.45)
footer(s, 8, TOTAL)

# ============ 9. AI 效果数据 ============
s = add_slide()
header(s, "RESULT", "AI 效果：都是实测数据，不是「应该能跑」")

# 三个大数字
stats = [
    ("98.9%", "检索 Recall@10", "18 条中文查询，17 条完全命中", GREEN),
    ("0.62 s", "单张照片处理（中位）", "人脸检测 + CLIP 编码，纯 CPU", ACCENT2),
    ("34 ms", "语义检索端到端", "中文编码 + 全库余弦排序", ACCENT),
]
x = 0.9
for big, label, note, color in stats:
    card(s, x, 2.05, 3.55, 1.85)
    text(s, x + 0.3, 2.25, 3.0, 0.7, big, 34, color, bold=True)
    text(s, x + 0.3, 2.98, 3.0, 0.32, label, 14, TEXT, bold=True)
    text(s, x + 0.3, 3.35, 3.0, 0.4, note, 11, MUTED)
    x += 3.85

card(s, 0.9, 4.15, 5.6, 2.0)
text(s, 1.25, 4.38, 4.9, 0.34, "检索示例（Top-1）", 15, TEXT, bold=True)
text(s, 1.25, 4.78, 4.9, 1.25, [
    "大熊猫     → 成都_大熊猫      0.450",
    "故宫       → 北京_故宫        0.469",
    "四川火锅   → 成都_四川火锅    0.432",
    "海边日落   → 厦门_沙滩落日    0.426",
], 12, MUTED, line_spacing=1.5)

card(s, 6.85, 4.15, 5.6, 2.0)
text(s, 7.2, 4.38, 4.9, 0.34, "人脸归组阈值标定", 15, TEXT, bold=True)
text(s, 7.2, 4.78, 4.9, 1.25, [
    "同人最大距离   0.4851（26 对）",
    "异人最小距离   0.8242（164 对）",
    "分离间隔       +0.3391",
    "阈值 0.5 → 同人召回 100%，误合并 0%",
], 12, MUTED, line_spacing=1.5)

text(s, 0.9, 6.35, 11.5, 0.4, "详细数据见 docs/ai-report.md（模型选型、性能、评测方法、复现步骤）", 13, RGBColor(0x64, 0x74, 0x8B))
footer(s, 9, TOTAL)

# ============ 10. 技术取舍 ============
s = add_slide()
header(s, "TRADEOFF", "技术取舍：为什么这么「简陋」", "评委最常问的问题，我们先主动回答。")

items = [
    ("为什么用 SQLite 不用 MySQL？", "5000 张照片单文件够用；新人 clone 下来不用装数据库就能跑。真正需要数据库能力的是四种索引，数据模型上做完整了。"),
    ("为什么不用 Redis / 消息队列？", "单张照片处理约 1 秒，同步处理即可；队列是为削峰与重试准备的，我们的并发只是「一次传 20 张」。"),
    ("为什么不用 MinIO？", "图片总量约 25GB，本地文件系统加一个路径字段就够了；对象存储是为水平扩展准备的。"),
    ("为什么不用向量数据库？", "38 条向量全量余弦只要 34ms；5000 条也只有毫秒级。引入 pgvector/Milvus 的运维成本大于收益。"),
]
y = 2.0
for q, a in items:
    card(s, 0.9, y, 11.55, 1.03)
    text(s, 1.2, y + 0.16, 11, 0.32, q, 15, ACCENT2, bold=True)
    text(s, 1.2, y + 0.52, 11, 0.45, a, 12, MUTED)
    y += 1.13

card(s, 0.9, 6.6, 11.55, 0.5, CARD2)
text(s, 1.2, 6.7, 11, 0.32, "原则：只在必要处引入复杂度。真正有技术含量的是 AI 推理与四种索引的数据模型。", 13, ACCENT2, bold=True)
footer(s, 10, TOTAL)

# ============ 11. 进度 ============
s = add_slide()
header(s, "STATUS", "完成情况：功能全部打通，进入交付收尾")

milestones = [
    ("地基：仓库 / 工程 / 登录闭环", 100, GREEN),
    ("上传闭环：上传 → 缩略图 → 时间轴", 100, GREEN),
    ("人物闭环：人脸 → 归组 → 命名", 100, GREEN),
    ("地图闭环：GPS → 打点 → 下钻", 100, GREEN),
    ("搜索闭环：中文描述 → 结果排序", 100, GREEN),
    ("回顾与分享：往年今日 / 免登录链接", 100, GREEN),
    ("AI 效果评测与报告", 100, GREEN),
    ("部署脚本 / 备份 / 干净机器验证", 100, GREEN),
    ("PPT 与演示录屏", 60, AMBER),
]
y = 1.95
for name, pct, color in milestones:
    text(s, 0.9, y + 0.06, 6.6, 0.3, name, 13, TEXT)
    bar(s, 7.6, y + 0.11, 3.4, 0.16, CARD2)
    bar(s, 7.6, y + 0.11, 3.4 * pct / 100, 0.16, color)
    text(s, 11.15, y + 0.04, 1.3, 0.3, f"{pct}%", 13, color, bold=True)
    y += 0.52

card(s, 0.9, 6.65, 11.55, 0.5, CARD2)
text(s, 1.2, 6.75, 11, 0.32, "整体进度 ≈ 95%：功能与工程交付已完成，剩余 PPT 与录屏", 13, GREEN, bold=True)
footer(s, 11, TOTAL)

# ============ 12. 预期 ============
s = add_slide()
header(s, "NEXT", "下一步：从「能演示」到「可交付」")

card(s, 0.9, 2.05, 3.7, 2.5)
text(s, 1.2, 2.28, 3.1, 0.34, "① 演示材料", 16, ACCENT2, bold=True)
text(s, 1.2, 2.72, 3.1, 1.6, ["· 本 PPT", "· 演示录屏（兜底）", "· 现场演示脚本"], 13, MUTED, line_spacing=1.5)

card(s, 4.82, 2.05, 3.7, 2.5)
text(s, 5.12, 2.28, 3.1, 0.34, "② 报告完善", 16, ACCENT2, bold=True)
text(s, 5.12, 2.72, 3.1, 1.6, ["· AI 效果报告（已完成）", "· 测试报告", "· 架构与分工说明"], 13, MUTED, line_spacing=1.5)

card(s, 8.74, 2.05, 3.7, 2.5)
text(s, 9.04, 2.28, 3.1, 0.34, "③ 体验补齐", 16, ACCENT2, bold=True)
text(s, 9.04, 2.72, 3.1, 1.6, ["· 收藏与「仅看收藏」", "· 多选批量操作", "· 回收站 / 归档"], 13, MUTED, line_spacing=1.5)

card(s, 0.9, 4.85, 11.55, 1.7, CARD2)
text(s, 1.25, 5.1, 10.9, 0.36, "最终目标", 18, ACCENT2, bold=True)
text(s, 1.25, 5.55, 10.9, 0.8, "一个能在自己电脑上一条命令跑起来的私人智能相册，完成从上传、整理，到搜索、回顾、分享的完整闭环。",
     15, MUTED)
footer(s, 12, TOTAL)

# ============ 13. 演示路径速查 ============
s = add_slide()
header(s, "CHEATSHEET", "现场演示路径（5 分钟）")

steps = [
    ("1", "时间轴", "13 张照片按月分组；滚到底自动加载；顶部「往年今日」"),
    ("2", "人物", "9 个人物，点 Mae Jemison → 5 张同一人；头像裁到人脸"),
    ("3", "地图", "11 个点位；点故宫 → 只有故宫的照片"),
    ("4", "搜索", "点「熊猫」→ 0.450 命中；「火锅」→ 0.432 命中"),
    ("5", "相册分享", "毕业旅行 → 生成链接 → 无痕窗口免登录打开"),
]
y = 2.0
for num, name, desc in steps:
    card(s, 0.9, y, 11.55, 0.82)
    text(s, 1.15, y + 0.18, 0.5, 0.45, num, 22, ACCENT, bold=True)
    text(s, 1.75, y + 0.24, 2.0, 0.36, name, 16, TEXT, bold=True)
    text(s, 3.8, y + 0.26, 8.4, 0.36, desc, 13, MUTED)
    y += 0.92

text(s, 0.9, 6.65, 11.5, 0.4, "入口：http://localhost:5173　登录：demo@shiyi.local / demo1234　（AI 冷启动约 30 秒）", 12, RGBColor(0x64, 0x74, 0x8B))
footer(s, 13, TOTAL)

# ============ 14. 结尾 ============
s = add_slide()
bar(s, 0, 0, W, 0.09, ACCENT)
text(s, 1.2, 2.6, 11, 0.8, "谢谢　·　欢迎提问", 46, TEXT, bold=True, align=PP_ALIGN.CENTER)
text(s, 1.2, 3.55, 11, 0.5, "拾忆 —— 让照片能被找回来", 22, MUTED, align=PP_ALIGN.CENTER)
bar(s, 5.4, 4.35, 2.5, 0.045, ACCENT)
text(s, 1.2, 4.75, 11, 0.35, "像素合伙人  ·  A / B / C / D 四人组", 15, RGBColor(0x64, 0x74, 0x8B), align=PP_ALIGN.CENTER)
text(s, 1.2, 5.2, 11, 0.35, "github.com/blihio/shiyi", 13, RGBColor(0x47, 0x55, 0x69), align=PP_ALIGN.CENTER)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f"已生成: {OUT}")
print(f"幻灯片数: {len(prs.slides.__iter__.__self__._sldIdLst)}")