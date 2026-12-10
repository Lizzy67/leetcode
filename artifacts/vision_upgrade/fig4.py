"""图 4 · 小艺视觉升级 · 推荐 chips 链路时序。

视觉端（含帧采集）调所有端模：HiAI 新主体检测（YOLO + 主体检测）。二维码在端上调 ScanKit；身份证、表格端上直出 chips；
Others + 框同时发两个事件：事件 A 走看世界链路取百科结果（图 5），事件 B 交给 UG / 分发服务上云，调云大模型出单 / 多 chips。
图片都来自视频流上云后的 MPS，端只上报时间戳。视觉端注册 service，分发服务有 chips 结果后回调弹出。
"""

from seqdiag import FS2, LH2, render, section, side_box, tagged_lines
from vu_common import CLD, INK, MUTED, VIS

HIAI = "#C2410C"

LANES = [
    ("小艺视觉端", "含帧采集 · 注册 service", VIS, True),
    ("HiAI", "新主体检测", HIAI, True),
    ("ScanKit", "二维码识别", HIAI, True),
    ("AREngine", "跟踪 · targetId 去重", HIAI, True),
    ("UG / 分发服务", "端侧", VIS),
    ("MPS", "视频流接入 / 帧缓存", "#64748B", True),
    ("分发服务（云）", "编排 · 组装 chips", CLD),
    ("8B 模型", "方长磊", CLD, True),
    ("AIGC 大模型", "方荣杰", CLD),
]

SEQ = [
    ("phase", "进入小艺视觉", VIS),
    ("msg", 0, 4, "注册 service（chips 结果回调）", "req", ()),
    ("frag", "open", "loop", "预览期间持续", 0, 5),
    ("msg", 0, 5, "看世界视频流链路（RTI 编码上云）：仅视频流，不开全双工、无语音", "req", ()),
    ("self", 5, "按帧时间戳缓存\n帧时间戳 = RTI 编码上云时的端时间戳", ()),
    ("frag", "close", "", "", 0, 5),
    ("phase", "端侧检测（视觉端调所有端模）", HIAI),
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
    ("frag", "else", "", "Others + 框", 0, 8),
    ("frag", "open", "par", "事件 A · 百科", 0, 8, 1.4),
    ("ref", "事件 A：端时间戳 + 场景标识 + 主体框 + targetId → 看世界链路 → 百科结果（见图 5）", 0, 5),
    ("frag", "else", "", "事件 B · 推荐 chips", 0, 8),
    ("msg", 0, 4, "事件 B：端时间戳 + 粗分类 + 主体框 + targetId", "req", ()),
    ("msg", 4, 6, "上云：事件 B", "req", ()),
    ("msg", 6, 5, "按端时间戳取对应帧", "req", ("Q2",)),
    ("msg", 5, 6, "图片", "ret", ()),
    ("frag", "open", "par", "8B", 6, 8, 2.8),
    ("msg", 6, 7, "图片 + 粗分类 → 出 chips", "req", ("Q3",)),
    ("msg", 7, 6, "chips", "ret", ()),
    ("frag", "else", "", "AIGC", 6, 8),
    ("msg", 6, 8, "图片 + 粗分类 → 出 chips", "req", ()),
    ("msg", 8, 6, "chips", "ret", ()),
    ("frag", "close", "", "", 6, 8),
    ("self", 6, "组装单 / 多 chips", ()),
    ("msg", 6, 4, "chips 结果（带 targetId）", "ret", ()),
    ("msg", 4, 0, "回调 service：弹出 chips", "req", ()),
    ("frag", "close", "", "", 0, 8),
    ("frag", "close", "", "", 0, 8),
    ("phase", "chip 上屏", VIS),
    ("msg", 0, 3, "按 targetId 取当前跟踪框", "req", ()),
    ("msg", 3, 0, "跟踪框", "ret", ()),
    ("self", 0, "百科 chip 与推荐 chips 按 targetId 合并，贴物体上屏", ("Q4",)),
]

DONE = [
    ("已定", "视觉端包含帧采集，调所有端模（HiAI 新主体检测：YOLO + 主体检测）。"),
    ("已定", "图片都从视频流上云后的 MPS 取：端只上报端时间戳，端侧情景感知不上传图片。"),
    ("已定", "二维码端上调 ScanKit 识别；身份证、表格端上直接弹 chips。"),
    ("已定", "Others + 框：事件 A 走看世界链路出百科（图 5）；事件 B 走 UG / 分发服务，调 8B、AIGC 大模型出单 / 多 chips。"),
    ("已定", "视觉端注册 service，分发服务有 chips 结果后回调弹出。"),
]
QS = [
    ("Q1", "targetId 由谁分配：HiAI 检测结果、视觉端，还是 AREngine 起跟踪时；目标丢失后重新出现是否换新 id。"),
    ("Q2", "分发服务（云）怎么按端时间戳从 MPS 取帧：和看世界 DM 是否同一套取帧接口、权限。"),
    ("Q3", "8B 和 AIGC 大模型是都调再合并，还是按场景选一个；各自时延。"),
    ("Q4", "同一 targetId 上百科 chip 和推荐 chips 先后到达时怎么合并：出几颗、什么顺序、先到先出还是等齐。"),
]
REL = [
    ("共用", "视觉端、HiAI、ScanKit、AREngine、MPS、8B 模型，和图 5 百科链路相同。"),
    ("分开", "事件 B 走 UG / 分发服务和 AIGC 大模型；事件 A 走看世界 DM 和大搜。"),
]


def draw_side(ax, x, ytop, w, h):
    side_box(ax, x, ytop, w, h)
    ax.text(x + 1.2, ytop - 1.6, "已定", fontsize=11, color=INK, weight="bold", va="center")
    y = tagged_lines(ax, x + 1.2, ytop - 4.6, w - 2.4, DONE)
    y = section(ax, x + 1.2, y - 0.4, w - 2.4, "待确认")
    y = tagged_lines(ax, x + 1.2, y, w - 2.4, QS)
    y = section(ax, x + 1.2, y - 0.4, w - 2.4, "和图 5 百科链路的关系")
    y = tagged_lines(ax, x + 1.2, y, w - 2.4, REL)
    ax.text(x + 1.2, y - 0.6, "样图，模块名和步骤待对齐后再调整。", fontsize=FS2 - 1, color=MUTED, va="center")
    return y - LH2


def draw():
    render(W=226, lanes=LANES, seq=SEQ, n_end=5, name="fig4_capture_recommend_sequence.png",
           heading="图 4 · 小艺视觉升级 · 推荐 chips 链路时序",
           sub="视觉端调所有端模，按粗分类分流；Others + 框同时发事件 A（百科，见图 5）和事件 B（推荐 chips）。"
               "绿色「共用」为与图 5 共用的模块",
           side=draw_side, x0=12.0, dx=18.0, head_w=16.8,
           legend_items=[("frag", None, None, "loop / alt / par / ref"), ("tag", "Q1", None, "待确认"),
                         ("tag", "已定", None, "已确认"), ("tag", "共用", None, "与图 5 共用")])


if __name__ == "__main__":
    draw()
