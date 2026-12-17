#!/usr/bin/env python3
"""视觉上下文（VisionContext）方案汇报 PPT"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "vision_context_report.pptx"
ARCH_IMG = HERE / "assets" / "vision-context-architecture-flow.png"

W, H = Inches(13.333), Inches(7.5)
prs = Presentation()
prs.slide_width = W
prs.slide_height = H

NAVY = RGBColor(15, 23, 42)
SLATE = RGBColor(51, 65, 85)
TEAL = RGBColor(13, 148, 136)
TEAL_D = RGBColor(15, 118, 110)
LIGHT = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
MUTED = RGBColor(100, 116, 139)
LINE = RGBColor(203, 213, 225)
SOFT = RGBColor(240, 253, 250)
BLUE = RGBColor(43, 90, 160)
BLUE_BG = RGBColor(239, 246, 255)
PURPLE = RGBColor(122, 75, 176)
PURPLE_BG = RGBColor(245, 240, 252)
AMBER = RGBColor(178, 106, 0)
AMBER_BG = RGBColor(255, 247, 230)
GREEN = RGBColor(46, 125, 50)
GREEN_BG = RGBColor(237, 247, 238)
ROSE = RGBColor(179, 38, 30)
ROSE_BG = RGBColor(255, 241, 242)
CODE_BG = RGBColor(241, 245, 249)
CODE_FG = RGBColor(30, 41, 59)
CODE_LINE = RGBColor(226, 232, 240)
HEAD_BG = RGBColor(220, 241, 238)

FONT = "Microsoft YaHei"
MONO = "Consolas"
STEP_COLORS = [(BLUE, BLUE_BG), (TEAL_D, SOFT), (PURPLE, PURPLE_BG), (AMBER, AMBER_BG), (GREEN, GREEN_BG)]
STEPS = ["聚合", "编码", "引用", "转换", "执行"]
TOTAL = 18


def fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color


def no_line(shape):
    shape.line.fill.background()


def stroke(shape, color, w=1.0):
    shape.line.color.rgb = color
    shape.line.width = Pt(w)


def run(p, text, size=12, bold=False, color=SLATE, font=FONT):
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font
    rpr = r._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", FONT)
    return r


def blank():
    return prs.slides.add_slide(prs.slide_layouts[6])


def bg(slide, color=LIGHT):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    fill(sh, color)
    no_line(sh)
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def header(slide, title, sub=""):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.86))
    fill(bar, WHITE)
    no_line(bar)
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(0.86), W, Inches(0.015))
    fill(rule, LINE)
    no_line(rule)
    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.4), Inches(0.2), Inches(0.07), Inches(0.46))
    fill(acc, TEAL)
    no_line(acc)
    tf = tbox(slide, Inches(0.58), Inches(0.1), Inches(12.4), Inches(0.7))
    run(tf.paragraphs[0], title, 20, True, NAVY)
    if sub:
        run(tf.add_paragraph(), sub, 11, False, MUTED)


def footer(slide, page):
    tf = tbox(slide, Inches(0.4), Inches(7.12), Inches(12.5), Inches(0.3))
    run(tf.paragraphs[0], f"视觉上下文（VisionContext）方案 ｜ {page}/{TOTAL}", 9, False, MUTED)


def tbox(slide, l, t, w, h):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    return tf


def rect(slide, l, t, w, h, color=WHITE, border=LINE, bw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = slide.shapes.add_shape(shape, l, t, w, h)
    fill(sh, color)
    if border is None:
        no_line(sh)
    else:
        stroke(sh, border, bw)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.08
    return sh


def card(slide, l, t, w, h, title, lines, accent=TEAL_D, color=WHITE, size=12, title_size=14):
    rect(slide, l, t, w, h, color, accent, 1.25)
    tf = tbox(slide, l + Inches(0.14), t + Inches(0.08), w - Inches(0.28), h - Inches(0.14))
    run(tf.paragraphs[0], title, title_size, True, accent)
    tf.paragraphs[0].space_after = Pt(4)
    add_lines(tf, lines, size)
    return tf


def add_lines(tf, lines, size=12, color=SLATE, first=False):
    for i, item in enumerate(lines):
        p = tf.paragraphs[0] if (first and i == 0) else tf.add_paragraph()
        p.space_after = Pt(3)
        if isinstance(item, tuple):
            run(p, item[0], size, True, TEAL_D)
            run(p, item[1], size, False, color)
        else:
            run(p, "• " + item, size, False, color)


def code(slide, l, t, w, h, text, size=10.5, title=None):
    rect(slide, l, t, w, h, CODE_BG, CODE_LINE, 1.0)
    rect(slide, l, t + Inches(0.12), Inches(0.05), h - Inches(0.24), TEAL, None, shape=MSO_SHAPE.RECTANGLE)
    top = t + Inches(0.08)
    if title:
        tf0 = tbox(slide, l + Inches(0.14), top, w - Inches(0.28), Inches(0.3))
        run(tf0.paragraphs[0], title, 10.5, True, TEAL_D)
        top += Inches(0.3)
    tf = tbox(slide, l + Inches(0.14), top, w - Inches(0.28), h - (top - t) - Inches(0.06))
    for i, line in enumerate(text.strip("\n").split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run(p, line if line else " ", size, False, CODE_FG, MONO)
        p.space_after = Pt(0)
    return tf


def label(slide, l, t, w, h, text, size=12, bold=False, color=SLATE, align=PP_ALIGN.LEFT):
    tf = tbox(slide, l, t, w, h)
    p = tf.paragraphs[0]
    p.alignment = align
    run(p, text, size, bold, color)
    return tf


def pill(slide, l, t, w, h, text, fg, bgc, size=12, bold=True):
    sh = rect(slide, l, t, w, h, bgc, fg, 1.0)
    sh.adjustments[0] = 0.5
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, text, size, bold, fg)


def table(slide, l, t, w, rows, col_w, size=11, row_h=0.36, head_bg=HEAD_BG, zebra=True):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), l, t, w, Inches(row_h * len(rows)))
    tbl = shape.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            mono = isinstance(val, tuple) and val[0] == "mono"
            text = val[1] if mono else val
            for k, line in enumerate(str(text).split("\n")):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                if i == 0:
                    run(p, line, size, True, TEAL_D)
                else:
                    run(p, line, size - (0.5 if mono else 0), j == 0, NAVY if j == 0 else SLATE, MONO if mono else FONT)
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = head_bg
            else:
                cell.fill.fore_color.rgb = WHITE if (not zebra or i % 2) else RGBColor(241, 245, 249)
    return tbl


def step_strip(slide, active, t=Inches(1.02)):
    w, gap, l0 = Inches(1.5), Inches(0.08), Inches(8.35)
    for i, name in enumerate(STEPS):
        fg, bgc = STEP_COLORS[i]
        sh = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, l0 + i * (w - Inches(0.62) + gap), t, Inches(0.95), Inches(0.36))
        fill(sh, fg if i == active else RGBColor(226, 232, 240))
        no_line(sh)
        tf = sh.text_frame
        tf.margin_left = tf.margin_right = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run(p, name, 10.5, True, WHITE if i == active else MUTED)


def image_fit(slide, path, l, t, max_w, max_h):
    pic = slide.shapes.add_picture(str(path), l, t)
    ratio = min(max_w / pic.width, max_h / pic.height)
    pic.width, pic.height = int(pic.width * ratio), int(pic.height * ratio)
    pic.left = int(l + (max_w - pic.width) / 2)
    pic.top = int(t + (max_h - pic.height) / 2)
    return pic


# ---------- 1 封面 ----------
s = blank()
bg(s, WHITE)
rect(s, 0, 0, W, Inches(0.12), TEAL, None, shape=MSO_SHAPE.RECTANGLE)
for i in range(9):
    fg, bgc = STEP_COLORS[i % 5]
    tl, tt = Inches(9.75 + (i % 3) * 0.98), Inches(1.75 + (i // 3) * 0.98)
    picked = i == 4
    sh = rect(s, tl, tt, Inches(0.86), Inches(0.86), bgc, TEAL if picked else fg, 3.0 if picked else 1.0)
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    run(tf.paragraphs[0], f"#{13 + i}", 13, True, fg)
label(s, Inches(9.75), Inches(4.75), Inches(2.82), Inches(0.35), "每张图一个编号，模型只写编号", 11, False, MUTED, PP_ALIGN.CENTER)
rect(s, Inches(0.8), Inches(2.35), Inches(0.09), Inches(1.45), TEAL, None, shape=MSO_SHAPE.RECTANGLE)
label(s, Inches(1.1), Inches(2.25), Inches(8.4), Inches(0.9), "视觉上下文（VisionContext）方案", 34, True, NAVY)
label(s, Inches(1.1), Inches(3.15), Inches(8.4), Inches(0.5), "多来源图片统一聚合与编号引用，提升多图选图准确率", 18, False, TEAL_D)
for i, name in enumerate(STEPS):
    fg, bgc = STEP_COLORS[i]
    pill(s, Inches(1.1 + i * 1.45), Inches(4.35), Inches(1.2), Inches(0.46), name, fg, bgc, 14)
label(s, Inches(1.1), Inches(6.4), Inches(11.5), Inches(0.4), "智能体语音助手 · 视觉多模态 · 方案汇报", 13, False, MUTED)

# ---------- 2 背景 ----------
s = blank()
bg(s)
header(s, "背景：图片来源越来越多，下游工具都要「选对图」", "一次会话里，用户会从多个入口拿到图片，后续再用自然语言指定其中几张交给修图、融合、剪辑")
footer(s, 2)
label(s, Inches(0.5), Inches(1.1), Inches(6), Inches(0.4), "图片从哪里来（入口不同、返回格式各不相同）", 15, True, NAVY)
sources = [
    ("用户上传", "相册 / 拖拽 / 截图 / 识屏 / 看世界 / AI 眼镜…", "云 OBS 对象 id"),
    ("图库搜索", "「搜我昨天拍的照片」一次返回几十张", "本地图库 uri"),
    ("文生图", "异步工具，流式 markdown 里嵌图片链接", "公网 url / 缩略图"),
    ("修图结果", "AI 修图、多图融合的产出", "本地 / 沙箱 uri"),
    ("搜索配图", "文 / 图搜索返回的配图，如「刘若英的剧照」", "公网 url"),
    ("onApp 截图", "在应用内对当前页面截图提问", "云 OBS 对象 id"),
]
for i, (name, desc, fmt) in enumerate(sources):
    col, row = i % 3, i // 3
    l = Inches(0.5 + col * 4.15)
    t = Inches(1.55 + row * 1.42)
    rect(s, l, t, Inches(3.95), Inches(1.28), WHITE, BLUE, 1.25)
    tf = tbox(s, l + Inches(0.14), t + Inches(0.08), Inches(3.7), Inches(1.15))
    run(tf.paragraphs[0], name, 15, True, BLUE)
    p = tf.add_paragraph()
    run(p, desc, 11.5, False, SLATE)
    p = tf.add_paragraph()
    run(p, "地址形态：", 11, True, MUTED)
    run(p, fmt, 11, False, MUTED)
label(s, Inches(0.5), Inches(4.5), Inches(6), Inches(0.4), "用户接下来会怎么说（下游诉求）", 15, True, NAVY)
asks = [
    ("「把第 3 张 P 个帽子」", "按序号指定搜索结果里的某张"),
    ("「有太阳的那张拿去剪视频」", "按内容描述，且可能不在模型看得到的前 30 张里"),
    ("「把最后两张做融合」", "多图，跨来源，可能超出上下文范围"),
    ("「在文生图结果上再淡一点」", "接续上一轮产出，不能用错成更早的图"),
]
for i, (q, d) in enumerate(asks):
    l = Inches(0.5 + (i % 2) * 6.2)
    t = Inches(4.95 + (i // 2) * 0.95)
    rect(s, l, t, Inches(6.0), Inches(0.82), SOFT, TEAL, 1.0)
    tf = tbox(s, l + Inches(0.14), t + Inches(0.07), Inches(5.75), Inches(0.72))
    run(tf.paragraphs[0], q, 13.5, True, TEAL_D)
    run(tf.add_paragraph(), d, 11.5, False, SLATE)

# ---------- 3 现状问题 ----------
s = blank()
bg(s)
header(s, "现状问题：模型从对话历史里「翻」图，来源一多准确率就掉", "选图依赖人工在 skill 里写有效图源规则，规则无法穷尽")
footer(s, 3)
for i, (v, d, c, cb) in enumerate([("95%", "单独修图接续的选图准确率", GREEN, GREEN_BG), ("70%", "混入文生图、图库搜索后的选图准确率", ROSE, ROSE_BG)]):
    l = Inches(0.5 + i * 3.05)
    rect(s, l, Inches(1.1), Inches(2.9), Inches(1.25), cb, c, 1.5)
    label(s, l, Inches(1.13), Inches(2.9), Inches(0.7), v, 34, True, c, PP_ALIGN.CENTER)
    label(s, l, Inches(1.86), Inches(2.9), Inches(0.4), d, 11.5, False, SLATE, PP_ALIGN.CENTER)
label(s, Inches(0.5), Inches(2.5), Inches(6), Inches(0.35), "现在 skill 里要人工写的有效图源规则", 14, True, NAVY)
table(s, Inches(0.5), Inches(2.9), Inches(6.0), [
    ["规则", "模型要怎么认图"],
    ["通用", "从对话末尾往上读，跳过无效消息，停在第一条有效图源；不比时间戳，不再往上翻"],
    ["文生图", "工具结果文本里含【文生图关键字】，取第 n 个 thumb"],
    ["图库搜索", "工具结果文本里含 \"mediaUri\":\"file://media/Photo/ 且有 order，取第 n 个 order"],
    ["修图", "工具结果文本里含 outputUri\":\"file:/"],
    ["用户上传", "读用户上传图片信息"],
], [1.15, 4.85], size=10.5, row_h=0.55)
card(s, Inches(6.85), Inches(1.1), Inches(6.0), Inches(2.0), "典型错误用例", [
    "用户：在文生图结果上接着改",
    "模型没读到上一轮文生图的图片信息，按「往上找第一条有效图源」越过它，用了上上轮修图工具的返回结果",
], ROSE, ROSE_BG, 12)
card(s, Inches(6.85), Inches(3.3), Inches(6.0), Inches(3.55), "根因", [
    ("图片信息散落：", "混在不同角色、不同格式的工具结果文本里，每加一个来源就要再写一条认图规则"),
    ("规则无法穷尽：", "序号、内容描述、跨来源、多图融合，组合越多越写不完"),
    ("模型在抄地址：", "uri / url / id 没有语义，模型要从长文本里找出来再原样抄进参数，容易抄错"),
    ("各端各写一遍：", "端侧、Runtime、图搜服务各有一套「当前图片」上下文，同一件事多处实现"),
], ROSE, WHITE, 12)

# ---------- 4 诉求 ----------
s = blank()
bg(s)
header(s, "诉求：不靠人工规则，任意来源的图都能被准确选中、被任意工具使用")
footer(s, 4)
goals = [
    ("选得准", "序号、内容描述、跨来源、多图组合都能选对；不因来源变多而下降", TEAL_D, SOFT),
    ("不靠规则", "新增图片来源时，不再给 skill 加认图规则；模型不用从历史里翻图", BLUE, BLUE_BG),
    ("用得上", "选中的图能交给任意后续工具：云修图要云 id，端剪辑要本地路径，Runtime 负责换", AMBER, AMBER_BG),
    ("少推理", "上传、下载、格式转换不需要模型再推理一轮", GREEN, GREEN_BG),
]
for i, (t1, d, c, cb) in enumerate(goals):
    l = Inches(0.5 + (i % 2) * 6.2)
    t = Inches(1.2 + (i // 2) * 1.6)
    rect(s, l, t, Inches(6.0), Inches(1.4), cb, c, 1.5)
    label(s, l + Inches(0.2), t + Inches(0.12), Inches(5.6), Inches(0.5), t1, 20, True, c)
    label(s, l + Inches(0.2), t + Inches(0.65), Inches(5.6), Inches(0.7), d, 13, False, SLATE)
card(s, Inches(0.5), Inches(4.5), Inches(12.4), Inches(2.4), "核心想法", [
    "把多模态信息从对话历史里单独抽出来，放进一个「视觉上下文」，所有来源的图都在这里登记",
    "对模型隐藏 id / uri / url / entityId 这类没有语义的信息，只给编号、来源和描述；模型选图时只输出编号",
    "Runtime 按编号找到图片，再按下一个工具的入参要求取地址；工具要已上传的云 id 时，Runtime 直接调上传，少一轮模型推理",
    "对话历史里原来放地址的位置，改成一个短编号标签，保留「哪一轮产出了哪张图」的时间线",
], TEAL_D, WHITE, 15, 16)

# ---------- 5 五步思路 ----------
s = blank()
bg(s)
header(s, "方案思路：聚合 → 编码 → 引用 → 转换 → 执行", "前两步把图「登记好、编上号」，后三步把编号「换回真图、交给工具」")
footer(s, 5)
details = [
    ("各来源图片收进同一个视觉上下文", "用户上传、图库搜索、文生图、修图、搜索配图、onApp 截图，统一入账，一张图一行", "Runtime"),
    ("每张图一个编号，隐藏无语义地址", "会话内递增、永不回收；模型只看到编号 + 来源 + 描述，搜索每批一个对象；历史里地址换成编号标签", "Runtime"),
    ("模型输出编号，Runtime 找图", "「第 3 张」「有太阳那张」「这张」都落到编号；对不上时调内置选图工具", "模型 → Runtime"),
    ("按下一个工具的入参声明备图", "要云 id、公网 url 还是本地路径；缺什么就上传 / 下载 / 签名，结果写回", "Runtime"),
    ("工具执行，产出图回流", "修图、融合、剪辑的结果拿到新编号，并设为当前选中，支撑「再淡一点」", "工具 → Runtime"),
]
cw = Inches(2.42)
for i, (head, body, who) in enumerate(details):
    fg, bgc = STEP_COLORS[i]
    l = Inches(0.45) + i * (cw + Inches(0.08))
    sh = s.shapes.add_shape(MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON, l, Inches(1.15), cw, Inches(0.75))
    fill(sh, fg)
    no_line(sh)
    tf = sh.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, f"{'①②③④⑤'[i]} {STEPS[i]}", 18, True, WHITE)
    rect(s, l, Inches(2.1), cw - Inches(0.1), Inches(3.3), bgc, fg, 1.25)
    tf = tbox(s, l + Inches(0.12), Inches(2.2), cw - Inches(0.34), Inches(3.1))
    run(tf.paragraphs[0], head, 14, True, fg)
    tf.paragraphs[0].space_after = Pt(8)
    run(tf.add_paragraph(), body, 12, False, SLATE)
    pill(s, l + Inches(0.3), Inches(5.55), cw - Inches(0.7), Inches(0.38), who, fg, WHITE, 11)
rect(s, Inches(0.45), Inches(6.2), Inches(12.4), Inches(0.7), WHITE, LINE)
tf = tbox(s, Inches(0.65), Inches(6.3), Inches(12), Inches(0.5))
run(tf.paragraphs[0], "分工：", 13, True, TEAL_D)
run(tf.paragraphs[0], "模型只做语义判断（选哪张）；地址、格式、上传下载都由 Runtime 完成；工具只收真实地址，不感知编号", 13, False, SLATE)

# ---------- 6 架构图 ----------
s = blank()
bg(s, WHITE)
header(s, "方案架构图", "三条泳道：模型（只看语义、只说编号）· Runtime（维护账本、找图、换格式）· 图源与工具")
footer(s, 6)
image_fit(s, ARCH_IMG, Inches(0.25), Inches(1.0), Inches(12.83), Inches(6.05))

# ---------- 7 聚合 ----------
s = blank()
bg(s)
header(s, "① 聚合：所有来源走同一个入账口", "工具成功返回、用户上传完成、文生图异步回调，都调用同一个「追加一行」")
step_strip(s, 0)
footer(s, 7)
card(s, Inches(0.5), Inches(1.55), Inches(4.0), Inches(2.45), "入账时机", [
    ("工具返回：", "图库搜索、修图、融合、搜索配图"),
    ("上传完成：", "端侧上传到云后发一个回执事件"),
    ("异步回调：", "文生图完成时；流式 markdown 里的图片只是展示副本，不作为入账来源"),
    ("工具产出：", "修图 / 剪辑结果入账并设为当前选中"),
], BLUE, WHITE, 11.5)
card(s, Inches(0.5), Inches(4.15), Inches(4.0), Inches(2.75), "每次入账做什么", [
    "分配编号：下一个号，永不回收",
    "记来源、描述（tag / caption）、来自哪次工具返回、第几轮",
    "搜索类工具：更新「最近一次搜索」的编号范围",
    "地址可以后补：图库图上传到云后，把云 id 写回同一行",
    "地址全空的项跳过并记日志，不阻断工具结果",
], BLUE, WHITE, 11.5)
label(s, Inches(4.75), Inches(1.5), Inches(8), Inches(0.35), "工具怎么接入（二选一）", 14, True, NAVY)
code(s, Inches(4.75), Inches(1.9), Inches(3.95), Inches(2.6), """{
  "summary": "生成 1 张图片",
  "media": [
    {
      "url": "https://cdn/dog.png",
      "source": "gen",
      "desc": "漫画小狗"
    }
  ]
}""", 10.5, "新工具：按标准字段 media[] 返回")
code(s, Inches(8.85), Inches(1.9), Inches(4.0), Inches(2.6), """"gallery.search": {
  "media": {
    "listPath": "items",
    "refPath":  "galleryId",
    "refAs":    "uri",
    "uriPrefix":"gallery://",
    "descPath": "tags",
    "source":   "search",
    "isSearch": true
  }
}""", 10.5, "老工具：不改返回，补一份配置")
card(s, Inches(4.75), Inches(4.65), Inches(8.1), Inches(2.25), "说明", [
    "Runtime 看到 media[] 就按标准字段入账；没有时按工具配置从原字段取；两者都没有就不入账，结果照常进工作记忆",
    "老工具配置说清楚三件事：图片列表在哪个字段、每项的地址在哪个字段、这个地址是云 id / 公网 url / 本地 uri",
    "原来各端各自维护的「当前图片」上下文（用户上传图）收编进来，来源记为「上传」",
], BLUE, WHITE, 11.5)

# ---------- 8 编码 ----------
s = blank()
bg(s)
header(s, "② 编码：编号 + 隐藏地址，模型每轮看到一块「瘦视图」", "全量账本只留在 Runtime；进模型的是裁剪后的瘦视图，每轮现拼、覆盖重写")
step_strip(s, 1)
footer(s, 8)
card(s, Inches(0.5), Inches(1.55), Inches(4.05), Inches(2.6), "编号规则", [
    "会话内从 1 递增，永不回收、永不重排",
    "同一批搜索结果编号连续：「搜索第 x 张」= 首号 + x − 1",
    "历史里写过的编号永远有效，可以放心留在原位置当标签",
], TEAL_D, WHITE, 12)
card(s, Inches(0.5), Inches(4.3), Inches(4.05), Inches(2.6), "对模型隐藏 / 保留", [
    ("隐藏：", "云 id、公网 url、本地 uri、entityId、桶名"),
    ("保留：", "编号、来源、描述"),
    ("指针：", "最近一次搜索的范围、当前选中"),
    ("像素：", "默认不附；要看图时调 vision.load，只附下一次请求"),
], TEAL_D, WHITE, 12)
label(s, Inches(4.8), Inches(1.5), Inches(8), Inches(0.35), "放在上下文哪里", 14, True, NAVY)
rows = [
    ("system", "引用约定（固定，可缓存）", LIGHT, MUTED),
    ("历史", "对话历史（只追加；图片位置只留编号标签）", LIGHT, MUTED),
    ("developer", "视觉上下文瘦视图（本次请求现拼，不写回历史）", SOFT, TEAL_D),
    ("user", "当前这句话：「再淡一点」", WHITE, NAVY),
]
for i, (role, text, cb, fg) in enumerate(rows):
    t = Inches(1.9 + i * 0.58)
    rect(s, Inches(4.8), t, Inches(8.05), Inches(0.5), cb, fg, 1.5 if role == "developer" else 1.0)
    label(s, Inches(4.95), t + Inches(0.1), Inches(1.3), Inches(0.35), role, 12, True, fg)
    label(s, Inches(6.25), t + Inches(0.1), Inches(6.5), Inches(0.35), text, 12, role == "developer", fg)
card(s, Inches(4.8), Inches(4.3), Inches(3.95), Inches(2.6), "为什么用 developer 角色", [
    "这是 Runtime 注入的状态，不是用户说的话",
    "模型会把它当查编号的清单，不当用户意图",
    "协议不支持 developer 时，退到紧挨 query 的单独一条 user，用 <VisionContext> 标签包住",
], TEAL_D, WHITE, 11.5)
card(s, Inches(8.9), Inches(4.3), Inches(3.95), Inches(2.6), "为什么固定挂载，不按场景挂", [
    "场景列举不全：纯聊天轮也会说「刚才那张」",
    "体积已在块内裁剪，不需要场景开关",
    "位置固定，前缀缓存稳定",
    "会话里没有图时整块不出现",
], TEAL_D, WHITE, 11.5)

# ---------- 9 结构 ----------
s = blank()
bg(s)
header(s, "视觉上下文的结构：全量账本 vs 模型看到的瘦视图", "全量留在 Runtime，记真实地址；瘦视图从全量裁出，只给模型做决定需要的字段")
footer(s, 9)
code(s, Inches(0.45), Inches(1.1), Inches(6.55), Inches(5.0), """{
  "VisionContext": {
    "imageInfo": [
      { "number": 3,  "source": "upload",
        "fileId": "obs-key-selfie", "obsBucketName": "vision",
        "desc": "室内自拍", "turn": 1 },
      { "number": 15, "source": "search",
        "uri": "gallery://10082",
        "desc": "日落，海边，有太阳",
        "resultId": "a1b2c3d4", "batchIndex": 2, "turn": 4 },
      { "number": 61, "source": "edit",
        "fileId": "obs-key-hat", "obsBucketName": "vision",
        "desc": "第 52 张加了帽子",
        "resultId": "e5f6a7b8", "batchIndex": 0, "turn": 6 }
    ],
    "searches": [
      { "resultId": "a1b2c3d4", "query": "海边日落",
        "first": 13, "count": 48, "turn": 4 } ],
    "picked": [61],
    "nextNumber": 62
  }
}""", 10.5, "全量账本（Runtime 内部，不进模型）")
code(s, Inches(7.2), Inches(1.1), Inches(5.7), Inches(3.0), """{
  "imageInfo": [
    { "number": 3,  "source": "upload", "desc": "自拍" },
    { "number": 15, "source": "search", "desc": "日落有太阳" },
    { "number": 61, "source": "edit",   "desc": "#52 加帽子" }
  ],
  "searches": [
    { "query": "海边日落", "first": 13, "count": 48 } ],
  "picked": [61]
}""", 10, "瘦视图（developer 消息里给模型）")
table(s, Inches(7.2), Inches(4.25), Inches(5.7), [
    ["字段", "含义"],
    ["number", "会话内编号，模型和引用都只用它"],
    ["source", "upload / search / web / gen / edit / clip"],
    ["fileId / url / uri", "云对象 id / 公网链接 / 本地路径，有几个记几个"],
    ["desc", "tag、caption 拼成的一句话，工具返回为主"],
    ["resultId · batchIndex · turn", "来自哪次工具返回、第几张、第几轮"],
    ["searches · picked", "最近几批搜索（每批一个对象）· 当前选中"],
], [2.0, 3.7], size=10, row_h=0.38)
label(s, Inches(0.45), Inches(6.25), Inches(6.6), Inches(0.75), "瘦视图列哪些行：当前选中必列；上传、生成、修图结果列最近 3～5 轮；搜索图不逐张列，每批一个对象，被用过才单独列。不进账本：用户原话、像素、签名 url、宽高。", 11, False, MUTED)

# ---------- 9b 搜索批次 ----------
s = blank()
bg(s)
header(s, "搜索结果怎么给模型：每批一个对象，保留最近几批", "账本仍是每张一行；瘦视图里搜索不逐张列行，按批给出搜索词和编号区间，可整批、跨批引用")
footer(s, 10)
label(s, Inches(0.45), Inches(1.1), Inches(6.4), Inches(0.35), "两种给法对比", 14, True, NAVY)
table(s, Inches(0.45), Inches(1.5), Inches(6.4), [
    ["", "逐张列行（原）", "每批一个对象（采用）"],
    ["每轮 token", "约 1k，每轮重发", "约 30"],
    ["「第 3 张」", "能做，用不上明细", "首号 + 3 − 1"],
    ["「都加进相册」", "逐个抄编号，易漏", "${vision.search[-1]}"],
    ["先搜猫再搜狗", "60 行混在一起", "两个对象，按搜索词区分"],
    ["「有太阳的那张」", "只覆盖前 30 张", "内置选图，多一轮"],
], [1.75, 2.15, 2.5], size=11, row_h=0.5)
card(s, Inches(0.45), Inches(4.75), Inches(6.4), Inches(2.15), "规则", [
    ("保留几批：", "最近 5 批；更早的批次移出列表，图片编号照样能用"),
    ("最近搜索：", "lastSearch = 最后一批，「第 x 张」默认指它"),
    ("单独列行：", "搜索图被选中或用过一次后才进 imageInfo"),
    ("上限：", "工具声明张数上限，展开超限不调用，先向用户确认"),
], TEAL_D, WHITE, 11.5)
code(s, Inches(7.05), Inches(1.1), Inches(5.85), Inches(3.1), """developer
  { "imageInfo": [],
    "searches": [
      { "query": "猫猫", "first": 13, "count": 12 },
      { "query": "狗狗", "first": 25, "count": 8 } ],
    "picked": [] }
user  把它们都加进萌宠相册""", 10.5, "例：先搜猫、再搜狗")
code(s, Inches(7.05), Inches(4.35), Inches(5.85), Inches(1.0), """album.add { "images": ["${vision.search[-2:]}"],
            "album": "萌宠" }""", 10.5, "模型输出")
card(s, Inches(7.05), Inches(5.5), Inches(5.85), Inches(1.4), "Runtime", [
    "展开为 #13～#32 共 20 张；端上相册收本地路径，不搬运",
    "中间多搜了兔子：模型按搜索词写 search[-3]、search[-2]",
], PURPLE, WHITE, 11)

# ---------- 10 抽取 + 编号标签 ----------
s = blank()
bg(s)
header(s, "抽取后历史里怎么留：地址换成编号标签", "工具结果写进历史时，Runtime 同时入账、分配编号，把原来的地址替换成短标签；给用户看的展示不变")
footer(s, 11)
table(s, Inches(0.45), Inches(1.1), Inches(12.45), [
    ["来源", "现状：写进历史的原文（模型要从里面认图）", "抽取后：历史里留的编号标签", "账本里记的那一行"],
    ["文生图", ("mono", "{\"role\":\"toolResult\",\"type\":\"text\",\n \"text\":\"…【文生图】…thumb: https://cdn…/dog_1.png…\"}"), "文生图：已生成 1 张 → #62 漫画小狗", ("mono", "#62 gen  url=https://cdn…/dog_1.png")],
    ["图库搜索", ("mono", "{\"mediaUri\":\"file://media/Photo/10082\",\"order\":1},\n{\"mediaUri\":\"file://media/Photo/10090\",\"order\":2}, … ×48"), "图库搜索：找到 48 张 → #13～#60", ("mono", "#13～#60 search  uri=file://media/Photo/…\nsearches+={first:13, count:48}")],
    ["修图", ("mono", "{\"role\":\"toolResult\",\"type\":\"text\",\n \"text\":\"…\\\"outputUri\\\":\\\"file:/…/edit_52.jpg\\\"…\"}"), "修图：已完成 → #61（基于 #52）", ("mono", "#61 edit  uri=file:/…/edit_52.jpg\npicked=[61]")],
    ["用户上传", "用户消息 + 上传图片信息（云 id、桶名）", "[图片 #3] 帮我把背景换掉", ("mono", "#3 upload  fileId=obs-key-selfie\nobsBucketName=vision")],
], [1.2, 4.9, 3.25, 3.1], size=11, row_h=0.78)
card(s, Inches(0.45), Inches(5.15), Inches(4.05), Inches(1.75), "标签不是占位符", [
    "历史里的 #62 只是标签，不需要 Runtime 解析",
    "模型要用图时自己写 ${vision.image[62]}",
], TEAL_D, WHITE, 11.5)
card(s, Inches(4.65), Inches(5.15), Inches(4.05), Inches(1.75), "标签永久有效", [
    "编号永不回收，写进历史后一直对得上",
    "会变的（当前选中、老化）只在瘦视图里，不写历史",
], TEAL_D, WHITE, 11.5)
card(s, Inches(8.85), Inches(5.15), Inches(4.05), Inches(1.75), "为什么不「原文不变」", [
    "历史里留着地址，模型会绕开编号直接抄 uri",
    "同一张图占两份 token；错误用例消不掉",
], ROSE, WHITE, 11.5)
label(s, Inches(0.45), Inches(6.9), Inches(12.4), Inches(0.25), "注：现状原文按 skill 有效图源规则还原，字段以实际工具返回为准。", 9.5, False, MUTED)

# ---------- 11 完整样例 ----------
s = blank()
bg(s)
header(s, "完整样例：用户说「再淡一点」时，模型实际看到的上下文", "会话已有 12 张图；搜索 48 张编号 13～60；把搜索第 40 张（#52）加了帽子得到 #61")
footer(s, 12)
code(s, Inches(0.45), Inches(1.05), Inches(7.6), Inches(6.0), """system     本会话图片用编号指代；给工具传图只写 ${vision.…}，不写地址
           「第 x 张」写 ${vision.lastSearch[x]}；「这张」写 ${vision.picked}

user       帮我搜去年在海边拍的照片
assistant  tool_call gallery.search { "query": "去年 海边" }
tool       图库搜索：找到 48 张 → #13～#60
assistant  找到 48 张，要处理哪几张？
user       把第 40 张 P 个帽子
assistant  tool_call image.edit {
             "images": ["${vision.lastSearch[40]}"],
             "instruction": "加一顶帽子" }
tool       修图：已完成 → #61（基于 #52）
assistant  加好了

developer  （本次请求现拼，不写回历史）
  { "imageInfo": [
      { "number": 3,  "source": "upload", "desc": "室内自拍" },
      { "number": 52, "source": "search", "desc": "海边，戴墨镜" },
      { "number": 61, "source": "edit", "desc": "#52 加了帽子" } ],
    "searches": [ { "query": "去年 海边",
                    "first": 13, "count": 48 } ],
    "picked": [61] }

user       再淡一点""", 10, "模型输入（按消息角色排列）")
code(s, Inches(8.25), Inches(1.05), Inches(4.65), Inches(1.55), """image.edit {
  "images": ["${vision.picked}"],
  "instruction": "颜色再淡一点" }""", 10.5, "模型输出")
card(s, Inches(8.25), Inches(2.75), Inches(4.65), Inches(4.3), "看点", [
    ("历史：", "工具结果里只有编号标签，没有任何地址"),
    ("瘦视图：", "48 张搜索结果只占一个批次对象；#52 被修过才单独列出"),
    ("「第 40 张」：", "Runtime 按 13 + 40 − 1 = 52 换算，模型不需要看见 #52"),
    ("「再淡一点」：", "${vision.picked} 解析为 #61，不会翻到更早的修图结果"),
    ("缓存：", "system 固定；developer 每轮覆盖，位置不变"),
], TEAL_D, WHITE, 12)

# ---------- 12 引用 ----------
s = blank()
bg(s)
header(s, "③ 引用：模型只写编号引用，Runtime 解析", "沿用现有 ${…} 参数引用机制，新增 vision 命名空间")
step_strip(s, 2)
footer(s, 13)
table(s, Inches(0.45), Inches(1.55), Inches(7.0), [
    ["用户说的", "模型写", "Runtime 取"],
    ["这张 / 刚才那张 / 再淡一点", ("mono", "${vision.picked}"), "当前选中"],
    ["第 15 张（瘦视图里的编号）", ("mono", "${vision.image[15]}"), "编号 15"],
    ["搜索结果第 3 张", ("mono", "${vision.lastSearch[3]}"), "首号 + 3 − 1"],
    ["最后两张", ("mono", "${vision.lastSearch[-2:]}"), "这批末尾两张"],
    ["这些都要", ("mono", "${vision.search[-1]}"), "最近一批全部"],
    ["猫和狗都要（两次搜索）", ("mono", "${vision.search[-2:]}"), "最近两批全部"],
    ["我刚传的", ("mono", "${vision.lastUpload}"), "最近一次上传那批"],
], [2.6, 2.5, 1.9], size=11, row_h=0.42)
card(s, Inches(0.45), Inches(5.05), Inches(7.0), Inches(1.85), "解析规则", [
    "编号不存在或越界 → 不调用工具，退回模型重选，不猜",
    "解析成功并用作图片参数 → 这些编号写入当前选中",
    "模型直接写了地址 → 按现有掩码规则拦截，不透传",
], PURPLE, WHITE, 12)
label(s, Inches(7.7), Inches(1.5), Inches(5.2), Inches(0.35), "四种选法", 14, True, NAVY)
table(s, Inches(7.7), Inches(1.9), Inches(5.2), [
    ["选法", "例子", "谁决定"],
    ["序号", "第 3 张、最后两张", "模型写序号"],
    ["整批", "这些都要、猫和狗都加进去", "模型写批次引用"],
    ["眼前这张", "上传、生成、用过的图，看描述能认", "模型写编号"],
    ["按内容在批里挑", "有太阳的那张", "内置选图工具"],
    ["用户点选", "界面上勾了几张", "端侧直接上报编号"],
], [1.3, 2.3, 1.6], size=10.5, row_h=0.43)
code(s, Inches(7.7), Inches(4.75), Inches(5.2), Inches(2.15), """入参 { "scope": "search[-1]",
       "query": "有太阳", "limit": 1 }
返回 { "numbers": [15],
       "reason": "海边日落，太阳在画面中央" }
先按描述过滤，不够再让视觉模型看候选缩略图
只做选择：不上传、不下载、不转格式""", 10.5, "内置选图 vision.select")

# ---------- 13 转换 + 执行 ----------
s = blank()
bg(s)
header(s, "④ 转换 + ⑤ 执行：按下一个工具的要求备图，少一轮推理", "工具配置声明在端上还是云上执行（runsOn）、收什么地址（accepts）；Runtime 只搬被引用的那几张")
step_strip(s, 3)
footer(s, 14)
table(s, Inches(0.45), Inches(1.55), Inches(6.4), [
    ["下个工具要", "账本里有", "Runtime 做"],
    ["云 id", "云 id", "直接给"],
    ["云 id", "只有本地 uri", "直接调上传工具，拿到云 id"],
    ["本地 uri（端剪辑）", "只有公网 url / 云 id", "下载到沙箱"],
    ["公网 url", "云 id", "生成临时签名 url（每次现签，不存）"],
], [1.75, 1.85, 2.8], size=11.5, row_h=0.52)
card(s, Inches(0.45), Inches(4.35), Inches(6.4), Inches(2.55), "转换完成后", [
    "上传 / 下载得到的新地址写回账本这一行，同一张图下次不再重复搬运",
    "⑤ 工具只收真实地址，不感知编号",
    "修图 / 融合 / 剪辑的产出按 ① 入账，拿到新编号并设为当前选中",
], AMBER, WHITE, 12)
label(s, Inches(7.1), Inches(1.5), Inches(5.8), Inches(0.35), "例：把图库里的图交给云修图", 14, True, NAVY)
for k, (ttl, steps, c, cb) in enumerate([
    ("现状：两轮模型推理", ["模型：调上传工具（抄图库 uri）", "工具返回云 id", "模型：再调修图（抄云 id）", "修图执行"], ROSE, ROSE_BG),
    ("方案：一轮模型推理", ["模型：调修图（图片写 #15 的引用）", "Runtime：发现修图要云 id、#15 只有本地 uri", "Runtime：直接调上传，云 id 写回 #15", "修图执行"], GREEN, GREEN_BG),
]):
    l = Inches(7.1 + k * 2.95)
    rect(s, l, Inches(1.9), Inches(2.85), Inches(5.0), cb, c, 1.25)
    label(s, l + Inches(0.1), Inches(1.98), Inches(2.65), Inches(0.4), ttl, 13, True, c, PP_ALIGN.CENTER)
    for j, st in enumerate(steps):
        t = Inches(2.5 + j * 1.07)
        is_model = st.startswith("模型")
        rect(s, l + Inches(0.15), t, Inches(2.55), Inches(0.78), WHITE, c if is_model else LINE, 1.5 if is_model else 1.0)
        label(s, l + Inches(0.22), t + Inches(0.08), Inches(2.4), Inches(0.68), st, 11, is_model, NAVY if is_model else SLATE)
        if j < len(steps) - 1:
            label(s, l, t + Inches(0.76), Inches(2.85), Inches(0.3), "▼", 10, False, MUTED, PP_ALIGN.CENTER)

# ---------- 14 开发改造：一次请求里的改造点 ----------
s = blank()
bg(s)
header(s, "开发怎么改（一）：改造点在一次请求里的位置", "沿着一次「工具返回 → 下一轮模型 → 调下一个工具」走一遍，标出新增和改造的环节")
footer(s, 15)
flow = [
    ("工具返回", "图库搜索 / 文生图 / 修图 / 上传回执", "现有", LINE, WHITE, MUTED),
    ("入账 + 换标签", "追加账本行、分配编号；写历史时把地址换成编号标签", "改造", AMBER, AMBER_BG, AMBER),
    ("视觉账本", "会话级存储：图片行、最近几批搜索、当前选中、下一个编号", "新增", ROSE, ROSE_BG, ROSE),
    ("拼瘦视图", "每轮从账本裁出 developer 块，搜索每批一个对象，固定位置", "新增", ROSE, ROSE_BG, ROSE),
    ("模型", "看编号写 ${vision.…}；按内容挑图调内置选图", "约定", PURPLE, PURPLE_BG, PURPLE),
    ("引用解析", "${vision.…} → 账本行；越界不调；写当前选中", "改造", AMBER, AMBER_BG, AMBER),
    ("转换", "按工具 runsOn / accepts 上传、下载、签名，写回", "新增", ROSE, ROSE_BG, ROSE),
    ("工具执行", "产出图回到「入账」", "现有", LINE, WHITE, MUTED),
]
bw, gap = Inches(1.47), Inches(0.1)
for i, (ttl, desc, tag, border, cb, fg) in enumerate(flow):
    l = Inches(0.45) + i * (bw + gap)
    rect(s, l, Inches(1.25), bw, Inches(2.35), cb, border, 1.5)
    label(s, l + Inches(0.06), Inches(1.32), bw - Inches(0.12), Inches(0.4), ttl, 12.5, True, NAVY, PP_ALIGN.CENTER)
    label(s, l + Inches(0.08), Inches(1.8), bw - Inches(0.16), Inches(1.4), desc, 10.5, False, SLATE, PP_ALIGN.CENTER)
    pill(s, l + Inches(0.33), Inches(3.15), bw - Inches(0.66), Inches(0.3), tag, fg, WHITE, 10)
    if i < len(flow) - 1:
        label(s, l + bw - Inches(0.05), Inches(2.2), gap + Inches(0.1), Inches(0.3), "›", 16, True, MUTED, PP_ALIGN.CENTER)
label(s, Inches(0.45), Inches(3.8), Inches(12), Inches(0.35), "按端 / 云分层看要动哪里", 14, True, NAVY)
layers = [
    ("端侧 App", ["上传完成回执收敛成一条", "图片报文用独立命名，避免与文件报文互相覆盖", "界面点选 / 图搜卡选中上报编号"], BLUE, BLUE_BG),
    ("对话 Runtime（主战场）", ["视觉账本、入账钩子、历史标签替换", "${vision.…} 引用解析 + 越界短路", "转换：上传激活、下载新建、写回", "内置选图、收编旧的「当前图片」上下文"], ROSE, ROSE_BG),
    ("prompt 拼装（NLU）", ["渲染 developer 块，位置固定在当前句之前", "下线「前 30 张」进多模态，改按需看图", "系统提示写入引用约定"], PURPLE, PURPLE_BG),
    ("图搜服务", ["初期不改：仍按原图片 id 工作", "可选：补读视觉上下文字段", "确认图片缓存过期与账本对齐"], GREEN, GREEN_BG),
]
for i, (ttl, items, c, cb) in enumerate(layers):
    l = Inches(0.45 + i * 3.13)
    card(s, l, Inches(4.2), Inches(3.0), Inches(2.7), ttl, items, c, cb, 11.5, 13.5)

# ---------- 15 开发改造：模块与工作量 ----------
s = blank()
bg(s)
header(s, "开发怎么改（二）：模块清单与工作量", "人日取自三仓代码对照分析；P0 主链路约 1.5～2 人月（选图提前到 P0、去掉 30 张截断，增减大致相抵），P0 + P1 约 2.5～3.5 人月")
footer(s, 16)
table(s, Inches(0.45), Inches(1.05), Inches(12.45), [
    ["归属", "模块", "改什么", "量级（人日）", "阶段"],
    ["Runtime", "视觉账本", "会话级存储：图片行 + 最近几批搜索 + 当前选中 + 下一个编号；独立存储 key，避免会话上下文膨胀", "2～3", "P0-a"],
    ["Runtime", "工具返回入账", "工具返回后入账；按 media[] 或工具配置抽取；解析端侧图库搜索回传事件；写历史时地址换编号标签", "5～8（标签替换另评估）", "P0-a"],
    ["Runtime", "工具配置", "新增 media / runsOn（复用现有端云执行标识）/ accepts", "1～2", "P0-a"],
    ["Runtime", "引用解析", "vision 命名空间解析器（含批次、区间、张数上限）；越界短路；感知目标工具与执行端", "8～12", "P0-a"],
    ["Runtime + NLU", "瘦视图 + 系统提示", "每轮拼 developer 块（搜索每批一个对象）；系统提示写引用约定；下线前 30 张进多模态", "7～13 + 协同", "P0-b"],
    ["Runtime", "端云转换", "激活已有但未启用的 OBS 上传链路；新建下载到沙箱；搬运编排 + 写回", "10～15", "P0-c"],
    ["Runtime", "上传 / 文生图入账", "上传回执事件入账；文生图异步回调入账", "4～7", "P1"],
    ["Runtime", "内置选图 / 看图", "vision.select：描述过滤 + 视觉模型看候选；vision.load 按需看图", "5～8", "P0-b"],
    ["Runtime", "收编旧上下文", "原「当前图片」上下文（≥8 处构建）改为从账本取数，对外结构保留", "5～8", "P1"],
    ["Runtime", "工具接入", "图库搜索 / 修图（P0），文生图 / 网搜 / 剪辑（P1）", "3～5", "P0 / P1"],
    ["端侧", "上传与选图上报", "上传回执 3 条收敛 1 条；图片报文独立命名；点选上报编号", "10～15（手机 / PC ×1.5）", "P1"],
    ["图搜", "可选适配", "初期不改；可选补读视觉上下文字段；缓存过期对齐确认", "0（可选 3～5）", "P1 / P2"],
    ["Runtime", "老化 + 观测", "瘦视图按轮次筛选；入账数、引用失败、搬运耗时打点", "3～4", "P2"],
], [1.3, 1.6, 6.15, 2.2, 1.2], size=10.5, row_h=0.42)

# ---------- 16 落地节奏与风险 ----------
s = blank()
bg(s)
header(s, "落地节奏与风险", "先在 Runtime 内闭环跑通编号引用，再接 NLU 让模型看得见，最后打通端云搬运")
footer(s, 17)
phases = [
    ("P0-a", "Runtime 内闭环", "账本 · 入账 + 标签 · 工具配置 · 引用解析", "跑通：搜索入账 → ${vision.N} 能解析", ROSE),
    ("P0-b", "NLU 协同", "瘦视图 developer 块 · 内置选图 / 看图 · 系统提示约定", "跑通：模型看得见、会写编号", RGBColor(194, 65, 12)),
    ("P0-c", "端云转换", "上传激活 · 下载新建 · 搬运写回", "跑通：端图交云修图、云图交端剪辑", RGBColor(154, 52, 18)),
    ("P1", "收编与扩展", "上传 / 文生图入账 · 收编旧上下文 · 端侧上报 · 更多工具", "", BLUE),
    ("P2", "治理", "老化 · 观测", "", MUTED),
]
for i, (ph, ttl, body, goal, c) in enumerate(phases):
    t = Inches(1.15 + i * 0.83)
    pill(s, Inches(0.45), t + Inches(0.12), Inches(0.95), Inches(0.45), ph, WHITE, c, 13)
    rect(s, Inches(1.55), t, Inches(6.3), Inches(0.7), WHITE, c, 1.25)
    tf = tbox(s, Inches(1.7), t + Inches(0.05), Inches(6.05), Inches(0.62))
    run(tf.paragraphs[0], ttl + "　", 12.5, True, c)
    run(tf.paragraphs[0], body, 11.5, False, SLATE)
    if goal:
        run(tf.add_paragraph(), goal, 10.5, False, MUTED)
card(s, Inches(8.1), Inches(1.15), Inches(4.8), Inches(5.75), "风险与依赖", [
    ("关键路径：", "最终 prompt 由 NLU 拼装，瘦视图位置、批次对象、历史标签都要跨团队约定"),
    ("命名冲突：", "Runtime 已有同名的轮级 VisionContext，账本本体需另起名（如 VisionLedger）"),
    ("搜索不逐张列行：", "「有 xx 的那张」要多一轮选图；上线前用混合评测集对比准确率与轮数"),
    ("图库搜索结果在端侧：", "经事件回传云侧，入账要单独解析"),
    ("图片缓存会过期：", "编号永不回收 ≠ 图片字节永在，需对齐过期与续期"),
    ("上传链路未启用：", "端云转换依赖的 OBS 上传组件需激活并验证；本地下载需新建"),
    ("工程约束：", "新功能走开关，配置模板与本地配置双写"),
], ROSE, WHITE, 11.5)

# ---------- 17 验收 ----------
s = blank()
bg(s)
header(s, "验收用例", "覆盖序号、内容描述、跨来源、多图、端云搬运、越界和老化")
footer(s, 18)
table(s, Inches(0.45), Inches(1.05), Inches(12.45), [
    ["#", "用户操作", "期望", "阶段"],
    ["1", "搜「去年拍的照片」，返回 48 张", "入账 48 行，编号连续；瘦视图只有一个批次对象；历史只留「#13～#60」", "P0"],
    ["2", "「第 3 张 P 个帽子」", "模型写 ${vision.lastSearch[3]}；云修图拿到可访问地址；新图入账为修图并成为当前选中", "P0"],
    ["3", "「再淡一点」", "用当前选中，即上一步的新图", "P0"],
    ["4", "「第 40 张」", "按首号 + 40 − 1 取到", "P0"],
    ["5", "「有太阳的那张」，该图在第 42 张", "调内置选图，返回对应编号", "P0"],
    ["6", "搜索后文生图，再说「搜索结果第 2 张」", "最近搜索没被文生图覆盖，取到正确的图", "P0"],
    ["7", "上传自拍后说「和刚才搜的第 5 张融合」", "最近上传与搜索第 5 张同时解析成功", "P0"],
    ["8", "云修图结果拿去端上剪辑", "下载到沙箱，本地路径写回该行，剪辑工具拿到路径", "P0-c"],
    ["9", "同一张图库图连续两次给云工具", "只上传一次", "P0-c"],
    ["10", "「第 60 张」，本次只搜到 48 张", "不调用工具，提示越界", "P0"],
    ["11", "10 轮后说「第 15 张」", "该行已不在瘦视图，仍能取到", "P2"],
    ["12", "文生图后说「在这张上接着改」（现状错误用例）", "用文生图结果 #62，不会翻到更早的修图结果", "P0"],
    ["13", "先搜猫（12 张）再搜狗（8 张），「都加进萌宠相册」", "模型写 ${vision.search[-2:]}，相册收到 20 张；中间多搜了兔子时不含兔子", "P0"],
], [0.5, 4.1, 6.85, 1.0], size=10.5, row_h=0.4)

prs.save(OUT)
print(f"saved {OUT}")
