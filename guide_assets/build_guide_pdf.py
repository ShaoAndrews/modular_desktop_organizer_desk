"""Generate Modular_Desk_Console_Assembly_Guide_ZH.pdf modelled closely after
Hybrid_Assembly_Guide_EN.pdf (layout, colour system, part catalog, step cards,
orange insertion arrows, blue callout pills, and footer).
"""

import json
import os
import shutil
import subprocess

JOB_DIR = r"C:\Users\Windows\print3d\jobs\modular_desktop_organizer_desk"
ASSETS = os.path.join(JOB_DIR, "guide_assets")
HANDOFF = os.path.join(JOB_DIR, "handoff")
os.makedirs(HANDOFF, exist_ok=True)

# Copy hero render into handoff folder for easy user access
HERO_SRC = os.path.join(ASSETS, "hero_desk_render.png")
HERO_DST = os.path.join(HANDOFF, "hero_desk_render.png")
shutil.copy2(HERO_SRC, HERO_DST)

with open(os.path.join(ASSETS, "annotations.json"), "r", encoding="utf-8") as f:
    ANN = json.load(f)


def file_uri(path):
    return "file:///" + path.replace("\\", "/")


def render_svg_overlay(step_key, width=1100, height=720, skip_codes=None):
    """Build crisp vector SVG overlay (orange white-outlined arrows + blue callout pills)."""
    skip_codes = set(skip_codes or [])
    data = ANN.get(step_key, {})
    arrows = data.get("arrows", [])
    labels = [lb for lb in data.get("labels", []) if lb["code"] not in skip_codes]

    parts = [
        f'<svg class="ann-svg" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">'
    ]

    # Orange white-stroked chunky insertion arrows (matching Hybrid_Assembly_Guide_EN.pdf)
    for idx, ar in enumerate(arrows):
        x1, y1 = ar["from"][0] * width, ar["from"][1] * height
        x2, y2 = ar["to"][0] * width, ar["to"][1] * height
        dx, dy = x2 - x1, y2 - y1
        dist = (dx * dx + dy * dy) ** 0.5
        if dist < 5:
            continue
        ux, uy = dx / dist, dy / dist
        px, py = -uy, ux

        # Ensure readable minimum arrow length
        if dist < 68:
            midx, midy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            half = 38.0
            x1, y1 = midx - ux * half, midy - uy * half
            x2, y2 = midx + ux * half, midy + uy * half
            dist = 76.0

        head_len = min(34.0, dist * 0.46)
        shaft_w = 9.5
        head_w = 21.5
        bx, by = x2 - ux * head_len, y2 - uy * head_len

        poly_pts = [
            (x1 + px * shaft_w, y1 + py * shaft_w),
            (bx + px * shaft_w, by + py * shaft_w),
            (bx + px * head_w,  by + py * head_w),
            (x2, y2),
            (bx - px * head_w,  by - py * head_w),
            (bx - px * shaft_w, by - py * shaft_w),
            (x1 - px * shaft_w, y1 - py * shaft_w),
        ]
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in poly_pts)
        parts.append(
            f'<polygon points="{pts_str}" fill="#F06014" stroke="#FFFFFF" stroke-width="6.5" stroke-linejoin="round"/>'
        )

    # Blue-outlined white callout pills with leader lines & anchor dots
    for lb in labels:
        tx, ty = lb["pt"][0] * width, lb["pt"][1] * height
        ox, oy = lb["offset"][0] * width, lb["offset"][1] * height
        lx = max(84.0, min(width - 84.0, tx + ox))
        ly = max(52.0, min(height - 52.0, ty + oy))
        code = lb["code"]
        pill_w = max(98.0, len(code) * 30.0 + 36.0) if any(ord(c) > 127 for c in code) else max(94.0, len(code) * 23.0 + 32.0)
        pill_h = 48.0
        parts.append(
            f'<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#2B729E" stroke-width="3.2" stroke-linecap="round"/>'
        )
        parts.append(
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="6.5" fill="#2B729E" stroke="#FFFFFF" stroke-width="2.8"/>'
        )
        parts.append(
            f'<rect x="{lx - pill_w/2:.1f}" y="{ly - pill_h/2:.1f}" width="{pill_w:.1f}" height="{pill_h:.1f}" rx="10" fill="#FFFFFF" stroke="#2B729E" stroke-width="3.6"/>'
        )
        parts.append(
            f'<text x="{lx:.1f}" y="{ly + 10.5:.1f}" text-anchor="middle" font-family="Microsoft YaHei, Segoe UI, sans-serif" font-size="28" font-weight="700" fill="#1E4B68">{code}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


CATALOG_ITEMS = [
    ("P01", "左侧功能仓",      "68.8° 抽屉 + 伸缩线", 1),
    ("P02", "音响仓左段",      "端壁 + 后立柱 + 托座", 1),
    ("P03", "音响仓中段",      "90 mm 按键豁口",      1),
    ("P04", "音响仓右段",      "端壁 + 后立柱 + 托座", 1),
    ("P05", "分线器斜面仓",    "齐平窗 + W122 充槽",  1),
    ("P06", "斜脸双色抽屉",    "6 格 + 橙色拉手",     1),
    ("P07", "斜置伸缩线盒",    "斜面共面 · M3×12 后锁", 1),
    ("P08", "分线器压紧背盖",  "M3×14 ×4 前移顶紧",   1),
    ("P09", "背面沉头连桥",    "M3×12 ×4 / 条",       4),
    ("P10", "底面齐平连桥",    "底面沉平 · M3×12 ×2", 4),
    ("P11", "锁死托架+前立柱",  "19° · M3×14+M3×18",   2),
    ("P12", "锁死手表充座",    "M3×12 ×2 · 压筋+卡线", 1),
]

catalog_html = []
for code, name, sub, qty in CATALOG_ITEMS:
    qty_badge = f'<span class="qty-badge">×{qty}</span>' if qty > 1 else ""
    img_url = file_uri(os.path.join(ASSETS, f"catalog_{code}.png"))
    catalog_html.append(f"""
      <div class="part-card">
        <div class="part-head">
          <span class="part-code">{code}</span>
          {qty_badge}
        </div>
        <div class="part-img-wrap">
          <img src="{img_url}" alt="{code}"/>
        </div>
        <div class="part-name">{name}</div>
        <div class="part-sub">{sub}</div>
      </div>
    """)

# Page 2 Steps (01-04)
# Note: in rear-view step_01, P10 is hidden behind the back panel; step_03 is front view showing P10 directly!
ANN["step_01"]["arrows"] = ANN["step_01"]["arrows"][:1]

STEPS_P2 = [
    (
        "01", "沉头螺丝刚性拼接左侧与音响左段", "新增：P01, P02, P09, P10 + M3×12 ×6 + 螺母 ×6", "背面视图",
        "step_01", {"P10"},
        "先在 P01/P02 背面沉孔凸台与底板顶面六角槽内嵌放 6 枚 M3 六角螺母；对齐接缝后，背面扣上连桥 P09 拧入 4× M3×12，底面嵌入齐平连桥 P10 拧入 2× M3×12（螺头完全齐平）。"
    ),
    (
        "02", "依次接续音响中段与右段并锁紧", "新增：P03, P04, P09 ×2, P10 ×2 + M3×12 ×12", "背面视图",
        "step_02", {"P10"},
        "按 P02 → P03 → P04 顺序拼接音响通长仓，内置左右端承重壁与双隐藏后立柱将自动就位；在两道接缝分别装入背面连桥 P09（各 4× M3×12）与底面连桥 P10（各 2× M3×12）并配六角螺母锁死。"
    ),
    (
        "03", "拼接右侧分线器斜面仓（先锁底桥）", "新增：P05, P10 + M3×12 ×2 + 螺母 ×2", "正面视图",
        "step_03", set(),
        "将等高 102.5 mm 的分线器斜面仓 P05 与 P04 右端贴齐，在底板内六角槽嵌入 2 枚 M3 螺母并从底面装入齐平连桥 P10，拧紧 2× M3×12 定位（背面连桥 P09 待步骤 07 装完分线器背盖后再锁）。"
    ),
    (
        "04", "滑入左侧斜脸双色分格抽屉", "新增：P06", "正面视图",
        "step_04", set(),
        "将带橙色斜角拉手的 2×3 分格抽屉 P06 从正面平顺滑入 P01 左下方仓位（预留 0.20 mm 滑配间隙，拉出顺滑且前脸与 68.85° 主斜面共面）。"
    ),
]

STEPS_P3 = [
    (
        "05", "斜置装入海备思伸缩线并背面拧紧", "新增：P07 + 伸缩线 + M3×12 ×2 + 螺母 ×2", "正面视图",
        "step_05", set(),
        "将海备思主体沿 21.15° 倾角斜向塞入橙色专用盒 P07，使 Type-C 磁吸端与斜面共面贴齐，整盒滑入 P01 右槽后在背壁嵌入 2 枚 M3 螺母，从背板外侧拧入 2× M3×12 沉头螺丝锁死。"
    ),
    (
        "06", "正面推入 HP 条形音响", "装入：HP RGB 条形音响", "正面视图",
        "step_06", set(),
        "将音响电源线穿出背板宽线槽（绕过隐藏后立柱下方斜口），从正面平推音响至底板后限位挡条；P03 前缘 90 mm 豁口正对顶部 3 枚功能键。"
    ),
    (
        "07", "装入分线器并用 M3×14 压紧背盖与终锁", "新增：P08, P09 + M3×14 ×4 + M3×12 ×4", "背面视图",
        "step_07", set(),
        "将 Blueendless 分线器从 P05 背面滑入至 3.5 mm 前壁窗口完全齐平；在 P05 后四角嵌入 4 枚 M3 螺母并用 4× M3×14 锁紧压紧背盖 P08，最后跨 P04/P08 扣上第 4 条连桥 P09 拧紧 4× M3×12。"
    ),
    (
        "08", "锁死托架、双前柱与手表充座完工", "新增：P11 ×2套, P12 + M3×14 ×4 + M3×18 ×4 + M3×12 ×2", "正面实景",
        "hero", set(),
        "用 4× M3×14 锁死双托架并用 4× M3×18 锁死 2 根可拆前立柱；用 2× M3×12 将 P12 手表充座锁在 P01 顶面，压入 Zokd 圆饼并卡紧线尾，放入 W122 无线充完工！"
    ),
]


def render_step_card(step):
    num, title, add_txt, view_txt, key, skip, desc = step
    if key == "hero":
        img_url = file_uri(HERO_SRC)
        media = f'<img class="hero-card-img" src="{img_url}" alt="Completed desktop console"/>'
        add_cls = "step-add completed"
    else:
        img_url = file_uri(os.path.join(ASSETS, f"{key}.png"))
        svg = render_svg_overlay(key, skip_codes=skip)
        media = f'<div class="step-canvas"><img src="{img_url}" alt="Step {num}"/>{svg}</div>'
        add_cls = "step-add"
    return f"""
    <div class="step-card">
      <div class="step-header">
        <span class="step-badge">{num}</span>
        <span class="step-title">{title}</span>
      </div>
      <div class="step-meta">
        <span class="{add_cls}">{add_txt}</span>
        <span class="step-view">{view_txt}</span>
      </div>
      <div class="step-visual">
        {media}
      </div>
      <div class="step-desc">{desc}</div>
    </div>
    """


html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>模块化桌面收纳系统 — 组装图纸与说明书</title>
<style>
  @page {{
    size: 210mm 297mm;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #EFF3F1;
    font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif;
    color: #1F2D2C;
  }}
  .page {{
    width: 210mm;
    height: 297mm;
    background: #EFF3F1;
    position: relative;
    padding: 0 11mm 10mm 11mm;
    display: flex;
    flex-direction: column;
    page-break-after: always;
    overflow: hidden;
  }}
  .page:last-child {{
    page-break-after: auto;
  }}
  .top-bar {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 4.5mm;
    background: #14857C;
  }}
  .header {{
    margin-top: 8.5mm;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 4mm;
  }}
  .title {{
    font-size: 21pt;
    font-weight: 800;
    letter-spacing: 0.4px;
    color: #1B2928;
    line-height: 1.15;
  }}
  .subtitle {{
    font-size: 11pt;
    font-weight: 700;
    color: #2B3B3A;
    margin-top: 1.5mm;
  }}
  .subnote {{
    font-size: 8.2pt;
    color: #677674;
    margin-top: 1mm;
  }}
  .page-num-top {{
    font-size: 11pt;
    font-weight: 700;
    color: #14857C;
    margin-top: 1.5mm;
  }}

  /* Page 1 Overview row */
  .overview-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4mm;
    margin-bottom: 3.5mm;
  }}
  .overview-card {{
    background: #FFFFFF;
    border: 1px solid #D8E2DE;
    border-radius: 8px;
    padding: 3mm 3.5mm 2.5mm 3.5mm;
    box-shadow: 0 1px 3px rgba(18, 36, 33, 0.04);
  }}
  .overview-label {{
    font-size: 9pt;
    font-weight: 800;
    color: #14857C;
    letter-spacing: 0.6px;
    margin-bottom: 1mm;
  }}
  .overview-card img {{
    width: 100%;
    height: 54mm;
    object-fit: contain;
    display: block;
  }}

  /* Legend strip */
  .legend-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 3mm;
    margin-bottom: 3.5mm;
  }}
  .legend-pill {{
    background: #FFFFFF;
    border: 1px solid #DCE5E1;
    border-radius: 6px;
    padding: 1.8mm 3mm;
    display: flex;
    align-items: center;
    gap: 2mm;
    font-size: 8.2pt;
    font-weight: 600;
    color: #293837;
  }}
  .dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
  }}

  /* Part catalog grid (6 cols x 2 rows) */
  .catalog-grid {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 2.0mm;
    margin-bottom: 3.5mm;
  }}
  .part-card {{
    background: #FFFFFF;
    border: 1px solid #D8E2DE;
    border-radius: 7px;
    padding: 2mm 2.2mm 2.2mm 2.2mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    box-shadow: 0 1px 2px rgba(18, 36, 33, 0.03);
  }}
  .part-head {{
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.8mm;
  }}
  .part-code {{
    font-size: 8.8pt;
    font-weight: 800;
    color: #14857C;
  }}
  .qty-badge {{
    font-size: 7.5pt;
    font-weight: 800;
    color: #FFFFFF;
    background: #EE6218;
    border-radius: 99px;
    padding: 0.3mm 1.8mm;
    line-height: 1.3;
  }}
  .part-img-wrap {{
    width: 100%;
    height: 33mm;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .part-img-wrap img {{
    max-width: 96%;
    max-height: 100%;
    object-fit: contain;
  }}
  .part-name {{
    font-size: 8.2pt;
    font-weight: 700;
    color: #1F2D2C;
    margin-top: 1.2mm;
    text-align: center;
    line-height: 1.2;
  }}
  .part-sub {{
    font-size: 6.8pt;
    color: #6B7B79;
    margin-top: 0.6mm;
    text-align: center;
    line-height: 1.2;
  }}

  /* Page 1 Bottom notes */
  .bottom-notes {{
    display: grid;
    grid-template-columns: 1.45fr 1fr;
    gap: 5mm;
    margin-top: auto;
    margin-bottom: 4mm;
    align-items: stretch;
  }}
  .before-box {{
    background: #E2F0ED;
    border: 1px solid #BBDAD4;
    border-radius: 8px;
    padding: 3.5mm 4.5mm;
  }}
  .before-title {{
    font-size: 9pt;
    font-weight: 800;
    color: #0E6E66;
    margin-bottom: 1.5mm;
    letter-spacing: 0.4px;
  }}
  .before-text {{
    font-size: 8.2pt;
    color: #2B3D3B;
    line-height: 1.55;
  }}
  .right-notes {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3.5mm;
    padding: 1mm 1mm;
  }}
  .warn-title {{
    font-size: 8.8pt;
    font-weight: 800;
    color: #D95512;
    margin-bottom: 0.8mm;
  }}
  .stat-title {{
    font-size: 8.8pt;
    font-weight: 800;
    color: #1E2C2B;
    margin-bottom: 0.8mm;
  }}
  .note-body {{
    font-size: 8pt;
    color: #5B6B69;
    line-height: 1.45;
  }}

  /* Steps Grid (Pages 2 & 3: 2x2 cards) */
  .steps-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: 1fr 1fr;
    gap: 4.5mm;
    flex: 1;
    margin-bottom: 4.5mm;
  }}
  .step-card {{
    background: #FFFFFF;
    border: 1px solid #D8E2DE;
    border-radius: 9px;
    padding: 3.5mm 4mm 3.5mm 4mm;
    display: flex;
    flex-direction: column;
    box-shadow: 0 1px 3px rgba(18, 36, 33, 0.04);
  }}
  .step-header {{
    display: flex;
    align-items: center;
    gap: 2.5mm;
    margin-bottom: 2mm;
  }}
  .step-badge {{
    width: 7mm;
    height: 7mm;
    border-radius: 50%;
    background: #14857C;
    color: #FFFFFF;
    font-size: 9.5pt;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .step-title {{
    font-size: 10.5pt;
    font-weight: 800;
    color: #1C2B2A;
    line-height: 1.2;
  }}
  .step-meta {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.5mm;
  }}
  .step-add {{
    font-size: 8pt;
    font-weight: 700;
    color: #14857C;
  }}
  .step-add.completed {{
    color: #D95512;
  }}
  .step-view {{
    font-size: 7.5pt;
    font-weight: 700;
    color: #6B7B79;
    letter-spacing: 0.4px;
  }}
  .step-visual {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    overflow: hidden;
    margin: 0.5mm 0 2mm 0;
  }}
  .step-canvas {{
    position: relative;
    width: 100%;
    aspect-ratio: 1100 / 720;
    max-height: 100%;
  }}
  .step-canvas img {{
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
  }}
  .ann-svg {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }}
  .hero-card-img {{
    width: 100%;
    max-height: 100%;
    object-fit: contain;
    border-radius: 6px;
    border: 1px solid #E2E8E5;
  }}
  .step-desc {{
    border-top: 1px solid #E9EFEC;
    padding-top: 2.2mm;
    font-size: 8.2pt;
    color: #314240;
    line-height: 1.5;
    min-height: 13mm;
  }}

  /* Footer */
  .footer {{
    border-top: 1px solid #D1DDD8;
    padding-top: 2mm;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    font-size: 7.5pt;
    color: #70807E;
    line-height: 1.45;
  }}
  .footer-page {{
    font-size: 8.5pt;
    font-weight: 700;
    color: #14857C;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: OVERVIEW & PART CATALOG ==================== -->
<div class="page">
  <div class="top-bar"></div>
  <div class="header">
    <div>
      <div class="title">模块化桌面收纳系统</div>
      <div class="subtitle">组装前零件识别清单</div>
      <div class="subnote">适配 H3C / X2D · 800×138×102.5 mm · 零件未按统一比例缩放 · 橙色箭头 = 装入方向</div>
    </div>
    <div class="page-num-top">01 / 03</div>
  </div>

  <div class="overview-grid">
    <div class="overview-card">
      <div class="overview-label">FRONT 正面视图</div>
      <img src="{file_uri(os.path.join(ASSETS, 'overview_front.png'))}" alt="Front view"/>
    </div>
    <div class="overview-card">
      <div class="overview-label">REAR 背面视图</div>
      <img src="{file_uri(os.path.join(ASSETS, 'overview_rear.png'))}" alt="Rear view"/>
    </div>
  </div>

  <div class="legend-row">
    <div class="legend-pill"><span class="dot" style="background:#D9DFE2;border:1px solid #9AA5A8"></span>白色主体（P01–P05）</div>
    <div class="legend-pill"><span class="dot" style="background:#EE6218"></span>活力橙功能件与锁扣</div>
    <div class="legend-pill"><span class="dot" style="background:#14857C"></span>步骤图：本步新增件</div>
    <div class="legend-pill"><span class="dot" style="background:#7A848A"></span>步骤图：已装参考件</div>
  </div>

  <div class="catalog-grid">
    {''.join(catalog_html)}
  </div>

  <div class="bottom-notes">
    <div class="before-box">
      <div class="before-title">开始前须知 · BEFORE YOU START（V2 沉头螺丝硬锁版）</div>
      <div class="before-text">
        按 100% 比例、0.20 mm 层高无支撑打印全部 5 盘（4 盘纯单色免擦料塔 + 1 盘双色抽屉）。全机采用工业级 90° 沉头螺丝（螺头完全齐平不外凸）+ 六角防转螺母凹槽，零胶水可反复拆装。
      </div>
    </div>
    <div class="right-notes">
      <div>
        <div class="warn-title">五金紧固件清单（全机仅用 3 种现货长度）</div>
        <div class="note-body">M3×12 沉头平尾 ×28（连桥 24 + 伸缩线盒 2 + 手表充座 2）；M3×14 ×8（分线器背盖 4 + 托架锁顶 4）；M3×18 ×4（双可拆前立柱上下锁死）；标准 M3 六角螺母 ×40。</div>
      </div>
      <div>
        <div class="stat-title">共 22 个 3D 打印件 · 前后四腿彻底零下沉</div>
        <div class="note-body">800×138×102.5 mm，双可拆前立柱 + 双隐藏后立柱 + 左右端壁；总耗材 1541 g，5 盘总耗时 33h 06m。</div>
      </div>
    </div>
  </div>

  <div class="footer">
    <div>
      模块化桌面收纳系统 V2（M3 沉头硬锁 + 斜置伸缩线 + 齐平分线器 + 双前立柱锁死托架）｜22 个打印件<br/>
      全部插图均由真实 Blender 组装模型渲染生成，橙色箭头指示装入方向。
    </div>
    <div class="footer-page">1 / 3</div>
  </div>
</div>

<!-- ==================== PAGE 2: STEPS 01 - 04 ==================== -->
<div class="page">
  <div class="top-bar"></div>
  <div class="header">
    <div>
      <div class="title">模块化桌面收纳系统</div>
      <div class="subtitle">主体拼接与抽屉安装</div>
      <div class="subnote">彩色 = 本步新增部件 ｜ 灰色 = 已装参考部件</div>
    </div>
    <div class="page-num-top">02 / 03</div>
  </div>

  <div class="steps-grid">
    {''.join(render_step_card(s) for s in STEPS_P2)}
  </div>

  <div class="footer">
    <div>
      模块化桌面收纳系统 V2｜全机 M3 沉头螺丝 + 六角螺母硬锁，所有单件尺寸 ≤ 176×138×102.5 mm<br/>
      全部插图均由真实 Blender 组装模型渲染生成，橙色箭头指示装入方向。
    </div>
    <div class="footer-page">2 / 3</div>
  </div>
</div>

<!-- ==================== PAGE 3: STEPS 05 - 08 ==================== -->
<div class="page">
  <div class="top-bar"></div>
  <div class="header">
    <div>
      <div class="title">模块化桌面收纳系统</div>
      <div class="subtitle">功能模块装机、设备入仓与完工效果</div>
      <div class="subnote">步骤 05–07 装入伸缩线、条形音响与分线器 ｜ 步骤 08 为全彩桌面实景完工效果</div>
    </div>
    <div class="page-num-top">03 / 03</div>
  </div>

  <div class="steps-grid">
    {''.join(render_step_card(s) for s in STEPS_P3)}
  </div>

  <div class="footer">
    <div>
      模块化桌面收纳系统｜兼容 Bambu Lab H3C / X2D 切片打印<br/>
      全部插图均由真实 Blender 组装模型渲染生成，橙色箭头指示装入方向。
    </div>
    <div class="footer-page">3 / 3</div>
  </div>
</div>

</body>
</html>
"""

html_path = os.path.join(ASSETS, "assembly_guide.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

pdf_out = os.path.join(HANDOFF, "Modular_Desk_Console_Assembly_Guide_ZH.pdf")
edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

cmd = [
    edge_exe,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={pdf_out}",
    file_uri(html_path),
]
res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
print("Edge exit:", res.returncode)
if res.stderr:
    print("stderr:", res.stderr[:400])
print("PDF saved to:", pdf_out, "size:", os.path.getsize(pdf_out) if os.path.exists(pdf_out) else 0)
