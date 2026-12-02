#!/usr/bin/env python3
"""评审 PPT：小艺视觉升级 · 百科推荐方案（背景、问题、方案对比、评审点、建议路线）。

沿用 build_xiaoyi_camera_uec_ppt.py 的版式；架构图取自 docs/diagrams/vision_upgrade/（由
artifacts/vision_upgrade/fig*.py 生成）。
"""

import os

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "..", "docs", "diagrams", "vision_upgrade")
OUT_NAME = "小艺视觉升级_百科推荐方案评审.pptx"

# ---------- 调色 ----------
INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LINE = RGBColor(0xCB, 0xD5, 0xE1)
PANEL = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

ACCENT = RGBColor(0x4F, 0x46, 0xE5)        # 靛蓝：标题/强调
ACCENT_SOFT = RGBColor(0xEE, 0xF2, 0xFF)

CAM = RGBColor(0x25, 0x63, 0xEB)           # 相机 App / 框架 / HAL
CAM_SOFT = RGBColor(0xDB, 0xEA, 0xFE)
CAM_PANEL = RGBColor(0xF0, 0xF6, 0xFF)

XY = RGBColor(0x05, 0x96, 0x69)            # 小艺 UEC
XY_SOFT = RGBColor(0xD1, 0xFA, 0xE5)
XY_PANEL = RGBColor(0xF0, 0xFD, 0xF6)

DEP = RGBColor(0xD9, 0x77, 0x06)           # 深度 / 拍摄旁路
DEP_SOFT = RGBColor(0xFE, 0xF3, 0xC7)

RISK = RGBColor(0xE1, 0x1D, 0x48)
RISK_SOFT = RGBColor(0xFF, 0xE4, 0xE6)
WARN = RGBColor(0xCA, 0x8A, 0x04)
WARN_SOFT = RGBColor(0xFE, 0xF9, 0xC3)

GREY = RGBColor(0x94, 0xA3, 0xB8)
GREY_SOFT = RGBColor(0xF1, 0xF5, 0xF9)

FONT = "Microsoft YaHei"
TOTAL = 17
SW, SH = 13.333, 7.5


# ---------- 基础工具 ----------
def _style_run(run, size, bold, color):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    r_pr = run._r.get_or_add_rPr()
    ea = r_pr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(r_pr, qn("a:ea"))
    ea.set("typeface", FONT)


def text(slide, x, y, w, h, content, size=12, bold=False, color=INK,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=4):
    """多行文本框；content 可为 str 或 [(str, size, bold, color), ...] / [str, ...]。"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(1)
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if i:
            p.space_before = Pt(spacing)
        if isinstance(line, tuple):
            s, sz, b, c = (line + (size, bold, color))[:4]
            r = p.add_run()
            r.text = s
            _style_run(r, sz, b, c)
        else:
            r = p.add_run()
            r.text = line
            _style_run(r, size, bold, color)
    return tb


def shape(slide, kind, x, y, w, h, fill=None, line=None, line_w=1.0, dashed=False, radius=None):
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
        if dashed:
            ln = s.line._get_or_add_ln()
            d = etree.SubElement(ln, qn("a:prstDash"))
            d.set("val", "dash")
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.shadow.inherit = False
    return s


def rrect(slide, x, y, w, h, fill=None, line=None, line_w=1.0, dashed=False, radius=0.12):
    return shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, line_w, dashed, radius)


def rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0, dashed=False):
    return shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, fill, line, line_w, dashed)


def fill_text(s, lines, size=12, bold=False, color=INK, align=PP_ALIGN.CENTER,
              anchor=MSO_ANCHOR.MIDDLE, spacing=2):
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(5)
    tf.margin_top = tf.margin_bottom = Pt(3)
    lines = lines if isinstance(lines, list) else [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if i:
            p.space_before = Pt(spacing)
        if isinstance(line, tuple):
            s_, sz, b, c = (line + (size, bold, color))[:4]
            r = p.add_run()
            r.text = s_
            _style_run(r, sz, b, c)
        else:
            r = p.add_run()
            r.text = line
            _style_run(r, size, bold, color)
    return s


def node(slide, x, y, w, h, title, sub=None, color=CAM, soft=CAM_SOFT,
         title_size=12, sub_size=9.5, outline=True, fill=None):
    """带色条的节点：白底/浅底 + 左侧色条 + 标题/副标题。"""
    s = rrect(slide, x, y, w, h, fill=fill or WHITE, line=color if outline else None, line_w=1.0)
    rect(slide, x + 0.03, y + 0.12, 0.06, h - 0.24, fill=color)
    lines = [(title, title_size, True, INK)]
    if sub:
        for ln in sub.split("\n"):
            lines.append((ln, sub_size, False, MUTED))
    tb = text(slide, x + 0.14, y, w - 0.2, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, spacing=1)
    return s


def pill(slide, x, y, w, h, label, color, size=10, text_color=WHITE):
    s = rrect(slide, x, y, w, h, fill=color, radius=0.5)
    fill_text(s, label, size=size, bold=True, color=text_color)
    return s


def badge(slide, cx, cy, n, color=ACCENT, r=0.17, size=10):
    s = shape(slide, MSO_SHAPE.OVAL, cx - r, cy - r, 2 * r, 2 * r, fill=color)
    fill_text(s, str(n), size=size, bold=True, color=WHITE)
    s.text_frame.margin_left = s.text_frame.margin_right = Pt(0)
    return s


def connector(slide, x1, y1, x2, y2, color=GREY, width=1.25, head=True, tail=False,
              dashed=False, elbow=False):
    kind = MSO_CONNECTOR.ELBOW if elbow else MSO_CONNECTOR.STRAIGHT
    c = slide.shapes.add_connector(kind, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dashed:
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", "dash")
    if tail:
        e = etree.SubElement(ln, qn("a:headEnd"))
        e.set("type", "triangle")
        e.set("w", "med")
        e.set("len", "med")
    if head:
        e = etree.SubElement(ln, qn("a:tailEnd"))
        e.set("type", "triangle")
        e.set("w", "med")
        e.set("len", "med")
    return c


def edge_label(slide, cx, cy, w, label, color=MUTED, size=9, bg=WHITE):
    s = rrect(slide, cx - w / 2, cy - 0.13, w, 0.26, fill=bg, line=None, radius=0.3)
    fill_text(s, label, size=size, bold=False, color=color)
    s.text_frame.margin_top = s.text_frame.margin_bottom = Pt(0)
    return s


def diamond(slide, cx, cy, w, h, label, color=ACCENT, soft=ACCENT_SOFT, size=10):
    s = shape(slide, MSO_SHAPE.DIAMOND, cx - w / 2, cy - h / 2, w, h, fill=soft, line=color, line_w=1.25)
    fill_text(s, label, size=size, bold=True, color=INK)
    return s


def panel(slide, x, y, w, h, title=None, color=ACCENT, fill=PANEL, dashed=False, title_size=11):
    p = rrect(slide, x, y, w, h, fill=fill, line=LINE, line_w=0.75, dashed=dashed, radius=0.06)
    if title:
        pill(slide, x + 0.18, y - 0.16, max(1.4, 0.16 * len(title) + 0.5), 0.32, title, color, size=title_size)
    return p


def blank(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, SW, SH, fill=WHITE)
    return s


def header(slide, title, caption=None, page=None):
    rect(slide, 0.6, 0.42, 0.09, 0.62, fill=ACCENT)
    text(slide, 0.85, 0.34, 11.5, 0.45, title, size=24, bold=True, color=INK)
    if caption:
        text(slide, 0.85, 0.78, 11.8, 0.3, caption, size=12, color=MUTED)
    rect(slide, 0.6, 7.02, 12.13, 0.012, fill=LINE)
    text(slide, 0.6, 7.08, 6, 0.3, "小艺视觉升级 · 百科推荐方案评审", size=9, color=GREY)
    if page:
        text(slide, 11.7, 7.08, 1.03, 0.3, f"{page} / {TOTAL}", size=9, color=GREY, align=PP_ALIGN.RIGHT)


def legend(slide, x, y, items, size=9):
    cx = x
    for color, label in items:
        rect(slide, cx, y + 0.07, 0.22, 0.12, fill=color)
        text(slide, cx + 0.28, y, 1.6, 0.26, label, size=size, color=MUTED)
        cx += 0.28 + 0.12 * len(label) + 0.35


def bullets(slide, x, y, w, h, items, size=11, color=INK, spacing=5, marker="•", marker_color=ACCENT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if i:
            p.space_before = Pt(spacing)
        r = p.add_run()
        r.text = marker + " "
        _style_run(r, size, True, marker_color)
        if isinstance(item, tuple):
            r1 = p.add_run()
            r1.text = item[0]
            _style_run(r1, size, True, color)
            r2 = p.add_run()
            r2.text = item[1]
            _style_run(r2, size, False, color)
        else:
            r1 = p.add_run()
            r1.text = item
            _style_run(r1, size, False, color)
    return tb


# ---------- 表格 ----------
NO_STYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
OK = RGBColor(0x15, 0x80, 0x3D)
OK_SOFT = RGBColor(0xDC, 0xFC, 0xE7)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
TEAL_SOFT = RGBColor(0xE6, 0xF5, 0xF3)
PURPLE = RGBColor(0x7C, 0x3A, 0xED)
PURPLE_SOFT = RGBColor(0xED, 0xE9, 0xFE)
ORANGE = RGBColor(0xEA, 0x58, 0x0C)
ORANGE_SOFT = RGBColor(0xFF, 0xED, 0xD5)

TONE = {"ok": (OK, OK_SOFT), "bad": (RISK, RISK_SOFT), "warn": (WARN, WARN_SOFT), "mid": (INK, WHITE)}


def _cell_border(cell, color="CBD5E1", w=9525):
    tc_pr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tc_pr.find(qn(tag))
        if old is not None:
            tc_pr.remove(old)
        ln = etree.SubElement(tc_pr, qn(tag), w=str(w), cap="flat", cmpd="sng", algn="ctr")
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=color)
        etree.SubElement(ln, qn("a:prstDash"), val="solid")


def table(slide, x, y, widths, rows, heights, size=10, header_fill=INK, header_size=10.5, fills=None,
          first_col_fill=GREY_SOFT, align_first=PP_ALIGN.LEFT, align=PP_ALIGN.LEFT):
    """rows[i][j] 可以是 str，或 (str, tone)，tone ∈ ok/bad/warn/mid，或 (str, color, bold)。"""
    fills = fills or {}
    n_r, n_c = len(rows), len(widths)
    shp = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    tbl = shp.table
    tbl_pr = tbl._tbl.tblPr
    sid = tbl_pr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tbl_pr, qn("a:tableStyleId"))
    sid.text = NO_STYLE
    tbl.first_row = False
    tbl.horz_banding = False
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)
    for i, h in enumerate(heights):
        tbl.rows[i].height = Inches(h)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            color, bold, bg = INK, False, WHITE
            if isinstance(val, tuple):
                if len(val) == 2:
                    val, tone = val
                    color, bg = TONE[tone]
                    bold = tone != "mid"
                else:
                    val, color, bold = val
            if i == 0:
                bg, color, bold = header_fill, WHITE, True
            elif j == 0 and first_col_fill is not None:
                bg, bold = first_col_fill, True
            bg = fills.get((i, j), bg)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.margin_left = cell.margin_right = Pt(5)
            cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            _cell_border(cell)
            tf = cell.text_frame
            tf.word_wrap = True
            for k, ln in enumerate(str(val).split("\n")):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                p.alignment = (PP_ALIGN.CENTER if i == 0 else (align_first if j == 0 else align))
                r = p.add_run()
                r.text = ln
                _style_run(r, header_size if i == 0 else size, bold, color)
    return tbl


def card(slide, x, y, w, h, title, lines, color, soft=WHITE, title_size=13, size=10.5, num=None, spacing=4):
    rrect(slide, x, y, w, h, fill=soft, line=LINE, line_w=0.75, radius=0.06)
    rect(slide, x, y, w, 0.07, fill=color)
    tx = x + 0.2
    if num is not None:
        badge(slide, x + 0.33, y + 0.38, num, color=color, r=0.17, size=11)
        tx = x + 0.62
    text(slide, tx, y + 0.18, w - (tx - x) - 0.15, 0.4, title, size=title_size, bold=True, color=color)
    bullets(slide, x + 0.2, y + 0.62, w - 0.35, h - 0.7, lines, size=size, marker_color=color, spacing=spacing)


def picture(slide, name, x, y, w=None, h=None):
    path = os.path.join(FIG_DIR, name)
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), **kw)
    pic.line.color.rgb = LINE
    pic.line.width = Pt(0.75)
    return pic


def side_notes(slide, x, y, w, h, title, items, color):
    panel(slide, x, y, w, h, title, color, fill=PANEL)
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.3), Inches(w - 0.3), Inches(h - 0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for head, body in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        if not first:
            p.space_before = Pt(9)
        first = False
        r = p.add_run()
        r.text = head
        _style_run(r, 11.5, True, color)
        for ln in body:
            p2 = tf.add_paragraph()
            p2.space_before = Pt(2)
            r2 = p2.add_run()
            r2.text = "· " + ln
            _style_run(r2, 10, False, INK)


# ======================================================================
def build():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    def PG():
        return len(prs.slides)

    # ------------------------------------------------------------ 1 封面
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, SW, SH, fill=WHITE)
    rect(s, 0, 0, 5.4, SH, fill=ACCENT)
    rect(s, 5.4, 0, 0.06, SH, fill=RGBColor(0x37, 0x30, 0xA3))
    text(s, 0.6, 1.5, 4.5, 0.4, "方案评审", size=13, bold=True, color=RGBColor(0xC7, 0xD2, 0xFE))
    text(s, 0.6, 2.0, 4.6, 2.2, [
        ("小艺视觉升级", 34, True, WHITE),
        ("百科推荐方案", 34, True, WHITE),
    ], spacing=2)
    text(s, 0.6, 3.9, 4.5, 1.4, [
        ("实时预览认出动植物 / 建筑", 13, False, RGBColor(0xE0, 0xE7, 0xFF)),
        ("chip 贴物体出名字 → 点开百科卡片 → 接着问", 13, False, RGBColor(0xE0, 0xE7, 0xFF)),
    ], spacing=4)
    text(s, 0.6, 6.55, 4.6, 0.6, [
        ("评审对象：产品 · 视觉端 · hivision 云 · 大搜 · 分发服务 · HAL · 法务", 10, False,
         RGBColor(0xC7, 0xD2, 0xFE))])
    cx0 = 6.3
    steps = [("对准取景", "动植物 / 建筑", CAM, CAM_SOFT), ("稳定 + 持续", "200–300ms 稳定帧，目标持续 300–500ms", CAM, CAM_SOFT),
             ("认成一个实体", "实体 ID · 置信度 · 上位类", XY, XY_SOFT), ("chip 贴物体", "卡片库标准名 + 一句简介", XY, XY_SOFT),
             ("点开百科卡片", "同一实体 ID，预生成，点开即显", DEP, DEP_SOFT), ("接着问", "对话带实体 ID，不再看图重认", DEP, DEP_SOFT)]
    for i, (t, sub, c, sf) in enumerate(steps):
        y = 1.0 + i * 0.92
        n = rrect(s, cx0 + 0.9, y, 5.3, 0.66, fill=sf, line=c, line_w=1.0, radius=0.3)
        fill_text(n, [(t, 13, True, INK), (sub, 9.5, False, MUTED)], spacing=0)
        badge(s, cx0 + 0.5, y + 0.33, i + 1, color=c, r=0.16)
        if i < len(steps) - 1:
            connector(s, cx0 + 3.55, y + 0.66, cx0 + 3.55, y + 0.92, color=GREY, width=1.25)
    text(s, cx0 + 0.9, 6.62, 5.4, 0.4, "chips、卡片、对话三处挂同一个实体 ID", size=11, bold=True, color=ACCENT,
         align=PP_ALIGN.CENTER)

    # ------------------------------------------------------------ 2 背景
    s = blank(prs)
    header(s, "背景：从「看得见」到「认得出、讲得清」",
           "相机小艺 Tab 已改为小艺视觉端；百科 chips 要在实时预览里对准动植物 / 建筑就出名字和简介", PG())
    cards = [
        ("现状", CAM, ["视觉端已有实时检测、跟踪、定帧骨架（ObjectTrackingComponent）",
                       "连续命中 ≥7 帧才算稳定；二次识别结果按 target id 缓存",
                       "定帧后走二级页识别；现网识物只回名字 + 网页"]),
        ("产品诉求", XY, ["取景时 chip 贴着物体出现：名字 + 一句很短的简介",
                          "点开是百科卡片，可以接着问",
                          "名字、卡片、对话说的是同一个东西"]),
        ("业界参照", DEP, ["Google Lens：实时锚定，文字来自知识图谱实体",
                           "Seek：端上分类，认不准退到属 / 科",
                           "灵光：chips 现场生成，chip 和卡片说成两种植物",
                           "详见下一页「业界调研」"]),
    ]
    for i, (t, c, items) in enumerate(cards):
        card(s, 0.6 + i * 4.1, 1.35, 3.9, 2.55, t, items, c, size=10.5)
    panel(s, 0.6, 4.35, 12.13, 1.45, "目标体验", ACCENT, fill=PANEL)
    flow = ["对准取景", "稳定帧 + 目标持续", "chip 贴物体", "点开百科卡片", "追问对话"]
    for i, t in enumerate(flow):
        x = 0.95 + i * 2.42
        n = rrect(s, x, 4.75, 2.0, 0.7, fill=WHITE, line=ACCENT, line_w=1.0, radius=0.3)
        fill_text(n, t, size=12, bold=True)
        if i < len(flow) - 1:
            connector(s, x + 2.0, 5.1, x + 2.42, 5.1, color=ACCENT, width=1.5)
    rrect(s, 0.6, 6.05, 12.13, 0.75, fill=ACCENT_SOFT, line=ACCENT, line_w=1.0, radius=0.2)
    text(s, 0.85, 6.05, 11.7, 0.75, [
        ("一句话：", 13, True, ACCENT),
    ], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 1.95, 6.05, 10.7, 0.75,
         "缺的不是通路，而是「把物体认成一个实体 ID，并回结构化卡片字段 + 产品配置」这一层",
         size=13, bold=True, color=INK, anchor=MSO_ANCHOR.MIDDLE)

    # ------------------------------------------------------------ 业界调研
    s = blank(prs)
    header(s, "业界调研：谁在实时预览里给出「名字 + 简介」", "靠谱的做法都是先认成实体、再取实体信息；现场生成名字的灵光出现了前后不一致", PG())
    rows = [
        ["产品", "实时主动标注", "认出「是什么」靠什么", "屏上名字和简介从哪来", "生成模型用在哪", "我们取什么"],
        ["Apple\nVisual Look Up", ("否：针对照片，点了才查", "bad"), "端上出框 + 顶层类别 + 图像特征，点击后上云匹配",
         "Siri Knowledge 和网页结果", "公开资料未提", "端上粗类、云上匹配实体的分工；建筑用检索 + 位置重排"],
        ["Google Lens", ("是：实时锚在物体上", "ok"), "端云模型出标签，连到 Knowledge Graph 实体",
         ("知识图谱的实体信息", "ok"), "公开资料未提", ("主链路：识别 → 实体 → 实体信息", "ok")],
        ["Seek\n(iNaturalist)", ("是", "ok"), "端上分类模型，不联网", "分类树上的名字；认不到种退到属 / 科",
         ("不用", "ok"), "认不准退上位类；认到种后结果保持约 2.5s 防闪烁"],
        ["Google\nSearch Live", ("否：提问才回答", "bad"), "大模型看实时视频", "语音回答 + 网页链接",
         ("全部回答", "warn"), "只取「点开之后的对话」"],
        ["灵光（蚂蚁）\n实测推断", ("是：圆点锚定 + 缩略图", "ok"), "chips 模型看图起名；卡片点开后再认一次",
         ("模型现场写，不显示来源", "bad"), ("chips 和对话", "warn"), "取形态：圆点、缩略图、主体带简介；不取现场生成名字"],
        [("本方案", ACCENT, True), ("是：HAL / 端侧跟踪锚定", "ok"), "端上粗类 + 框；云上归一成实体 ID，只认一次",
         ("自有 / 授权卡片库的标准名和简介", "ok"), "离线写简介 + 点开后的对话", "—"],
    ]
    table(s, 0.6, 1.3, [1.45, 1.85, 2.45, 2.2, 1.55, 2.63], rows, [0.42] + [0.66] * 6, size=9.5,
          fills={(6, 0): ACCENT_SOFT})
    rrect(s, 0.6, 5.95, 5.95, 0.88, fill=RISK_SOFT, line=RISK, line_w=1.0, radius=0.12)
    text(s, 0.8, 5.98, 5.6, 0.82, [
        ("灵光实测的反面教材", 11.5, True, RISK),
        ("chip「拳头菜 · 嫩叶可食用」，点开卡片是「杯盖阴石蕨」：两种植物，且「可食用」没有依据", 10, False, INK),
    ], spacing=2, anchor=MSO_ANCHOR.MIDDLE)
    rrect(s, 6.78, 5.95, 5.95, 0.88, fill=ACCENT_SOFT, line=ACCENT, line_w=1.0, radius=0.12)
    text(s, 6.98, 5.98, 5.6, 0.82, [
        ("对我们的结论", 11.5, True, ACCENT),
        ("学 Lens 的「实体 → 实体信息」，学 Seek 的退上位类，学灵光的形态；生成模型不上 chip 链路", 10, False, INK),
    ], spacing=2, anchor=MSO_ANCHOR.MIDDLE)

    # ------------------------------------------------------------ 3 现状资产与缺口
    s = blank(prs)
    header(s, "现状：已有资产与真正的缺口", "通路基本都在；缺「实体 ID + 结构化卡片 + 产品配置」", PG())
    rows = [
        ["能力", "现网实现", "能否撑起百科 chips"],
        ["实时检测 / 跟踪 / 定帧", "ObjectTrackingComponent · MultiObjDetectAnalyzer", ("可复用：粗类 + 框 + target id", "ok")],
        ["图片上云", "getUploadUrlV3 → OBS 直传 → fileId", ("可复用：新接口只传 fileId", "ok")],
        ["hivision 云通道", "BaseHiVisionModel（receiver=HIVISION · UCS 鉴权 · 8s 超时）", ("可复用：新增 eventName 即可", "ok")],
        ["对话侧 chips 协议", "ChipsPayload / Chip：commercialType · activityId · recommendObjId · recommendExt.source",
         ("可复用：运营配置字段现成", "ok")],
        ["看世界 / 主对话", "DM-WS 全双工，streamingText 流式", ("部分：流式成熟，但入口是对话、无实体 ID", "warn")],
        ["端侧 chipsMlp", "coBackbone 特征 + MLP 打分 + 运营阈值", ("部分：固定 label 集，可做弱网兜底", "warn")],
        ["识物 petalSearch", "返回 {entity, weburl}", ("不够：只有名字 + 网页，无实体 ID / 上位类 / 简介", "bad")],
        ["图搜 visualsearch", "receiver=MULTISERP，只返回一个 H5 url", ("不够：结果页在大搜手里，无结构化字段", "bad")],
        ["chips 推荐 serviceRecommend", "固定词表：转账 / 航班 / 导航 / 日程 …", ("不够：没有百科 / 识物类", "bad")],
        ["实体卡片库 / 开域百科", "无", ("缺失：卡片内容没有可上屏的来源", "bad")],
    ]
    table(s, 0.6, 1.3, [2.6, 5.6, 3.93], rows, [0.42] + [0.48] * 10, size=10.5)

    # ------------------------------------------------------------ 4 问题
    s = blank(prs)
    header(s, "问题：要解决的五件事", "前三条决定方案选型，后两条决定能不能上线", PG())
    probs = [
        ("识别结果不是「实体」", RISK, ["petalSearch 只回名字 + 网页，chips、卡片、对话各认各的",
                                      "灵光实测：chip「拳头菜 · 嫩叶可食用」，卡片「杯盖阴石蕨」，两种植物"]),
        ("卡片内容没有来源", RISK, ["公司没有开域百科；三方检索原文不能上屏",
                                    "在线生成的文字上屏前无法审核"]),
        ("目标态依赖还没落地", WARN, ["UG 感知服务、HiAI 1B/3B、分发服务（云）27B 本地无代码",
                                     "分发服务云流式能力存疑；27B 1.5s 对不上 300–500ms 触发节奏"]),
        ("取帧和时间对齐", WARN, ["云侧取哪一帧、有没有帧缓存、上云延迟多少都未实测",
                                  "HAL 三路时间戳是否同一时基待确认；不成立要端上传裁剪图"]),
        ("产品与法务边界", ACCENT, ["一帧多物体出几颗；中置信显示上位类还是不出",
                                    "「只显示名字」是否算展示三方内容；建筑用定位的授权"]),
    ]
    pos = [(0.6, 1.35), (4.71, 1.35), (8.82, 1.35), (2.65, 4.1), (6.76, 4.1)]
    for i, ((t, c, items), (x, y)) in enumerate(zip(probs, pos)):
        card(s, x, y, 3.9, 2.5, t, items, c, num=i + 1, size=10.5, spacing=6)

    # ------------------------------------------------------------ 5 设计原则
    s = blank(prs)
    header(s, "设计原则（已形成共识）", "所有方案都按这五条约束和同一套触发规则评估", PG())
    cons = [
        ("两个 Surface", "显示 Surface 由渲染服务独占；分析路可降采样、降帧"),
        ("三方原文不上屏", "搜索只用来认实体；名字和简介按实体 ID 从卡片库取"),
        ("实体只认一次", "chips、百科卡片、对话挂同一个实体 ID，对话不再看图重认"),
        ("VQA / 大模型只在两处", "离线给卡片库写内容；点开之后的对话。不在出 chip 的链路上"),
        ("不上云 6DoF pose", "chip 跟物体走靠端侧跟踪（目标态为 HAL CPU 跟踪）"),
    ]
    for i, (t, d) in enumerate(cons):
        x = 0.6 + i * 2.45
        rrect(s, x, 1.4, 2.3, 2.6, fill=WHITE, line=LINE, line_w=0.75, radius=0.06)
        rect(s, x, 1.4, 2.3, 0.07, fill=ACCENT)
        badge(s, x + 0.35, 1.85, i + 1, color=ACCENT)
        text(s, x + 0.2, 2.2, 1.95, 0.5, t, size=13, bold=True, color=INK)
        text(s, x + 0.2, 2.75, 1.95, 1.2, d, size=10.5, color=MUTED)
    panel(s, 0.6, 4.45, 12.13, 2.35, "触发与去重（端侧）", XY, fill=XY_PANEL)
    trig = [("稳定帧成立", "globalMotionState ∈ {1, 2}\n5 帧 pixelShift 中位数 ≤ T_hand\n保持 200–300ms"),
            ("框够大", "取最大、最靠近画面中心的主体\n面积阈值待定"),
            ("同一目标持续", "300–500ms 连续看到\n复用 objectDetectedTimes ≥ 7"),
            ("每个 target id 只报一次", "结果绑 target id；重新对准换新 id\n回来时 id 已作废就丢弃")]
    for i, (t, d) in enumerate(trig):
        x = 0.9 + i * 3.0
        n = rrect(s, x, 4.85, 2.7, 1.75, fill=WHITE, line=XY, line_w=1.0, radius=0.1)
        fill_text(n, [(t, 12.5, True, INK)] + [(ln, 10, False, MUTED) for ln in d.split("\n")], spacing=2)
        if i < 2:
            text(s, x + 2.7, 5.45, 0.3, 0.5, "+", size=20, bold=True, color=XY, align=PP_ALIGN.CENTER)
        elif i == 2:
            connector(s, x + 2.72, 5.72, x + 2.98, 5.72, color=XY, width=1.5)

    # ------------------------------------------------------------ 6 方案全景
    s = blank(prs)
    header(s, "方案全景：四条候选链路放在一起比", "前三条是既有通路，第四条是在 hivision 云上新开接口的妥协版", PG())
    rows = [
        ["维度", "方案 1 · 看世界", "方案 2 · 主对话", "方案 3 · UG + 分发服务\n（目标版，图 1）", "方案 4 · hivision 云新接口\n（妥协版，图 2）"],
        ["入口", "进入看世界对话", "用户在主对话发图提问", "定帧事件驱动", "视觉端实时检测 + 稳定帧触发"],
        ["代码成熟度", ("高", "ok"), ("高", "ok"), ("端半套，云侧无代码", "bad"), ("通道现成，业务接口新建", "warn")],
        ["流式", ("streamingText", "ok"), ("streamingText / dialogPartialResult", "ok"), ("存疑：整包下发", "bad"),
         ("先整包；可后续补流式", "warn")],
        ["贴物体出 chip", ("不能，进对话态", "bad"), ("不能，用户发起", "bad"), ("能", "ok"), ("能", "ok")],
        ["产品开域（运营配置）", ("中", "warn"), ("中：ChipsPayload 字段现成", "warn"), ("能：分发服务下发", "ok"),
         ("能：直接接 AI 运营平台", "ok")],
        ["实体 ID 贯通", ("缺", "bad"), ("有承载位 selectEntity", "warn"), ("设计上有", "warn"), ("新接口直接返回", "ok")],
        ["时延", "秒级", "秒级", ("1.5s+（27B）", "bad"), ("cv-mep + 图搜串行，可控", "warn")],
        ["主要缺口", "与视觉端未打通", "入口不是相机实时", "UG / 27B / 流式三处不确定", "hivision 云承担编排；上行流量"],
        ["建议定位", ("复用流式与卡片布局", "mid"), ("短期：承载点开后的内容", "ok"), ("目标态：等云端结论", "warn"),
         ("过渡主线：先跑通闭环", "ok")],
    ]
    table(s, 0.6, 1.3, [1.75, 2.45, 2.6, 2.6, 2.73], rows, [0.62] + [0.43] * 9, size=10, header_size=10.5)
    rrect(s, 0.6, 6.05, 12.13, 0.78, fill=GREY_SOFT, line=LINE, line_w=0.75, radius=0.15)
    text(s, 0.8, 6.08, 11.8, 0.72, [
        ("结果承载两种思路：", 11, True, INK),
        ("A 图搜 URL（visualsearch）：结果页由 com.huawei.hmsapp.hisearch 承载，convertResult 只取 url → 只做兜底。"
         "  B 8B VLM 总结：识别服务先定名，模型只写内容，结果按实体 ID 缓存 → 可开域，需治理幻觉。", 10, False, INK),
    ], spacing=2, anchor=MSO_ANCHOR.MIDDLE)

    # ------------------------------------------------------------ 7 图 1
    s = blank(prs)
    header(s, "建议方案（目标态）：图 1 目标版系统架构",
           "端侧实时出 chip → 云侧取帧 / 认实体 / 取卡片 → chip 锚定 → 点开卡片 / 对话", PG())
    picture(s, "fig1_target_architecture.png", 0.6, 1.25, h=5.65)
    side_notes(s, 9.25, 1.45, 3.48, 5.4, "要点", [
        ("端", ["定帧前 chips 贴物体，HAL CPU 跟踪锚定", "事件不带图，只带时间戳 + 框"]),
        ("云", ["取帧：最近帧 + 容差，超时放弃", "认实体只出 ID / 置信度 / 上位类", "卡片库取标准名和简介，再组装 chips"]),
        ("依赖（未证实）", ["HAL 三路同一时基", "云侧持续解码并缓存帧", "UG、分发服务云 27B、流式下发"]),
        ("评价", ["体验最好，依赖最多"]),
    ], ACCENT)

    # ------------------------------------------------------------ 8 图 2
    s = blank(prs)
    header(s, "建议方案（过渡主线）：图 2 妥协版系统架构",
           "不走 UG、不走分发服务（云）：在 hivision 云新增业务接口「小艺视觉升级」", PG())
    picture(s, "fig2_compromise_architecture.png", 0.6, 1.25, h=5.65)
    side_notes(s, 9.4, 1.45, 3.33, 5.4, "要点", [
        ("端", ["稳定帧 → 裁剪图 → OBS fileId", "VisionUpgradeModel extends BaseHiVisionModel，零新增协议"]),
        ("云（新接口 visionUpgrade）", ["校验 / 幂等 → cv-mep → 图搜", "实体归一 → 卡片库 → AI 运营平台 → 组装 chips"]),
        ("协议", ["返回体直接映射现有 Chip 字段", "弱网 / 超时 → chipsMlp 端侧兜底"]),
        ("代价", ["hivision 云承担编排（R1）", "端传图，上行流量增加（R2）"]),
    ], XY)

    # ------------------------------------------------------------ 9 图 3
    s = blank(prs)
    header(s, "chips 从哪来：三条既有通路 × 两种结果承载（图 3）",
           "图 2 = 方案 3 的能力在 hivision 云内重做，去掉 UG / 分发服务（云）", PG())
    picture(s, "fig3_encyclopedia_multi_path.png", 1.15, 1.2, h=5.72)

    # ------------------------------------------------------------ 10 卡片内容
    s = blank(prs)
    header(s, "卡片内容怎么来：建议方案 C 实体卡片库", "差别在卡片上的名字和文字从哪来；三方结果直接上屏已被搜索侧否掉", PG())
    rows = [
        ["", "A 搜索 + 在线 VQA 改写", "B 大模型看图直接生成", "C 实体卡片库（建议）", "D 卡片库优先，库外生成兜底"],
        ["名字谁定", "搜索结果 + 改写模型", "多模态大模型", ("实体 ID 对应的标准名", "ok"), "识别服务定实体"],
        ["文字从哪来", "大模型在线改写三方结果", "大模型现场写", ("卡片库，离线生成并审核", "ok"), "库内取卡片库，库外现场写"],
        ["点开速度", ("等一次大模型调用", "bad"), ("等一次大模型调用", "bad"), ("立即显示", "ok"), ("库内立即，库外等一次", "warn")],
        ["chips / 卡片 / 对话一致", ("不保证", "bad"), ("不保证", "bad"), ("一致", "ok"), ("库内一致，库外靠缓存", "warn")],
        ["上屏前能否审核", ("不能", "bad"), ("不能", "bad"), ("能", "ok"), ("库内能，库外不能", "warn")],
        ["覆盖", "搜索能认出的", "任意物体", ("卡片库里有的", "warn"), "识别服务能认出的"],
    ]
    table(s, 0.6, 1.3, [2.2, 2.45, 2.45, 2.55, 2.48], rows, [0.42] + [0.4] * 6, size=10,
          fills={(0, 3): OK})
    card(s, 0.6, 4.4, 3.95, 2.45, "卡片库三个来源", [
        "内部垂域库（植物 / 动物 / 地标）：现成，覆盖有限",
        "外部授权：质量稳，要费用，授权须含 chips 和卡片展示",
        "离线生成 + 审核：按线上未命中次数排队入库"], ACCENT, size=10)
    card(s, 4.69, 4.4, 3.95, 2.45, "开 D 兜底的三条限制", [
        "名字先由识别服务确认，不让模型定名",
        "生成结果按实体 ID 缓存，三处共用，审核后入库",
        "能不能吃、有没有毒不在兜底里生成"], WARN, size=10)
    card(s, 8.78, 4.4, 3.95, 2.45, "显示分档", [
        "高置信 + 有简介：标准名 + 简介",
        "高置信、缺简介 / 中置信：只显示标准名，或退到上位类",
        "低置信、建筑未匹配地标、库里没有：不出 chip"], XY, size=10)

    # ------------------------------------------------------------ 11 关键机制
    s = blank(prs)
    header(s, "关键机制：取帧、上图与一致性", "目标版和妥协版在取帧上分叉；一致性约束两版都要满足", PG())
    card(s, 0.6, 1.35, 3.95, 5.45, "目标版：云侧按时间戳取帧", [
        "连续流已上云，事件只带多组「时间戳 + 框」",
        "云侧按「最近帧 + 容差」匹配，容差 ≤ 半个上云帧间隔",
        "用实际取到那一帧自己的框，不套用别帧的框",
        "都没到就等一个短上限，超时放弃，端上下一轮再报",
        "前提：上云延迟 < 稳定窗口；云侧缓存最近几秒帧；编码画质够认"], CAM, size=10.5, spacing=7)
    card(s, 4.69, 1.35, 3.95, 5.45, "妥协版：端侧随事件上传裁剪图", [
        "稳定帧成立时按框裁图，JPEG 约几十 KB",
        "OBS 直传拿 fileId，是本版唯一的上云图片通道",
        "请求带 targetId + timestamp 作幂等键，云侧限流",
        "不依赖 RTI 码流和云端帧缓存",
        "代价：上行流量增加，需要限频和去重"], XY, size=10.5, spacing=7)
    card(s, 8.78, 1.35, 3.95, 5.45, "一致性五条约束（来自灵光实测）", [
        "只认一次，chips / 卡片 / 对话共用实体 ID",
        "chips 名用卡片标准名，粒度不一致都退到库里那一级",
        "对话栏目可不同，学名、科属、毒性以卡片库为准",
        "卡片按类别固定栏目，预先生成",
        "简介跟实体 ID 走，认不准只显示上位类名"], RISK, size=10.5, spacing=7)

    # ------------------------------------------------------------ 12 推荐路线
    s = blank(prs)
    header(s, "建议路线：短期交付 → 过渡主线 → 目标态", "思路 A（图搜 URL）只做兜底，主链路不押在它上面", PG())
    stages = [
        ("短期可交付", OK, OK_SOFT, "方案 2 主对话 + 思路 B",
         ["点开后的百科内容先走主对话承载", "ChipsPayload 与 OnAppMultiModalContext 已就绪", "8B VLM 只写内容，名字由识别服务定"]),
        ("过渡主线", XY, XY_SOFT, "图 2 妥协版",
         ["hivision 云新增 visionUpgrade 接口", "端侧裁剪图 + fileId 替代 RTI 取帧", "先跑通识别 → 卡片 → chips → 运营配置闭环"]),
        ("目标态", PURPLE, PURPLE_SOFT, "图 1 目标版（方案 3）",
         ["贴物体出 chip 的正解", "前提：云端给出流式和时延的明确结论", "UG / HiAI / 27B 落地后再迁回分发服务"]),
    ]
    for i, (t, c, sf, sub, items) in enumerate(stages):
        x = 0.6 + i * 4.15
        rrect(s, x, 1.4, 3.75, 3.35, fill=sf, line=c, line_w=1.25, radius=0.06)
        badge(s, x + 0.38, 1.82, i + 1, color=c, r=0.2, size=12)
        text(s, x + 0.72, 1.6, 2.9, 0.45, t, size=16, bold=True, color=c)
        text(s, x + 0.25, 2.2, 3.3, 0.4, sub, size=12.5, bold=True, color=INK)
        bullets(s, x + 0.25, 2.7, 3.35, 2.0, items, size=10.5, marker_color=c, spacing=6)
        if i < 2:
            connector(s, x + 3.77, 3.07, x + 4.13, 3.07, color=GREY, width=2.0)
    rrect(s, 0.6, 5.05, 12.13, 1.75, fill=ACCENT_SOFT, line=ACCENT, line_w=1.0, radius=0.08)
    text(s, 0.85, 5.15, 11.7, 0.4, "贯穿三步不变的部分", size=13, bold=True, color=ACCENT)
    bullets(s, 0.85, 5.55, 5.8, 1.2, [
        "卡片内容：方案 C 实体卡片库为主，D 兜底受三条限制",
        "chips 协议：复用 Chip 的商业化 / 运营配置字段"], size=11, marker_color=ACCENT)
    bullets(s, 6.8, 5.55, 5.8, 1.2, [
        "端侧：检测 / 稳定帧 / target id 去重一套逻辑",
        "兜底：弱网走 chipsMlp；图搜 URL 只做结果页外挂"], size=11, marker_color=ACCENT)

    # ------------------------------------------------------------ 13 评审点（一）
    s = blank(prs)
    header(s, "评审点（一）：路线与云侧", "请各方当场确认，或给出确认人和时间点", PG())
    rows = [
        ["#", "评审点", "对象", "我们的建议"],
        ["1", "是否同意「短期主对话承载 → 过渡妥协版 → 目标态方案 3」的路线", "产品 / 架构", "同意；妥协版作为主建设线"],
        ["2", "hivision 云是否接受新增 visionUpgrade 业务接口并承担编排（cv-mep + 图搜 + 运营）", "hivision 云",
         "接受；返回体对齐现有 Chip 字段，以后可迁回分发服务"],
        ["3", "分发服务（云）能否流式下发模型结果；27B 1.5s 能否满足实时 chip", "分发服务（云）",
         "需书面结论；不支持则目标态降级为整包"],
        ["4", "识物 / 图搜能否只回实体 ID、置信度、上位类，不回文本", "大搜", "只取实体，不取原文"],
        ["5", "cv-mep 能否按 category 扩出裁剪质量判别 / 分类归一", "cv-mep", "在 cvQuery（cvIdentify）上扩场景"],
        ["6", "取帧：云侧帧缓存与上云延迟实测；不满足时裁剪图分辨率 / 大小上限", "云侧 / HAL",
         "妥协版先端传裁剪图；目标态再评估取帧"],
        ["7", "HAL：算法路稳定期是否持续降帧出图；三路时间戳是否同一时基；跟踪何时起", "HAL",
         "持续出图；同一时基；触发上报时就起跟踪"],
    ]
    table(s, 0.6, 1.3, [0.45, 5.5, 1.75, 4.43], rows, [0.42] + [0.68] * 7, size=10.5, first_col_fill=None,
          align_first=PP_ALIGN.CENTER)

    # ------------------------------------------------------------ 14 评审点（二）
    s = blank(prs)
    header(s, "评审点（二）：内容、法务与产品", "决定上线时「名字 + 简介」和「只有名字」的比例", PG())
    rows = [
        ["#", "评审点", "对象", "我们的建议"],
        ["8", "卡片库用哪个知识源，首批覆盖多少实体；有无现成植物 / 动物 / 地标垂域库", "产品 / 内容",
         "垂域库 + 授权 + 离线生成审核三源；首批动植物 + 地标"],
        ["9", "「只显示名字」是否算展示三方内容；卡片上是否展示来源", "法务", "名字只用卡片库标准名；来源内部可追溯"],
        ["10", "库外实体是否允许在线生成兜底（方案 D）；离线内容谁审核", "法务 / 内容", "允许，受三条限制；审核归属待定"],
        ["11", "一帧多物体出几颗；百科 chip 与「动植物问题 / 景点介绍」合并还是并存", "产品",
         "主体一颗带简介，次要物体只出名字"],
        ["12", "置信度中档显示上位类还是不出", "产品", "显示上位类名字，不带简介"],
        ["13", "锚点画框还是打点；是否带缩略图；妥协版无 HAL 跟踪时 chip 形态", "产品 / UX", "打点 + 缩略图；妥协版用端侧跟踪框"],
        ["14", "建筑识别使用定位的授权和隐私说明", "法务", "随首版一起评审"],
    ]
    table(s, 0.6, 1.3, [0.45, 5.5, 1.75, 4.43], rows, [0.42] + [0.68] * 7, size=10.5, first_col_fill=None,
          align_first=PP_ALIGN.CENTER)

    # ------------------------------------------------------------ 15 风险
    s = blank(prs)
    header(s, "风险与应对", "妥协版的四条代价 + 内容侧两条", PG())
    rows = [
        ["风险", "说明", "应对"],
        ["R1 hivision 云承担编排", "cv + 图搜 + 运营三跳串联，与「云端能力分层」冲突", "接口字段对齐 Chip 协议，留好迁回分发服务的口子"],
        ["R2 无云端帧缓存", "端侧随事件上传图，每目标几十 KB，上行流量增加", "限频 + 去重，targetId + timestamp 幂等"],
        ["R3 三方原文上屏", "图搜文案透传会违反已定结论", "云侧只回实体归一结果，brief 只取卡片库"],
        ["R4 兜底质量", "图搜未命中时不出 chip；8B VLM 兜底有幻觉", "先定名后写内容；毒性 / 可食用不生成"],
        ["卡片库覆盖不足", "上线初期「只有名字」比例偏高", "按线上未命中次数排离线生成队列，审核入库"],
        ["目标态依赖", "UG / 27B / 流式迟迟没有结论，目标态无法推进", "以妥协版为主线，目标态只等结论不等代码"],
    ]
    table(s, 0.6, 1.3, [2.6, 4.9, 4.63], rows, [0.42] + [0.72] * 6, size=10.5)

    # ------------------------------------------------------------ 16 结论与请求
    s = blank(prs)
    header(s, "结论与请求", None, PG())
    concl = [
        ("结论", ACCENT, ["百科 chips 的核心缺口是「实体 ID + 结构化卡片 + 产品配置」，不是通路",
                         "建设主线走图 2 妥协版；卡片内容走实体卡片库（方案 C）",
                         "短期点开后的内容由主对话承载；目标态等云端对流式和时延的结论"]),
        ("请求", XY, ["hivision 云：确认 visionUpgrade 接口与编排归属（评审点 2）",
                      "分发服务（云）：给出流式下发和 27B 时延的书面结论（评审点 3）",
                      "大搜 / 法务 / 内容：确认实体字段、名字展示口径、卡片库来源（评审点 4、8、9）"]),
    ]
    for i, (t, c, items) in enumerate(concl):
        y = 1.35 + i * 2.75
        rrect(s, 0.6, y, 12.13, 2.45, fill=WHITE, line=LINE, line_w=0.75, radius=0.06)
        rect(s, 0.6, y, 0.09, 2.45, fill=c)
        text(s, 0.95, y + 0.2, 3, 0.45, t, size=18, bold=True, color=c)
        bullets(s, 0.95, y + 0.75, 11.5, 1.6, items, size=13, marker_color=c, spacing=8)

    out_paths = [os.path.join(HERE, OUT_NAME), os.path.join("/opt/cursor/artifacts", OUT_NAME)]
    for path in out_paths:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        prs.save(path)
        print("saved", path)
    print("slides", len(prs.slides))


if __name__ == "__main__":
    build()
