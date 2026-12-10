"""图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）。

走小艺看世界视频流链路：仅视频流，不开全双工、不涉及语音。端上报「端时间戳 + 场景标识」，
DM 按时间戳从 MPS 取图送大搜图片搜索，文字结果再送 8B 出百科结果。不经过推荐系统（云）。
"""

from seqdiag import FS2, LH2, render, section, side_box, tagged_lines
from vu_common import CLD, INK, MUTED, VIS

LANES = [
    ("小艺视觉端", "定帧 / 目标触发", VIS, True),
    ("MPS", "视频流接入 / 帧缓存", "#64748B", True),
    ("DM", "场景：小艺视觉升级", CLD),
    ("大搜", "图片搜索", CLD),
    ("8B 模型", "出百科结果", CLD, True),
]

SEQ = [
    ("phase", "进入小艺视觉 · 视频流上行", VIS),
    ("frag", "open", "loop", "预览期间持续", 0, 1),
    ("msg", 0, 1, "看世界视频流链路：仅视频流（不开全双工、无语音）", "req", ()),
    ("self", 1, "按帧时间戳缓存最近几秒", ("Q1",)),
    ("frag", "close", "", "", 0, 1),
    ("phase", "百科识别", CLD),
    ("self", 0, "稳定帧 + 目标持续，每个目标只报一次", ()),
    ("msg", 0, 2, "上报：端时间戳 + 场景标识（小艺视觉升级）", "req", ("Q2",)),
    ("msg", 2, 1, "按端时间戳取对应帧", "req", ("Q1",)),
    ("msg", 1, 2, "图片", "ret", ()),
    ("msg", 2, 3, "图片搜索", "req", ()),
    ("msg", 3, 2, "文字结果", "ret", ()),
    ("msg", 2, 4, "文字结果 → 生成百科", "req", ("Q3",)),
    ("msg", 4, 2, "百科结果", "ret", ()),
    ("msg", 2, 0, "百科结果下发", "ret", ("Q4",)),
    ("self", 0, "chip / 百科卡片上屏", ()),
]

QS = [
    ("Q1", "端时间戳和 MPS 帧时间戳是否同一时基；按「最近帧 + 容差」取，帧没到时短超时放弃。"),
    ("Q2", "上报是否带主体框和 target id：带框才能裁出主体送大搜、chip 才能贴物体；target id 用于去重。"),
    ("Q3", "8B 只吃大搜文字，还是文字 + 图片；8B 改写三方文字后上屏要过法务（此前结论是三方原文不上屏）。"),
    ("Q4", "结果走看世界下行，还是另走通道；下发是否带实体 ID，供卡片和后续对话复用。"),
]
REL = [
    ("共用", "小艺视觉端、MPS、8B 模型三个模块，和图 4 推荐链路相同。"),
    ("分开", "不经过情景感知、分发端侧、推荐系统（云）、搜索知识、27B，所以和图 4 分开画。"),
    ("汇合", "推荐 chips 和百科 chip 在端上汇合：同一目标两边都有结果时，按 target id 合并展示。"),
]


def draw_side(ax, x, ytop, w, h):
    side_box(ax, x, ytop, w, h)
    ax.text(x + 1.2, ytop - 1.6, "待确认", fontsize=11, color=INK, weight="bold", va="center")
    y = tagged_lines(ax, x + 1.2, ytop - 4.6, w - 2.4, QS)
    y = section(ax, x + 1.2, y - 0.4, w - 2.4, "和图 4 推荐链路的关系")
    y = tagged_lines(ax, x + 1.2, y, w - 2.4, REL)
    ax.text(x + 1.2, y - 0.6, "样图，模块名和步骤待对齐后再调整。", fontsize=FS2 - 1, color=MUTED, va="center")
    return y - LH2


def draw():
    render(W=186, lanes=LANES, seq=SEQ, n_end=1, name="fig5_encyclopedia_search_sequence.png",
           heading="图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）",
           sub="走小艺看世界视频流链路，不经过推荐系统（云）；Q 为待确认点，绿色「共用」为与图 4 推荐链路共用的模块",
           side=draw_side, x0=13.0, dx=26.0, head_w=20.0,
           legend_items=[("frag", None, None, "loop 循环"), ("tag", "Q1", None, "待确认"),
                         ("tag", "共用", None, "与图 4 共用")])


if __name__ == "__main__":
    draw()
