"""图 4 · 小艺视觉相机帧采集与推荐系统 · 端云时序图。

按「整体架构：小艺视觉相机帧采集与推荐系统」原图的编号（0、①～⑤、阶段 1 / 2）画成时序；
右栏是原图右下角的五个关键问题（Q1～Q5），以及与当前 chips 方案的差异（D1～D4）。
"""

import re

from vu_common import CLD, DOUBT, INK, MUTED, NEW, VIS, FancyArrowPatch, FancyBboxPatch, canvas, plt, save, title

W = 240
DIFF = "#D97706"
END_BG, CLD_BAND = "#FFF7ED", "#EFF6FF"

LANES = [
    ("相机小艺", "视觉端 UI", VIS),
    ("帧采集", "定帧 / 稳帧检测", VIS),
    ("端侧情景感知", "含 ② 端侧理解", VIS),
    ("分发端侧", "推荐", VIS),
    ("MPS 存储", "OBS / SFS", "#64748B"),
    ("云侧情景感知", "③ 云侧理解", CLD),
    ("理解分析", "VLM 8B", CLD),
    ("推荐系统（云）", "技能 / 话题 chips", CLD),
    ("搜索知识", "百科 · 图检索", CLD),
    ("VLM 27B", "复杂理解 / 话题", CLD),
]
X0, DX = 11.0, 18.4
LX = [X0 + i * DX for i in range(len(LANES))]
RIGHT = LX[-1] + 9.5


def tw(text, fs):
    return sum((0.56 if ord(c) < 128 else 1.0) * fs / 7.2 for c in text)


def wrap(text, fs, width):
    out = []
    for para in text.split("\n"):
        tokens = re.findall(r"[A-Za-z0-9_.\-/]+|.", para)
        line = ""
        for tok in tokens:
            if line and tw(line + tok, fs) > width and tok not in "，。、；：）」":
                out.append(line.rstrip())
                line = tok.lstrip()
            else:
                line += tok
        out.append(line)
    return out


# ---------- 时序条目 ----------
# ("msg", src, dst, label, kind, tags)   kind: req / ret
# ("self", lane, label, tags)
# ("phase", label, color)
# ("frag", "open"/"else"/"close", name, guard, lane_from, lane_to)
SEQ = [
    ("phase", "进入相机小艺 · 定帧", VIS),
    ("msg", 0, 1, "0  进入相机小艺，起预览、开始推荐", "req", ()),
    ("self", 1, "定帧 / 预览稳定性检测", ("Q1",)),
    ("phase", "阶段 1 · 端云协同推荐（不带图），与上图并行", VIS),
    ("frag", "open", "par", "上图", 0, 7),
    ("msg", 1, 4, "0  采集图片 → 云：RTT 通道上传", "req", ("Q1",)),
    ("msg", 4, 1, "存储 id（fileId）", "ret", ()),
    ("frag", "else", "", "阶段 1：不带图", 0, 7),
    ("msg", 1, 2, "①  上报采集结果：端 / 云图握手标识", "req", ("Q1",)),
    ("self", 2, "②  端侧理解（可选）：分类 / 实体提取 / 主体坐标\n"
                "NLU · ViKi 86M · VLM 1B/3B · bert · CNN · OCR · YOLO", ("Q5",)),
    ("msg", 2, 3, "④  感知上报：理解结果", "req", ()),
    ("msg", 3, 7, "阶段 1 推荐请求：分类 + 主体坐标（不带图）", "req", ()),
    ("self", 7, "主要特征 / 规则匹配", ()),
    ("msg", 7, 3, "技能 chips", "ret", ("D3",)),
    ("msg", 3, 0, "第一批 chips 上屏", "req", ("Q4",)),
    ("frag", "close", "", "", 0, 7),
    ("phase", "阶段 2 · 端云协同推荐（带图标识）", CLD),
    ("msg", 1, 2, "上图完成：握手标识 ↔ fileId", "req", ()),
    ("frag", "open", "opt", "云侧理解（可选）", 2, 6),
    ("msg", 2, 5, "③  云侧理解请求：握手标识 + fileId", "req", ()),
    ("msg", 5, 4, "读取图片（按 fileId）", "req", ("Q2",)),
    ("msg", 4, 5, "图片", "ret", ()),
    ("msg", 5, 6, "分类 / 实体信息提取", "req", ()),
    ("msg", 6, 5, "分类 + 实体 + 置信度", "ret", ()),
    ("msg", 5, 2, "返回上传结果 + 感知理解结果", "ret", ("D4",)),
    ("frag", "close", "", "", 2, 6),
    ("msg", 2, 3, "⑤  感知上报：上传图结果（fileId）+ 理解结果", "req", ()),
    ("msg", 3, 7, "阶段 2 推荐请求：带图标识（fileId）", "req", ("D4",)),
    ("frag", "open", "opt", "百科", 7, 8),
    ("msg", 7, 8, "图检索（依据分类）", "req", ("Q3",)),
    ("msg", 8, 7, "百科知识", "ret", ("D1",)),
    ("frag", "close", "", "", 7, 8),
    ("frag", "open", "opt", "话题", 7, 9),
    ("msg", 7, 9, "复杂理解 / 话题生成（生活话题等）", "req", ("D2",)),
    ("msg", 9, 7, "话题", "ret", ()),
    ("frag", "close", "", "", 7, 9),
    ("self", 7, "阶段 2：更贴业务的模型理解，组装 chips", ()),
    ("msg", 7, 3, "技能 chips + 话题 chips（含百科）", "ret", ("D3",)),
    ("msg", 3, 0, "第二批 chips 上屏 / 补全", "req", ("Q4",)),
]

FS = 7.6
FS2 = 9.6
LH2 = 2.75
ROW = 5.0
SELF_ROW = 6.4


def item_height(it):
    k = it[0]
    if k == "msg":
        return ROW
    if k == "self":
        return SELF_ROW + 2.3 * it[2].count("\n")
    if k == "phase":
        return 5.2
    if k == "frag":
        return {"open": 4.2, "else": 4.2, "close": 1.8}[it[1]]
    return 0


HEAD_TOP = 9.0
HEAD_H = 7.4
BODY = sum(item_height(it) for it in SEQ)
LEG_H = 8.0
H = HEAD_TOP + 2.6 + HEAD_H + 2.0 + BODY + 2.0 + LEG_H + 2.0


def tag(ax, x, y, t):
    c = DOUBT if t.startswith("Q") else (NEW if t.startswith("C") else DIFF)
    w = tw(t, 7.0) + 1.4
    ax.add_patch(FancyBboxPatch((x, y - 1.15), w, 2.3, boxstyle="round,pad=0,rounding_size=0.8", fc=c, ec="none",
                                zorder=8))
    ax.text(x + w / 2, y, t, fontsize=7.0, color="white", ha="center", va="center", weight="bold", zorder=9)
    return w


def right_edge(ax, t):
    r = ax.figure.canvas.get_renderer()
    bb = t.get_window_extent(renderer=r)
    return ax.transData.inverted().transform((bb.x1, bb.y1))[0]


def side_color(lane):
    return VIS if lane <= 3 else CLD


def draw():
    fig, ax = canvas(W, H)
    title(ax, H, "图 4 · 小艺视觉相机帧采集与推荐系统 · 端云时序",
          "按原架构图的编号（0、①～⑤、阶段 1 / 2）展开；Q 为原图右下角的关键问题，C / D 为与当前 chips 方案一致 / 有差异之处")

    top = H - HEAD_TOP
    bottom = 2.0 + LEG_H + 2.0
    # 端 / 云 底色
    end_l, end_r = LX[0] - 9.0, (LX[3] + LX[4]) / 2
    ax.add_patch(FancyBboxPatch((end_l, bottom - 0.5), end_r - end_l - 0.4, top - bottom + 0.5,
                                boxstyle="round,pad=0,rounding_size=0.8", fc=END_BG, ec=VIS, lw=1.0, zorder=0))
    ax.add_patch(FancyBboxPatch((end_r + 0.4, bottom - 0.5), RIGHT - end_r - 0.4, top - bottom + 0.5,
                                boxstyle="round,pad=0,rounding_size=0.8", fc=CLD_BAND, ec=CLD, lw=1.0,
                                ls=(0, (5, 3)), zorder=0))
    ax.text(end_l + 1.0, top - 1.3, "端侧", fontsize=8.5, color=VIS, weight="bold", va="center", zorder=1)
    ax.text(end_r + 1.4, top - 1.3, "云侧", fontsize=8.5, color=CLD, weight="bold", va="center", zorder=1)

    hy = top - 2.6 - HEAD_H
    for x, (name, sub, c) in zip(LX, LANES):
        ax.add_patch(FancyBboxPatch((x - 8.2, hy), 16.4, HEAD_H - 0.6, boxstyle="round,pad=0,rounding_size=0.6",
                                    fc="white", ec=c, lw=1.5, zorder=3))
        ax.text(x, hy + HEAD_H - 2.4, name, fontsize=8.8, color=INK, weight="bold", ha="center", va="center",
                zorder=4)
        ax.text(x, hy + 1.9, sub, fontsize=7.0, color=MUTED, ha="center", va="center", zorder=4)
        ax.plot([x, x], [bottom + 0.5, hy], color="#94A3B8", lw=0.9, ls=(0, (3, 2.5)), zorder=1)

    y = hy - 2.0
    frags = []
    for it in SEQ:
        h = item_height(it)
        k = it[0]
        if k == "phase":
            _, label, c = it
            yy = y - 2.4
            ax.plot([end_l + 0.6, RIGHT - 0.6], [yy, yy], color=c, lw=0.9, ls=(0, (1, 1.5)), zorder=2)
            w = tw(label, 8.0) + 2.0
            ax.add_patch(FancyBboxPatch((end_l + 1.0, yy - 1.35), w, 2.7, boxstyle="round,pad=0,rounding_size=1.0",
                                        fc=c, ec="none", zorder=6))
            ax.text(end_l + 1.0 + w / 2, yy, label, fontsize=8.0, color="white", weight="bold", ha="center",
                    va="center", zorder=7)
        elif k == "msg":
            _, a, b, label, kind, tags = it
            yy = y - h + 1.0
            c = side_color(a)
            ls = "-" if kind == "req" else (0, (4, 2.5))
            ax.add_patch(FancyArrowPatch((LX[a], yy), (LX[b], yy), arrowstyle="-|>", mutation_scale=9, color=c,
                                         lw=1.2, ls=ls, shrinkA=0, shrinkB=0, zorder=4))
            lx = min(LX[a], LX[b]) + 1.2
            t_ = ax.text(lx, yy + 1.6, label, fontsize=FS, color=INK, va="center", zorder=7,
                         bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.9))
            tx = right_edge(ax, t_) + 1.0
            for t in tags:
                tx += tag(ax, tx, yy + 1.6, t) + 0.5
        elif k == "self":
            _, ln, label, tags = it
            x = LX[ln]
            y1 = y - 1.2
            y2 = y - h + 1.0
            c = side_color(ln)
            ax.plot([x, x + 3.2, x + 3.2], [y1, y1, y2], color=c, lw=1.2, zorder=4)
            ax.add_patch(FancyArrowPatch((x + 3.2, y2), (x, y2), arrowstyle="-|>", mutation_scale=9, color=c,
                                         lw=1.2, shrinkA=0, shrinkB=0, zorder=4))
            t_ = ax.text(x + 4.2, (y1 + y2) / 2, label, fontsize=FS, color=INK, va="center", linespacing=1.35,
                         zorder=7, bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.9))
            tx = right_edge(ax, t_) + 1.0
            for t in tags:
                tx += tag(ax, tx, (y1 + y2) / 2, t) + 0.5
        elif k == "frag":
            _, phase, name, guard, fa, fb = it
            xl, xr = LX[fa] - 6.0, LX[fb] + 6.0
            if phase == "open":
                frags.append([xl, xr, y - 0.6, name, guard, []])
            elif phase == "else":
                frags[-1][5].append((y - 0.6, guard))
            else:
                xl, xr, ytop, name, guard0, elses = frags.pop()
                ybot = y - 0.6
                ax.add_patch(plt.Rectangle((xl, ybot), xr - xl, ytop - ybot, fc="none", ec="#475569", lw=0.9,
                                           zorder=3))
                tab_w = tw(name, 7.4) + 2.4
                ax.add_patch(plt.Polygon([(xl, ytop), (xl + tab_w, ytop), (xl + tab_w, ytop - 1.4),
                                          (xl + tab_w - 0.9, ytop - 2.3), (xl, ytop - 2.3)],
                                         closed=True, fc="#E2E8F0", ec="#475569", lw=0.9, zorder=5))
                ax.text(xl + 1.0, ytop - 1.15, name, fontsize=7.4, color=INK, weight="bold", va="center", zorder=6)
                ax.text(xl + tab_w + 1.0, ytop - 1.15, f"[{guard0}]", fontsize=7.2, color=MUTED, va="center",
                        zorder=6)
                for ey, eg in elses:
                    ax.plot([xl, xr], [ey, ey], color="#475569", lw=0.9, ls=(0, (4, 2.5)), zorder=3)
                    ax.text(xl + 1.0, ey - 1.15, f"[{eg}]", fontsize=7.2, color=MUTED, va="center", zorder=6)
        y -= h

    draw_side(ax, RIGHT + 1.5, H - HEAD_TOP, W - 1.0 - (RIGHT + 1.5), top - bottom + 0.5)
    draw_legend(ax, end_l, 2.0, RIGHT - end_l, LEG_H)
    save(fig, "fig4_capture_recommend_sequence.png")


QS = [
    ("Q1", "上报时机", "上报给情景感知的时机：等 RTT 上传成功，还是携带唯一标识并行通知？端侧存储路径、云侧存储 id？"
                   "预览态下的稳帧频率？上图时延多少？",
     "带唯一标识并行通知，target id + 时间戳作幂等键；云侧按标识等图，短超时放弃。"
     "稳帧 200–300ms、同一目标持续 300–500ms 才报，每个 target id 只报一次。"),
    ("Q2", "云侧取图", "通过 MPS 服务检索，还是直接从存储介质拿？涉及云侧各服务（含百科）之间的通信。",
     "各服务统一凭 fileId 经 MPS 取图，鉴权和生命周期一处管，不直连 OBS / SFS（待云侧确认）。"),
    ("Q3", "百科需求给搜索", "场景 / 指标 / 时延 / 并发。",
     "搜索只回实体 ID、置信度、上位类，不回原文；名字和简介按实体 ID 取实体卡片库。"),
    ("Q4", "分批还是一次展示", "端侧体验：分批次展示，还是一次展示完毕？",
     "分批。阶段 1 先出技能 chips；百科 / 话题 chips 到了按 target id 补到对应物体，同一目标只补一次。"),
    ("Q5", "端侧级联识别", "受相机下 DDR / 内存 / 电流功耗，以及相机小艺需要端侧识别的核心场景约束。",
     "端侧常开只做 YOLO 粗类 + 框 + target id；1B / 3B、OCR 按场景开关。"),
]
CS = [
    ("C1", "端侧轻量模型 + 云侧重模型的分工，情景感知 / 分发 / 27B 的分层，与图 1 目标版一致。"),
    ("C2", "阶段 1 不带图、按特征 / 规则匹配，对应现网 serviceRecommend 固定词表和端侧 chipsMlp。"),
    ("C3", "上图拿存储 id、云侧凭 id 取图，与图 2 妥协版的 OBS fileId 一致，不依赖云侧按时间戳取帧。"),
    ("C4", "端侧理解、云侧理解都可选、按场景配置，与「端上粗类 + 框，云上认实体」一致。"),
]
DS = [
    ("D1", "百科文字来自「图检索 + 模型生成」，没有实体 ID 和卡片库；chip、卡片、对话可能各说各的（灵光的问题）。"
           "→ 搜索只认实体，文字取卡片库。"),
    ("D2", "27B 约 1.5s，对不上 300–500ms 的触发节奏。→ 27B 只出话题 chips 和点开后的对话，不挡百科 chip。"),
    ("D3", "返回的 chips 没带 target id 和主体框，chip 无法贴物体、无法按目标去重。→ 推荐结果回带 target id。"),
    ("D4", "③ 的结果先回端，再由端发阶段 2 请求，多一次端云往返。→ 云侧理解完成后可在云内直接串到推荐系统。"),
]


def draw_side(ax, x, ytop, w, h):
    ax.add_patch(FancyBboxPatch((x, ytop - h), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc="white",
                                ec="#CBD5E1", lw=1.0, zorder=0))
    ax.text(x + 1.2, ytop - 1.6, "关键问题（原图右下角）与建议", fontsize=11, color=INK, weight="bold", va="center")
    y = ytop - 4.4
    tw_ = w - 6.6
    for code, head, q, sug in QS:
        tag(ax, x + 1.2, y, code)
        ax.text(x + 5.6, y, head, fontsize=10.2, color=INK, weight="bold", va="center")
        y -= 3.2
        for ln in wrap(q, FS2, tw_):
            ax.text(x + 5.6, y, ln, fontsize=FS2, color=MUTED, va="center")
            y -= LH2
        y -= 0.3
        lines = wrap(sug, FS2, tw_ - 5.4)
        ax.text(x + 5.6, y, "建议", fontsize=FS2, color=NEW, weight="bold", va="center")
        for ln in lines:
            ax.text(x + 10.8, y, ln, fontsize=FS2, color=INK, va="center")
            y -= LH2
        y -= 1.8
    for head, items in (("与当前 chips 方案一致的部分", CS), ("与当前 chips 方案的差异", DS)):
        y -= 0.4
        ax.plot([x + 1.2, x + w - 1.2], [y + 1.2, y + 1.2], color="#E2E8F0", lw=1.0)
        ax.text(x + 1.2, y - 0.6, head, fontsize=11, color=INK, weight="bold", va="center")
        y -= 3.6
        for code, txt in items:
            tag(ax, x + 1.2, y, code)
            for ln in wrap(txt, FS2, tw_):
                ax.text(x + 5.6, y, ln, fontsize=FS2, color=INK, va="center")
                y -= LH2
            y -= 1.1
    return y


def draw_legend(ax, x, y, w, h):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc="white", ec="#CBD5E1",
                                lw=1.0, zorder=3))
    ax.text(x + 1.2, y + h / 2, "图例", fontsize=8.5, color=INK, weight="bold", va="center", zorder=4)
    cx = x + 8.0
    cy = y + h / 2
    items = [
        ("arrow", VIS, "-", "端侧发起"),
        ("arrow", CLD, "-", "云侧发起"),
        ("arrow", "#64748B", (0, (4, 2.5)), "返回"),
        ("frag", None, None, "par 并行 / opt 可选"),
        ("tag", "Q1", None, "原图关键问题"),
        ("tag", "C1", None, "与当前方案一致"),
        ("tag", "D1", None, "与当前方案的差异"),
    ]
    for kind, a, b, label in items:
        if kind == "arrow":
            ax.add_patch(FancyArrowPatch((cx, cy), (cx + 6, cy), arrowstyle="-|>", mutation_scale=9, color=a,
                                         lw=1.2, ls=b, shrinkA=0, shrinkB=0, zorder=4))
            cx += 7.0
        elif kind == "frag":
            ax.add_patch(plt.Rectangle((cx, cy - 1.2), 6, 2.4, fc="none", ec="#475569", lw=0.9, zorder=4))
            cx += 7.0
        else:
            cx += tag(ax, cx, cy, a) + 1.0
        ax.text(cx, cy, label, fontsize=7.0, color=INK, va="center", zorder=4)
        cx += tw(label, 7.0) + 5.0


if __name__ == "__main__":
    draw()
