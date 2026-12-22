"""图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）。

视觉端调 HiAI 新主体检测（YOLO + 主体检测）做粗分类：二维码、身份证、表格端上直出 chip，二维码先调 ScanKit 识别；
targetId 交给 AREngine 跟踪并去重。百科类走小艺看世界视频流链路（仅视频流，不开全双工、不涉及语音）：
端上报「端时间戳 + 场景标识 + 主体框 + targetId」，DM 按时间戳从 MPS 取帧送大搜图片搜索，文字结果送 8B 出百科结果，DM 对图片和生成结果各调一次风控，通过后经看世界下行下发。
不经过推荐系统（云）。
"""

from seqdiag import FS2, LH2, render, section, side_box, tagged_lines
from vu_common import CLD, INK, MUTED, VIS

HIAI = "#C2410C"

LANES = [
    ("小艺视觉端", "含帧采集 · 上屏", VIS, True),
    ("HiAI", "新主体检测", HIAI, True),
    ("ScanKit", "二维码识别", HIAI, True),
    ("AREngine", "跟踪 · targetId 去重", HIAI, True),
    ("MPS", "视频流接入 / 帧缓存", "#64748B", True),
    ("DM", "场景：小艺视觉升级", CLD),
    ("大搜", "图片搜索", CLD),
    ("8B 模型", "出百科结果", CLD, True),
    ("风控", "内容安全审核", "#B91C1C"),
]

SEQ = [
    ("phase", "进入小艺视觉 · 视频流上行", VIS),
    ("frag", "open", "loop", "预览期间持续", 0, 4),
    ("msg", 0, 4, "看世界视频流链路（RTI 编码上云）：仅视频流，不开全双工、无语音", "req", ()),
    ("self", 4, "按帧时间戳缓存最近几秒\n帧时间戳 = RTI 编码上云时的端时间戳", ("已定",)),
    ("frag", "close", "", "", 0, 4),
    ("phase", "端侧检测与跟踪", HIAI),
    ("msg", 0, 1, "预览帧", "req", ()),
    ("self", 1, "新主体检测：YOLO + 主体检测", ()),
    ("msg", 1, 0, "粗分类 + 主体框", "ret", ()),
    ("msg", 0, 3, "起跟踪：targetId + 主体框", "req", ("Q1",)),
    ("msg", 3, 0, "跟踪框；同一 targetId 已处理则去重", "ret", ()),
    ("frag", "open", "alt", "二维码", 0, 8),
    ("msg", 0, 2, "二维码区域", "req", ()),
    ("msg", 2, 0, "二维码值", "ret", ()),
    ("self", 0, "弹二维码 chip", ()),
    ("frag", "else", "", "身份证 / 表格", 0, 8),
    ("self", 0, "端上直接弹 chips 推荐", ()),
    ("frag", "else", "", "Others + 框：事件 A（事件 B 见图 4）", 0, 8),
    ("self", 0, "稳定帧 + 目标持续，每个 targetId 只报一次", ()),
    ("msg", 0, 5, "事件 A：端时间戳 + 场景标识（小艺视觉升级）+ 主体框 + targetId", "req", ("已定",)),
    ("msg", 5, 4, "按端时间戳取对应帧（容差联调时定）", "req", ()),
    ("msg", 4, 5, "图片", "ret", ()),
    ("msg", 5, 8, "图片风控", "req", ("已定",)),
    ("msg", 8, 5, "通过 / 拦截", "ret", ()),
    ("frag", "open", "alt", "图片通过", 0, 8, 1.4),
    ("msg", 5, 6, "图片搜索（图片 + 主体框）", "req", ()),
    ("msg", 6, 5, "文字结果", "ret", ()),
    ("msg", 5, 7, "大搜文字结果 + 图片 → 生成百科", "req", ("已定",)),
    ("msg", 7, 5, "百科结果", "ret", ()),
    ("msg", 5, 8, "生成结果风控", "req", ("已定",)),
    ("msg", 8, 5, "通过 / 拦截", "ret", ("Q2",)),
    ("frag", "open", "alt", "结果通过", 0, 8, 2.8),
    ("msg", 5, 0, "百科结果经看世界下行下发（带 targetId + 实体 ID）", "ret", ("已定",)),
    ("frag", "else", "", "结果拦截", 0, 8, 2.8),
    ("self", 5, "不下发，端上不出百科 chip", ()),
    ("frag", "close", "", "", 0, 8, 2.8),
    ("frag", "else", "", "图片拦截", 0, 8, 1.4),
    ("self", 5, "不送大搜，端上不出百科 chip", ()),
    ("frag", "close", "", "", 0, 8, 1.4),
    ("frag", "close", "", "", 0, 8),
    ("phase", "chip 上屏", VIS),
    ("msg", 0, 3, "按 targetId 取当前跟踪框", "req", ()),
    ("msg", 3, 0, "跟踪框", "ret", ()),
    ("self", 0, "chip 贴物体上屏；targetId 丢失则丢弃结果", ()),
]

DONE = [
    ("已定", "MPS 帧时间戳就是 RTI 编码上云时的端时间戳，和视觉端上报的时间戳相近；取帧容差联调时再调。"),
    ("已定", "上报带主体框和 targetId；targetId 同时交给 AREngine 跟踪，按 targetId 去重。"),
    ("已定", "视觉端调 HiAI 新主体检测（YOLO + 主体检测）；二维码端上调 ScanKit，身份证、表格端上直接弹 chips。"),
    ("已定", "8B 输入为大搜文字结果 + 图片，改写后的内容可以直接上屏。"),
    ("已定", "结果走看世界下行，下发带实体 ID，供卡片和后续对话复用。"),
    ("已定", "风控由 DM 调用两次：从 MPS 取到图片后先过图片风控，通过才送大搜；8B 生成的结果再过风控，通过才下发。"),
]
QS = [
    ("Q1", "targetId 由谁分配：HiAI 检测结果、视觉端，还是 AREngine 起跟踪时；目标丢失后重新出现是否换新 id。"),
    ("Q2", "两次风控各自的时延；结果被拦截时是不出，还是退到只显示上位类。"),
    ("Q3", "推荐链路（图 4）的 chips 是否也过风控：没有经过 DM，由分发服务（云）调用还是另走一套。"),
]
REL = [
    ("共用", "视觉端、HiAI、ScanKit、AREngine、MPS、8B 模型，和图 4 推荐链路相同。"),
    ("分开", "事件 A 走看世界 DM、大搜和风控；事件 B 走 UG / 分发服务和 AIGC 大模型（图 4）。"),
    ("建议", "同一物体只有一个 targetId，百科 chip 和推荐 chips 按 targetId 合并展示。"),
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
    render(W=230, lanes=LANES, seq=SEQ, n_end=4, name="fig5_encyclopedia_search_sequence.png",
           heading="图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）",
           sub="Others + 框的事件 A 走小艺看世界视频流链路，不经过 UG / 分发服务。绿色「共用」为与图 4 共用的模块",
           side=draw_side, x0=12.0, dx=20.0, head_w=18.0,
           legend_items=[("frag", None, None, "loop 循环 / alt 分支"), ("tag", "Q1", None, "待确认"),
                         ("tag", "已定", None, "已确认"), ("tag", "共用", None, "与图 4 共用")])


if __name__ == "__main__":
    draw()
