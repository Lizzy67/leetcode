"""图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）。

端侧 HiAI 小模型（YOLO + 主体检测）做粗分类：二维码、身份证、表格端上直出 chip，二维码先调 ScanKit 识别；
targetId 交给 AREngine 跟踪并去重。百科类走小艺看世界视频流链路（仅视频流，不开全双工、不涉及语音）：
端上报「端时间戳 + 场景标识 + 主体框 + targetId」，DM 按时间戳从 MPS 取帧送大搜图片搜索，文字结果送 8B 出百科结果。
不经过推荐系统（云）。
"""

from seqdiag import FS2, LH2, render, section, side_box, tagged_lines
from vu_common import CLD, INK, MUTED, VIS

HIAI = "#C2410C"

LANES = [
    ("小艺视觉端", "定帧 / 目标触发 / 上屏", VIS, True),
    ("HiAI 小模型", "YOLO · 主体检测", HIAI),
    ("ScanKit", "二维码识别", HIAI),
    ("AREngine", "跟踪 · targetId 去重", HIAI),
    ("MPS", "视频流接入 / 帧缓存", "#64748B", True),
    ("DM", "场景：小艺视觉升级", CLD),
    ("大搜", "图片搜索", CLD),
    ("8B 模型", "出百科结果", CLD, True),
]

SEQ = [
    ("phase", "进入小艺视觉 · 视频流上行", VIS),
    ("frag", "open", "loop", "预览期间持续", 0, 4),
    ("msg", 0, 4, "看世界视频流链路（RTI 编码上云）：仅视频流，不开全双工、无语音", "req", ()),
    ("self", 4, "按帧时间戳缓存最近几秒\n帧时间戳 = RTI 编码上云时的端时间戳", ("已定",)),
    ("frag", "close", "", "", 0, 4),
    ("phase", "端侧检测与跟踪", HIAI),
    ("msg", 0, 1, "预览帧", "req", ()),
    ("self", 1, "YOLO + 主体检测", ()),
    ("msg", 1, 0, "粗分类 + 主体框", "ret", ()),
    ("msg", 0, 3, "起跟踪：targetId + 主体框", "req", ("Q3",)),
    ("msg", 3, 0, "跟踪框；同一 targetId 已处理则去重", "ret", ()),
    ("frag", "open", "alt", "二维码", 0, 7),
    ("msg", 0, 2, "二维码区域", "req", ()),
    ("msg", 2, 0, "二维码识别结果", "ret", ()),
    ("self", 0, "弹二维码 chip（端上直出）", ()),
    ("frag", "else", "", "身份证 / 表格", 0, 7),
    ("self", 0, "端推荐直出 chip", ()),
    ("frag", "else", "", "百科类：动植物 / 建筑等", 0, 7),
    ("self", 0, "稳定帧 + 目标持续，每个 targetId 只报一次", ()),
    ("msg", 0, 5, "上报：端时间戳 + 场景标识（小艺视觉升级）+ 主体框 + targetId", "req", ("已定",)),
    ("msg", 5, 4, "按端时间戳取对应帧（容差联调时定）", "req", ()),
    ("msg", 4, 5, "图片", "ret", ()),
    ("msg", 5, 6, "图片搜索（图片 + 主体框）", "req", ()),
    ("msg", 6, 5, "文字结果", "ret", ()),
    ("msg", 5, 7, "文字结果 → 生成百科", "req", ("Q1",)),
    ("msg", 7, 5, "百科结果", "ret", ()),
    ("msg", 5, 0, "百科结果下发（带 targetId）", "ret", ("Q2",)),
    ("frag", "close", "", "", 0, 7),
    ("phase", "chip 上屏", VIS),
    ("msg", 0, 3, "按 targetId 取当前跟踪框", "req", ()),
    ("msg", 3, 0, "跟踪框", "ret", ()),
    ("self", 0, "chip 贴物体上屏；targetId 丢失则丢弃结果", ()),
]

DONE = [
    ("已定", "MPS 帧时间戳就是 RTI 编码上云时的端时间戳，和视觉端上报的时间戳相近；取帧容差联调时再调。"),
    ("已定", "上报带主体框和 targetId；targetId 同时交给 AREngine 跟踪，按 targetId 去重。"),
    ("已定", "HiAI 粗分类后，二维码、身份证、表格端上直出；二维码先调 ScanKit 识别，再弹二维码 chip。"),
]
QS = [
    ("Q1", "8B 只吃大搜文字，还是文字 + 图片；8B 改写三方文字后上屏要过法务（此前结论是三方原文不上屏）。"),
    ("Q2", "结果走看世界下行，还是另走通道；下发是否带实体 ID，供卡片和后续对话复用。"),
    ("Q3", "targetId 由谁分配：HiAI 检测结果、视觉端，还是 AREngine 起跟踪时；目标丢失后重新出现是否换新 id。"),
]
REL = [
    ("共用", "小艺视觉端、MPS、8B 模型，和图 4 推荐链路相同。"),
    ("分开", "不经过情景感知、分发端侧、推荐系统（云）、搜索知识、27B，所以和图 4 分开画。"),
    ("建议", "HiAI 检测和 AREngine 跟踪两条链路共用一套，同一物体只有一个 targetId，推荐 chips 和百科 chip 按 targetId 合并展示。"),
]


def draw_side(ax, x, ytop, w, h):
    side_box(ax, x, ytop, w, h)
    ax.text(x + 1.2, ytop - 1.6, "已定", fontsize=11, color=INK, weight="bold", va="center")
    y = tagged_lines(ax, x + 1.2, ytop - 4.6, w - 2.4, DONE)
    y = section(ax, x + 1.2, y - 0.4, w - 2.4, "待确认")
    y = tagged_lines(ax, x + 1.2, y, w - 2.4, QS)
    y = section(ax, x + 1.2, y - 0.4, w - 2.4, "和图 4 推荐链路的关系")
    y = tagged_lines(ax, x + 1.2, y, w - 2.4, REL)
    ax.text(x + 1.2, y - 0.6, "样图，模块名和步骤待对齐后再调整。", fontsize=FS2 - 1, color=MUTED, va="center")
    return y - LH2


def draw():
    render(W=212, lanes=LANES, seq=SEQ, n_end=4, name="fig5_encyclopedia_search_sequence.png",
           heading="图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）",
           sub="端侧 HiAI 粗分类 + AREngine 跟踪；百科类走小艺看世界视频流链路，不经过推荐系统（云）。绿色「共用」为与图 4 共用的模块",
           side=draw_side, x0=12.0, dx=20.0, head_w=18.0,
           legend_items=[("frag", None, None, "loop 循环 / alt 分支"), ("tag", "Q1", None, "待确认"),
                         ("tag", "已定", None, "已确认"), ("tag", "共用", None, "与图 4 共用")])


if __name__ == "__main__":
    draw()
