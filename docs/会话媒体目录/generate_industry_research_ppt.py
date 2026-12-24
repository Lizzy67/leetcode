#!/usr/bin/env python3
"""多轮多图接续与选图：业界调研汇报 PPT（内容对应 vision-context-industry-practice.md）"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "vision_context_industry_research.pptx"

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
ZEBRA = RGBColor(241, 245, 249)

FONT = "Microsoft YaHei"
MONO = "Consolas"
TOTAL = 14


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
    run(tf.paragraphs[0], f"多轮多图接续与选图 · 业界调研 ｜ {page}/{TOTAL}", 9, False, MUTED)


def label(slide, l, t, w, h, text, size=12, bold=False, color=SLATE, align=PP_ALIGN.LEFT):
    tf = tbox(slide, l, t, w, h)
    p = tf.paragraphs[0]
    p.alignment = align
    run(p, text, size, bold, color)
    return tf


def card(slide, l, t, w, h, title, lines, accent=TEAL_D, color=WHITE, size=11.5, title_size=14):
    rect(slide, l, t, w, h, color, accent, 1.25)
    tf = tbox(slide, l + Inches(0.14), t + Inches(0.08), w - Inches(0.28), h - Inches(0.14))
    run(tf.paragraphs[0], title, title_size, True, accent)
    tf.paragraphs[0].space_after = Pt(4)
    for item in lines:
        p = tf.add_paragraph()
        p.space_after = Pt(3)
        if isinstance(item, tuple):
            run(p, item[0], size, True, TEAL_D)
            run(p, item[1], size, False, SLATE)
        else:
            run(p, "• " + item, size, False, SLATE)
    return tf


def code(slide, l, t, w, h, text, size=10, title=None):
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


def pill(slide, l, t, w, h, text, fg, bgc, size=12, bold=True):
    sh = rect(slide, l, t, w, h, bgc, fg, 1.0)
    sh.adjustments[0] = 0.5
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, text, size, bold, fg)


def table(slide, l, t, w, rows, col_w, size=11, row_h=0.36, head_bg=HEAD_BG, zebra=True, first_bold=True):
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
                    run(p, line, size - (0.5 if mono else 0), first_bold and j == 0,
                        NAVY if j == 0 else SLATE, MONO if mono else FONT)
            cell.fill.solid()
            cell.fill.fore_color.rgb = head_bg if i == 0 else (WHITE if (not zebra or i % 2) else ZEBRA)
    return tbl


def note(slide, l, t, w, h, text, fg=TEAL_D, bgc=SOFT, size=12):
    rect(slide, l, t, w, h, bgc, fg, 1.0)
    tf = tbox(slide, l + Inches(0.14), t + Inches(0.06), w - Inches(0.28), h - Inches(0.1))
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run(p, line, size, True if i == 0 else False, fg if i == 0 else SLATE)


def new_slide(title, sub, page):
    s = blank()
    bg(s)
    header(s, title, sub)
    footer(s, page)
    return s


# ---------- 1 封面 ----------
s = blank()
bg(s, WHITE)
rect(s, 0, 0, W, Inches(0.12), TEAL, None, shape=MSO_SHAPE.RECTANGLE)
rect(s, Inches(0.8), Inches(2.2), Inches(0.09), Inches(1.5), TEAL, None, shape=MSO_SHAPE.RECTANGLE)
label(s, Inches(1.1), Inches(2.1), Inches(11.2), Inches(0.9), "多轮多图接续与选图", 34, True, NAVY)
label(s, Inches(1.1), Inches(3.0), Inches(11.2), Inches(0.5), "业界调研：场景 → 方案大类 → 各家实现", 18, False, TEAL_D)
for i, (t, fg, bgc) in enumerate([
    ("场景入口", BLUE, BLUE_BG), ("五类方案", TEAL_D, SOFT), ("模型厂商", PURPLE, PURPLE_BG),
    ("Agent 框架", AMBER, AMBER_BG), ("和我们对照", GREEN, GREEN_BG),
]):
    pill(s, Inches(1.1 + i * 1.75), Inches(4.2), Inches(1.5), Inches(0.46), t, fg, bgc, 13)
label(s, Inches(1.1), Inches(5.0), Inches(11.2), Inches(0.8),
      "调研对象：OpenAI / Anthropic / Gemini / Grok API，Google ADK，LangChain / Deep Agents，\nCursor、Claude Code、Codex、DeepSeek Harness，MCP，Midjourney / ChatGPT / Google Photos", 12, False, MUTED)
label(s, Inches(1.1), Inches(6.4), Inches(11.5), Inches(0.4), "智能体语音助手 · 视觉上下文（VisionContext）· 业界对照", 13, False, MUTED)

# ---------- 2 结论 ----------
s = new_slide("结论", "接得好的产品都不靠模型自己记住哪张是哪张，而是借外力", 2)
conclusions = [
    ("借外力", "界面点选、服务端接上一条链、给图贴名字、名单加按需加载，四种办法各有适用场景。", BLUE, BLUE_BG),
    ("厂商只管 id", "模型厂商保证「这张图有个 id，后面还能再用」，并建议多图时贴 Image 1: 标签；会话里有哪些图、第几张是哪张，要应用自己记。", PURPLE, PURPLE_BG),
    ("框架最接近的是 ADK", "文件存在会话旁边，每轮现加一份名单，模型要看时再加载、只附一次。编程类 agent 走另一条路：默认把图全给模型，路径当名字。", AMBER, AMBER_BG),
    ("要我们自己补的", "没找到哪家做了会话级、永不回收、可按批次引用的编号，也没找到调用前把指代换成工具地址的通用做法。", GREEN, GREEN_BG),
]
for i, (t, d, fg, bgc) in enumerate(conclusions):
    top = Inches(1.15 + i * 1.42)
    rect(s, Inches(0.5), top, Inches(12.35), Inches(1.28), WHITE, fg, 1.25)
    rect(s, Inches(0.5), top, Inches(0.1), Inches(1.28), fg, None, shape=MSO_SHAPE.RECTANGLE)
    tf = tbox(s, Inches(0.78), top + Inches(0.12), Inches(11.9), Inches(1.05))
    run(tf.paragraphs[0], t, 16, True, fg)
    p = tf.add_paragraph()
    run(p, d, 13, False, SLATE)

# ---------- 3 场景入口 ----------
s = new_slide("场景入口：用户会怎么指代图", "难度从「接上上一张」到「跨来源组合」逐级上升", 3)
table(s, Inches(0.5), Inches(1.15), Inches(12.35), [
    ["场景", "用户怎么说", "难在哪"],
    ["连续改最新一张", "文生图后「再写实一点」", "只要接上上一张"],
    ["回到之前某张", "「把两轮前修的那张再改一下」", "中间插了别的图，模型容易拿错（错误用例：文生图续写拿到两轮前的修图结果）"],
    ["在一批里按序号挑", "「第 3 张」", "序号要跨轮稳定，下一次搜索不能又从 1 开始"],
    ["按内容挑", "「有太阳的那张」", "要看像素或描述"],
    ["整批、跨批", "「猫和狗都加进萌宠相册」", "要能指代一整批，甚至几批"],
    ["跨来源组合", "「把我上传的那张和刚生成的拼一起」", "上传、图库、生成的地址格式不同，工具要的格式也不同"],
], [2.4, 3.6, 6.35], size=12, row_h=0.5)
note(s, Inches(0.5), Inches(5.0), Inches(12.35), Inches(1.85),
     "公开评测说明纯靠模型不够\n"
     "MMID（KDD 2026）：用户说「刚才选的那件」，从 4 张候选里选对。GPT-4o 85.5%，开源模型平均 28.8%（4 选 1 瞎猜约 25%）。\n"
     "MMRC（ACL 2025）：多图开放对话越长记忆越差、中段最差；「记笔记」能提升文字事实的回忆，对「记住哪张图是哪张」几乎没用。\n"
     "→ 文字笔记管得住事实，管不住图的身份；要稳定指代，得给每张图一个明确标识。", size=12)

# ---------- 4 评测展开 ----------
s = new_slide("评测展开：模型认图的能力和「记笔记」的边界", "两篇论文的测试设置与结果", 4)
card(s, Inches(0.5), Inches(1.1), Inches(6.05), Inches(4.35), "MMID：视觉指代召回", [
    ("场景：", "韩语服装导购对话，平均每段约 10 张图，图在对话中途陆续出现"),
    ("题目：", "用户说「刚才选的那件」，从 4 张候选图里选"),
    ("干扰项：", "对话里出现过的别的图；属性略改的相似图"),
    ("结果：", "GPT-4o 85.5%，Qwen3-VL-8B 53.8%，开源平均 28.8%"),
    ("解读：", "只有 4 个候选，GPT-4o 仍约 1/7 选错；图换成属性文字后 GPT-4o 降到 64.5%"),
    ("局限：", "闭源只测了 2024 年的 GPT-4o，领域只有服装"),
], accent=BLUE, size=11.5)
card(s, Inches(6.8), Inches(1.1), Inches(6.05), Inches(4.35), "MMRC：记笔记", [
    ("场景：", "354 个真实用户的多图开放对话，每段 4～22 轮，0～5 分打分"),
    ("做法：", "另起一个模型，每轮用户发言后把关键偏好和事实更新进一份 JSON 笔记；答题时把笔记附进提示"),
    ("提升：", "记忆召回、信息提取、信息更新明显提升，弱模型涨 1.5～2 分，GPT-4o 涨 0.2～0.4 分"),
    ("没用的：", "「记住哪张图是哪张、属于谁」的图片管理只涨 0.02～0.20 分"),
    ("代价：", "每轮多一次模型调用"),
], accent=PURPLE, size=11.5)
note(s, Inches(0.5), Inches(5.65), Inches(12.35), Inches(1.25),
     "对我们的意义\n"
     "用文字笔记记偏好和事实管用，但管不住图的身份；让模型凭对话自己认图，最好的模型在 4 选 1 的简化题里也会错。\n"
     "稳定指代要靠每张图一个明确标识，由 runtime 解析。", size=12)

# ---------- 5 五类方案 ----------
s = new_slide("可选的几大类方案", "按「怎么指代图」分五类", 5)
table(s, Inches(0.4), Inches(1.1), Inches(12.55), [
    ["方案", "怎么指代", "代表", "适合", "接不上的地方"],
    ["A. 界面点选", "用户点哪张就是哪张", "Midjourney U1～U4 / V1～V4；ChatGPT 圈位置；Google Photos 先打开一张", "全部，无歧义", "依赖点击，语音用不上"],
    ["B. 服务端接链", "模型从接回的历史里判断", "OpenAI / Grok previous_response_id；Gemini thought signature", "连续改最新一张", "回到之前某张、按序号、整批，仍靠猜"],
    ["C. 给图贴名字", "文字标签 Image 1:", "Anthropic、Gemini 建议；Codex [Image #N]；DeepSeek Harness 哈希 id", "一次请求内分得清", "框架不保证跨轮跨批稳定"],
    ["D. 名单 + 按需加载", "文件名或路径", "ADK LoadArtifactsTool；编程类 agent 按路径读图；MCP resource_link", "图多、多数轮次不看像素", "名单只有名字；看图多一轮"],
    ["E. 图片块留在历史", "模型直接看历史里的图", "LangChain 图片块；OpenAI Agents SDK；Vercel AI SDK；MCP image", "图少、轮次短", "每轮占 token，历史一压缩旧图就丢"],
], [1.75, 2.2, 4.3, 1.9, 2.4], size=10.5, row_h=0.72)
note(s, Inches(0.4), Inches(5.75), Inches(12.55), Inches(1.15),
     "我们的方案\n"
     "= C 做成会话级（编号由 Runtime 统一发、永不回收、可按批次）+ D（瘦视图当名单，vision.load 按需看）+ 补一个按内容挑的 vision.select。\n"
     "语音场景没有 A，所以用编号顶替点选。", size=12)

# ---------- 6 模型厂商 ----------
s = new_slide("模型厂商：只管「这张图有个 id」", "简写；id 写在请求结构里，由代码填，模型不读也不写", 6)
card(s, Inches(0.5), Inches(1.1), Inches(6.05), Inches(2.55), "多轮接续", [
    ("OpenAI：", "previous_response_id 接回整条历史（含所有图，存 30 天，照常计费）；或把某次生图的 ig_… 放回请求指定改哪张"),
    ("Gemini：", "图像模型走 chat 会话，每轮回传 thought signature 保持一致"),
    ("Grok：", "模型可编辑对话里已有的任何图，改哪张由模型判断"),
], accent=BLUE, size=11)
card(s, Inches(6.8), Inches(1.1), Inches(6.05), Inches(2.55), "编号建议", [
    ("Anthropic：", "多图时每张前加 Image 1:、Image 2:，后续提问和后面的轮次就能按名字指代"),
    ("Gemini：", "多参考图用 image 1 / image 2、displayName，或图前插文字标签"),
    ("为什么只是建议：", "API 无状态，消息由调用方拼，编号只能交给开发者"),
], accent=PURPLE, size=11)
table(s, Inches(0.5), Inches(3.85), Inches(12.35), [
    ["Files API 能力", "OpenAI", "Anthropic"],
    ["上传后引用", "purpose: vision，图片输入里用 file_id", "image、document、container_upload 三种块"],
    ["下载", "—", "只能下载 skill / 代码执行生成的文件"],
    ["管理 / 过期 / 容量", "列表、查询、删除", "列表、删除；可设 1 小时～90 天过期；单文件 500 MB，每组织 1 TB"],
    ["隔离", "—", "按工作区；不要接受终端用户传来的 file_id，用户和文件的对应由应用维护"],
], [2.2, 3.6, 6.55], size=10.5, row_h=0.46)
note(s, Inches(0.5), Inches(6.25), Inches(12.35), Inches(0.7),
     "Files API 解决「同一份字节不重复上传」，不管「这个会话里有哪些图、第几张是哪张」。清晰度参数（OpenAI detail、Gemini resolution）只决定看多细。", size=11.5)

# ---------- 7 ADK 结构 ----------
s = new_slide("Google ADK：架构上最接近我们", "开源 agent 开发框架；图片相关的是 ArtifactService 和 LoadArtifactsTool", 7)
card(s, Inches(0.5), Inches(1.1), Inches(5.9), Inches(2.7), "ArtifactService：会话旁边的文件库", [
    "会话状态只放小的键值，图片、PDF、音频放 artifact",
    "用文件名标识，默认属于当前会话；user: 前缀则跨会话",
    ("save_artifact：", "存字节和类型，返回版本号，同名再存生成新版本"),
    ("load_artifact：", "把内容取回给调用它的代码"),
    "两者只是程序存取，不让模型看到任何东西",
], accent=BLUE, size=11)
code(s, Inches(6.65), Inches(1.1), Inches(6.2), Inches(2.7), """You have a list of artifacts:
  ["sunset.png", "beach.png", "user:selfie.png"]

  When the user asks questions about any of the
  artifacts, you should call the `load_artifacts`
  function ... Always call load_artifacts before
  answering ... Do not depend on prior answers
  about the artifacts.""", size=10, title="LoadArtifactsTool 每次请求追加的名单（源码原文）")
table(s, Inches(0.5), Inches(4.05), Inches(12.35), [
    ["ADK", "我们", "差别"],
    ["每次请求现加名单，不进历史", "每轮瘦视图，不进历史", "名单只有文件名；瘦视图有编号、来源、描述，搜索按批"],
    ["名字由调用方起，可能重名", "编号由 Runtime 统一发，永不回收", "我们的编号短、不重复，历史里的 #n 一直有效"],
    ["模型填文件名", "模型填编号或 ${vision...} 引用", "我们支持 search[-2:]、image[13:24] 整批和范围"],
    ["load_artifacts 只附下一次请求", "vision.load 只附下一次请求", "一致，同样多一轮"],
    ["不管地址转换", "调用前按工具格式上传、下载、签名", "我们补的"],
], [3.6, 4.0, 4.75], size=10.5, row_h=0.44)

# ---------- 8 ADK 流程 ----------
s = new_slide("ADK 看图流程：一次提问，两次调模型", "「第 N 次请求」指 ADK 调一次模型，不是用户说一句话", 8)
steps = [
    ("第 1 次调模型", "请求里只有名单和用户问话「哪张最亮？」。模型没看到图，输出工具调用 load_artifacts([\"sunset.png\",\"beach.png\"])。", BLUE, BLUE_BG),
    ("工具执行", "工具不取图，只返回一句：artifact contents temporarily inserted and removed. to access these artifacts, call load_artifacts tool again. 调用和结果写进历史。", PURPLE, PURPLE_BG),
    ("第 2 次调模型", "ADK 发现最新一条是 load_artifacts 的结果，临时追加「Artifact sunset.png is: + 图片」。模型看着图回答「sunset.png 更亮」。图片不写进历史。", TEAL_D, SOFT),
    ("用户下一句", "「那把它发给妈妈」。最新一条是用户新话，ADK 不再附图。模型靠历史里自己那句文字回答接上；要再看图就再调一次。", AMBER, AMBER_BG),
]
for i, (t, d, fg, bgc) in enumerate(steps):
    top = Inches(1.1 + i * 1.22)
    rect(s, Inches(0.5), top, Inches(8.4), Inches(1.08), WHITE, fg, 1.25)
    pill(s, Inches(0.66), top + Inches(0.12), Inches(1.7), Inches(0.36), t, fg, bgc, 11)
    tf = tbox(s, Inches(2.5), top + Inches(0.08), Inches(6.3), Inches(0.95))
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    run(tf.paragraphs[0], d, 11, False, SLATE)
card(s, Inches(9.1), Inches(1.1), Inches(3.75), Inches(4.74), "我们 vision.load 同一节奏", [
    "第 1 次：模型看到瘦视图里的编号",
    "模型调 vision.load({numbers:[13,14]})，历史只留「已加载 #13、#14」",
    "第 2 次：runtime 临时附上两张图，每张标编号",
    "再往后没有图了",
    ("差别：", "模型回答「#13 更亮」，下一句「发给妈妈」稳定落到 #13；ADK 靠文件名，名字好坏决定能否接上"),
], accent=GREEN, size=11)

# ---------- 9 LangChain / MCP ----------
s = new_slide("LangChain 与 MCP：给模型看什么，由工具作者决定", "同一次搜图返回 3 张", 9)
code(s, Inches(0.5), Inches(1.1), Inches(6.05), Inches(2.35), """ToolMessage(
  tool_call_id="call_1",
  content="找到 3 张：1. 海边日落  2. 沙滩阴天
           3. 戴墨镜自拍",
  artifact={"photos": [{"path": "file://media/Photo/10082"},
                       ...]},
)""", size=10, title="LangChain：content 进模型，artifact 只给代码")
card(s, Inches(0.5), Inches(3.6), Inches(6.05), Inches(3.3), "LangChain 要点", [
    "content 可以是文字，也可以放图片块；放了模型就看到像素",
    "artifact 是任意字典，本地路径、公网链接、云对象 id 都能放",
    "「1、2、3」是工具这一次自己写的序号，下一次搜索又从 1 开始",
    ("「第 2 张」怎么对到路径：", "工具可用 ToolRuntime 读之前的 artifact、用 Command 写 state，但对应关系要开发者自己写；不写就常见地把路径放进 content 让模型抄"),
    ("Deep Agents 建议：", "大图存后端、消息里传路径；看图多的活交给子 agent"),
], accent=BLUE, size=10.5)
code(s, Inches(6.8), Inches(1.1), Inches(6.05), Inches(2.35), """{ "type": "resource_link",
  "uri": "file:///media/Photo/10082",
  "name": "海边日落",
  "description": "有太阳",
  "mimeType": "image/jpeg" }""", size=10, title="MCP：不看的图给 resource_link")
card(s, Inches(6.8), Inches(3.6), Inches(6.05), Inches(3.3), "MCP 要点", [
    ("image：", "base64 直接放进结果，给模型马上看"),
    ("resource_link：", "只给 uri、name、description，要用时再 resources/read"),
    ("uri 写法：", "https://、file://、git://，也允许自定义如 photo://album/10082"),
    "规范没规定客户端怎么把链接交给模型，常见做法是原样给，下一步多半由模型抄 uri，越长越容易抄错",
    ("和我们现状像：", "各工具按统一格式返回带地址的结果；这次改造要去掉的正是「模型抄地址」这一步"),
], accent=PURPLE, size=10.5)

# ---------- 10 编程类 agent ----------
s = new_slide("编程类 agent：全给 + 路径当名字", "Cursor、Claude Code、Codex、DeepSeek Harness", 10)
table(s, Inches(0.5), Inches(1.1), Inches(12.35), [
    ["产品", "用户贴的图", "工作区里的图", "图的名字"],
    ["Cursor", "粘贴、拖入的截图随消息发给模型", "读文件工具按路径读（需模型支持看图）", "文件路径；子 agent 看图后只回文字"],
    ["Claude Code", "粘贴、拖入直接附上", "Read 按绝对路径读图，按模型限制缩放", "文件路径；MCP 截图另存会话目录"],
    ["Codex", "附件标成 [Image #N]", "view_image(path) 按路径加载", "附件短编号 + 文件路径"],
    ["DeepSeek Harness", "成为会话持久附件", "read_image(file_path) 读进来也成为附件", "哈希 id + 文件路径"],
], [2.0, 3.3, 4.05, 3.0], size=10.5, row_h=0.52)
note(s, Inches(0.5), Inches(3.95), Inches(12.35), Inches(0.95),
     "共同点\n"
     "用户贴的图直接进消息，工作区里的图按路径读；路径就是图的名字，后面要再用，由模型从对话里抄路径。", size=12)
card(s, Inches(0.5), Inches(5.1), Inches(6.05), Inches(1.8), "和我们相同的", [
    "DeepSeek Harness 历史只存附件引用，不存字节",
    "纯文本模型看到固定的占位文字",
], accent=GREEN, size=11.5)
card(s, Inches(6.8), Inches(5.1), Inches(6.05), Inches(1.8), "和我们不同的", [
    "默认把图全给模型，我们默认不给像素",
    "名字是路径或长哈希，没有批次、序号引用，也不负责地址转换",
], accent=ROSE, size=11.5)

# ---------- 11 DeepSeek Harness ----------
s = new_slide("DeepSeek Harness：这一类里做得最细", "按源码；默认每次请求带上全部保留的图，超预算才降级", 11)
code(s, Inches(0.5), Inches(1.1), Inches(12.35), Inches(1.25), """Image "screenshot.png" (sha256:9f2c1a7b…共 64 位); request preview 1302x1302px.
Normalized copy (read-only; …): "/…/attachments/9f2c….png" … Copy to a writable path ending in .png before editing.""",
     size=10, title="每张图前插的说明（源码原文）")
card(s, Inches(0.5), Inches(2.5), Inches(4.0), Inches(2.75), "存与发", [
    "附件 id 是内容哈希 sha256:<64 位>",
    "历史里存附件引用，不存字节",
    "每次请求尽量走 Files API 的 file_id，省带宽不省视觉 token",
    "每张图拆成「说明文字 + 图片」",
], accent=BLUE, size=11)
card(s, Inches(4.65), Inches(2.5), Inches(4.0), Inches(2.75), "纯文本模型", [
    "每张图换成占位：",
    ("", "[image omitted because this model accepts text only; attachment sha256:9f2c1a7b]"),
    "历史里的引用不变，换回能看图的模型后图又会发出去",
], accent=PURPLE, size=11)
card(s, Inches(8.8), Inches(2.5), Inches(4.05), Inches(2.75), "超预算降级", [
    "默认每次请求最多 600 张、128 MiB",
    "从最老的按台阶成批去掉（20 张 / 64 MiB 一批），保住提示缓存",
    "换成 [image omitted to fit request image limits; … 路径 …]",
    "记成事件，换模型、恢复会话后仍保持",
], accent=AMBER, size=11)
note(s, Inches(0.5), Inches(5.45), Inches(12.35), Inches(1.45),
     "对照与借鉴\n"
     "它解决「截图越积越多，怎么不爆预算、换模型也不断」，思路是先全给、后降级；我们是语音场景，图多、轮次多，默认不给，靠编号指代。\n"
     "可借鉴：按台阶成批降级以保住缓存；在占位文字里写明怎么把图再拿回来。", size=12)

# ---------- 12 最接近的产品 ----------
s = new_slide("哪个最接近我们：按模块拆", "没有哪个产品整体上和我们的思路一样", 12)
table(s, Inches(0.4), Inches(1.1), Inches(12.55), [
    ["我们方案里的一块", "最接近的", "像在哪", "差在哪"],
    ["账本不进模型，每轮给清单，要看再加载", "Google ADK LoadArtifactsTool", "结构几乎一样：名单现加，加载只附一次", "名单只有文件名，没有编号、来源、描述、批次"],
    ["一批结果里按序号挑", "Midjourney U1～U4 / V1～V4", "每次一批 4 张，按序号选，相当于 lastSearch[3]", "序号只在这一批有效，靠点按钮，不能跨批"],
    ["给图贴短编号", "Codex [Image #N]", "用户附件标短编号，双方都能按编号指代", "只管用户附件，工具产出的图不编号"],
    ["历史只存引用，纯文本模型看占位", "DeepSeek Harness", "历史存附件引用，纯文本模型看到固定占位", "默认给全部像素，标识是长哈希加路径"],
    ["主模型不看图，看图交给专门模型", "Deep Agents / Cursor 子 agent", "主 agent 把图交出去，只拿回文字", "通用委派，不是选图工具，不回编号"],
    ["调用前把编号换成工具要的地址", "无通用做法", "OpenAI 由开发者手工把 ig_… 放回请求", "没人在 runtime 里做成通用转换"],
], [3.5, 2.9, 3.35, 2.8], size=10, row_h=0.62)
note(s, Inches(0.4), Inches(5.55), Inches(12.55), Inches(1.35),
     "怎么讲\n"
     "架构上以 ADK 为基线：我们在它之上加了编号、来源和描述、批次引用和调用前地址转换。\n"
     "体验上最接近 Midjourney 的「一批、按序号挑」：我们把点按钮换成说出来，且跨批、跨轮有效。", size=12)

# ---------- 13 逐项对照 ----------
s = new_slide("逐项对照与我们自己定的选择", "字段以 vision-context-design.md 为准", 13)
table(s, Inches(0.5), Inches(1.1), Inches(12.35), [
    ["我们的做法", "业界对应", "差别"],
    ["账本不进模型，每轮给瘦视图", "ADK 名单、LangChain artifact、MCP resource_link", "思路一致；我们带来源和描述，搜索按批折叠"],
    ["编号 #n，模型不抄地址", "Image 1: 建议；Codex [Image #N]；DeepSeek 附件 id；file_id", "我们的编号会话级、永不回收、可按批次"],
    ["vision.load 按需看、不写历史", "ADK load_artifacts；编程类 agent 读图；read_image", "一致"],
    ["vision.select 按内容挑，只回编号", "产品用用户点选", "语音场景补的，业界没有通用选图工具"],
    ["${vision.search[-2:]} 整批、跨批", "无", "语音场景补的"],
    ["调用前上传、下载、签名", "Google Photos 要求先备份；模型 API 只认 file_id / URL", "都只搬即将使用的那几张"],
], [3.6, 5.0, 3.75], size=10.5, row_h=0.46)
table(s, Inches(0.5), Inches(4.5), Inches(12.35), [
    ["我们自己定的", "原因"],
    ["编号会话内永不回收", "历史里写下的 #52 不改，回收会让旧标签指到别的图"],
    ["瘦视图放 developer 消息，历史之后、当前句之前", "Runtime 注入的状态，位置固定，缓存稳定"],
    ["搜索结果每批一个对象，保留最近几批", "「第 x 张」「都要」不需要逐张明细；逐张列每轮约 1k token"],
    ["描述按需生成", "编号、当前选中能指代时不需要描述"],
], [5.2, 7.15], size=10.5, row_h=0.44)

# ---------- 14 来源 ----------
s = new_slide("主要来源", "完整列表见 vision-context-industry-practice.md", 14)
sources = [
    ("评测", ["MMID：dl.acm.org/doi/10.1145/3770855.3817554", "MMRC：aclanthology.org/2025.acl-long.1096"]),
    ("模型厂商", ["OpenAI images-vision / tools-image-generation / conversation-state", "Gemini thought-signatures / image-generation-best-practices", "Anthropic vision / files", "Grok image-generation"]),
    ("Agent 框架", ["ADK Artifacts 与 LoadArtifactsTool 源码", "LangChain tools / ToolRuntime；Deep Agents multimodal", "OpenAI Agents SDK tools；Vercel AI SDK tool calling", "MCP tools 与 resources 规范"]),
    ("产品与编程类 agent", ["Midjourney U / V 按钮 FAQ；ChatGPT 图片编辑；Google Photos", "Cursor changelog 1-7；Claude Code tools-reference", "Codex view_image 源码", "DeepSeek Harness llm-deepseek README 与源码、image-offload、read_image"]),
]
for i, (t, lines) in enumerate(sources):
    col, row = i % 2, i // 2
    card(s, Inches(0.5 + col * 6.3), Inches(1.15 + row * 2.85), Inches(6.05), Inches(2.65), t, lines,
         accent=[BLUE, PURPLE, AMBER, GREEN][i], size=11)

prs.save(OUT)
print(OUT)
