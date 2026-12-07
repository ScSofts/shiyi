"""结构校验 PPT：页数、越界、空文本、字号、配色。"""

from pptx import Presentation
from pptx.util import Emu

PATH = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\shiyi\docs\shiyi-deck.pptx"

prs = Presentation(PATH)
W = prs.slide_width
H = prs.slide_height
print(f"幻灯片尺寸: {W/914400:.2f} x {H/914400:.2f} 英寸")
print(f"页数: {len(prs.slides)}\n")

problems = []
for i, slide in enumerate(prs.slides, 1):
    texts = []
    for sh in slide.shapes:
        # 越界检查（允许 0.05 英寸容差）
        tol = Emu(int(0.05 * 914400))
        if sh.left is None or sh.top is None:
            continue
        right = sh.left + (sh.width or 0)
        bottom = sh.top + (sh.height or 0)
        if sh.left < -tol or sh.top < -tol or right > W + tol or bottom > H + tol:
            problems.append(f"  第{i}页 越界: {sh.shape_type} left={sh.left/914400:.2f} top={sh.top/914400:.2f} right={right/914400:.2f} bottom={bottom/914400:.2f}")
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if t:
                texts.append(t.replace("\n", " / "))
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.size and r.font.size.pt < 9:
                            problems.append(f"  第{i}页 字号过小({r.font.size.pt}pt): {r.text[:20]}")

    joined = " | ".join(texts)
    print(f"[{i:>2}] {joined[:120]}")
    if not texts:
        problems.append(f"  第{i}页 没有任何文本（可能是纯色封面）")

print("\n" + "=" * 60)
if problems:
    print(f"发现 {len(problems)} 个问题：")
    for p in problems:
        print(p)
else:
    print("✅ 结构检查通过：无越界、无过小字号、每页都有内容")

# 检查是否所有中文都正常（无乱码）
bad = []
for i, slide in enumerate(prs.slides, 1):
    for sh in slide.shapes:
        if sh.has_text_frame:
            txt = sh.text_frame.text
            if "\ufffd" in txt or "锛" in txt or "鐨" in txt:
                bad.append(f"  第{i}页 疑似乱码: {txt[:40]}")
if bad:
    print("\n⚠️ 乱码检查：")
    for b in bad:
        print(b)
else:
    print("✅ 中文编码正常，无乱码")

print(f"\n文件: {PATH}")