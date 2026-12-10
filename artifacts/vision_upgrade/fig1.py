from vu_common import *  # noqa: F401,F403
from vu_common import (AR, APP, ASSUME, CLD, CLD_BG, DOUBT, GRAY, HAL, HAL_BG, HAL_EDGE, INK, MUTED, NEW, PERC,
                       VIS, VIS_BG, box, canvas, cylinder, legend, note, num, panel, person, route, save, title)

W, H = 192, 128


def fig1():
    fig, ax = canvas(W, H)
    title(ax, H, "图 1 · 小艺视觉升级系统架构 — 目标版",
          "端侧实时出 chip → 云侧取帧 / 认实体 / 取卡片 → chip 锚定 → 点开卡片 / 对话；保留目标稿的相机配流与定帧链路")

    # ---------------- 顶部窄条
    panel(ax, 1, 107, 190, 11.5, "用户 / 触发面", GRAY, fc="#FAFAFA")
    box(ax, 3, 108.3, 31, 7.2, "U2 相机 App（宿主，UEC 容器）", "UEC / UIExtension 集成形态，本地无代码",
        ec=HAL_EDGE, fc=HAL_BG, status="assume", fs=8.8)
    person(ax, 66, 112, 1.0)
    box(ax, 69, 109.2, 14, 5.6, "U1 用户", ec=GRAY, fs=9)
    box(ax, 150, 108.3, 36, 7.2, "U3 其他应用", "chips 跳转目标", ec=APP, fc="#F5EAF2", fs=9)

    # ---------------- 泳道
    panel(ax, 1, 31, 33.5, 74.5, "泳道Ⅰ 端-硬件 / HAL", HAL, fc="#FFFBEB")
    panel(ax, 38, 31, 71, 74.5, "泳道Ⅱ 小艺视觉端", VIS, fc="#FFF7ED",
          sub="HwHmosHiVision.hap · VisionCameraAbility · VisionMainPage")
    panel(ax, 117, 31, 74, 74.5, "泳道Ⅲ 小艺（云）", CLD, fc="#F5F9FE")
    panel(ax, 1, 13, 190, 16.5, "端侧感知、分发与消费端", PERC, fc="#F7FAFD")

    # ---------------- 泳道Ⅰ HAL
    box(ax, 2.5, 94.5, 30.5, 7, "H4 相机框架", "surface 配流", ec=HAL_EDGE, fc=HAL_BG, fs=9.2)
    box(ax, 2.5, 78.5, 30.5, 13, "H2 对外三路", None, ec=HAL_EDGE, fc=HAL_BG, status="assume", fs=9.2, valign="top")
    for i, t in enumerate(["① VideoOutput（linear，连续编码上云）", "② 显示预览（给 RS）", "③ 算法预览（给视觉端分析）"]):
        box(ax, 3.6, 86.4 - i * 3.0, 28.3, 2.4, t, fs=7.2, ec=HAL_EDGE, fc="white", lw=0.9)
    box(ax, 2.5, 69.5, 30.5, 6.5, "H1 相机 HAL · sensor", "内部细节本地无代码", ec=HAL_EDGE, fc=HAL_BG,
        status="assume", fs=9.2)
    box(ax, 2.5, 47, 30.5, 19.5, "H3 HAL 内部一路", "不占对外名额 · 结果回传视觉端", ec=HAL_EDGE, fc=HAL_BG,
        status="assume", fs=9.2, valign="top")
    for i, t in enumerate(["二维码小模型", "1B 内容分析", "CPU 跟踪", "稳定帧判定"]):
        bx, by = 3.8 + (i % 2) * 14.5, 53.8 - (i // 2) * 5.0
        box(ax, bx, by, 13.5, 4.0, t, fs=7.6, ec=HAL_EDGE, fc="white", lw=0.9)
    box(ax, 2.5, 33, 30.5, 11.5, "H5 MD 链路（目标稿原样）", None, ec=HAL_EDGE, fc=HAL_BG, status="assume", fs=8.6, valign="top")
    for i, t in enumerate(["MD检测", "MD判断", "传统模型", "1B模型"]):
        bx = 3.4 + i * 7.4
        box(ax, bx, 34.3, 6.4, 3.6, t, fs=6.8, ec="#D1D5DB", fc="white", lw=0.8)
        if i:
            route(ax, [(bx - 1.0, 36.1), (bx, 36.1)], color=HAL, lw=0.9)
    route(ax, [(32.9, 36.1), (33.8, 36.1), (33.8, 72.7), (33.0, 72.7)], color=HAL, lw=1.0, label="回 H1",
          lpos=(30.0, 46.0), lfs=6.6)

    route(ax, [(17.75, 76.0), (17.75, 78.5)], color=HAL, n=4, npos=(17.75, 77.25))
    note(ax, 19.3, 77.25, "拍照流 / 录像预览流 / sve_tiny", fs=6.6)
    route(ax, [(17.75, 91.5), (17.75, 94.5)], color=HAL)
    route(ax, [(2.5, 98), (1.7, 98), (1.7, 72.7), (2.5, 72.7)], color=HAL, n=3, npos=(1.7, 85.6))

    # ---------------- 泳道Ⅱ 视觉端
    c1, c2, c3, cw = 40, 63, 86, 21
    box(ax, c1, 84.5, cw, 13, "V1 预览流送显", "XComponent / surfaceId\nCameraComponent\n.getXComponentSurfaceId()\n"
        "(5) 预览回传：HEBC SDR BT709 FULL\n+ 元数据（运动状态 + 光流）", ec=VIS, fc="white", sfs=6.2)
    box(ax, c2, 90.5, cw, 7, "V11 定帧动效 / 取图", "HEBC 解码 · 深度图 · 每 10 帧\n更新定帧图（freezeFrame*）",
        ec=VIS, fs=8.8, sfs=6.8)
    box(ax, c2, 84.5, cw, 5.2, "V12 二次识别请求", "crop_box + base64 / fileId", ec=VIS, fs=8.2, sfs=6.6)
    box(ax, c3, 84.5, cw, 13, "V10 定帧后 Chips", "拍照后结果页 chip 层\n现网走 serviceRecommend", ec=VIS,
        fc=VIS_BG, status="mod")
    box(ax, c1, 71.5, cw, 10.5, "V2 实时分析分支", "ImageReceiver 降采样 / 降帧\ncreatePreviewOutput(analyzeReceiverId)",
        ec=VIS, status="mod", sfs=6.6)
    box(ax, c2, 71.5, cw, 10.5, "V4 端侧检测", "粗类（动物/植物/建筑）+ 框\n+ target id · 复用\nMultiObjDetectAnalyzer",
        ec=VIS, status="mod")
    box(ax, c3, 71.5, cw, 10.5, "V8 RTI 视频流编码上云", "连续码流\n与 V7 共用端时间戳", ec=VIS)
    box(ax, c1, 57.5, cw, 11.5, "V5 稳定帧判定",
        "globalMotionState ∈ {1,2}\n5 帧 pixelShift 中位数 ≤ T_hand\n持续 200–300ms", ec=VIS, status="new")
    box(ax, c2, 57.5, cw, 11.5, "V6 触发与去重",
        "框够大 · 同目标持续 300–500ms\n每 target id 只报一次\n复用 objectDetectedTimes≥7",
        ec=VIS, status="new")
    box(ax, c3, 57.5, cw, 11.5, "V7 触发上报事件",
        "帧时间戳组 + 归一化框组\n粗类 + target id + 建筑定位\n事件不带图（连续流已上云）", ec=VIS, status="new")
    box(ax, c1, 45, cw, 10, "V9 chip 锚定下发", "帧时间戳 + 归一化框\n+ target id → HAL\n仅方案 1 成立", ec=VIS,
        status="new")
    ax.add_patch(plt.Rectangle((c2 + 3, 45), 41, 10, fc="#FFFFFF", ec="#FCD9B0", lw=0.8, ls=(0, (2, 2)), zorder=2))
    note(ax, c2 + 4.2, 50, "定帧前 = 实时分析帧上跑检测 / 跟踪 / 准 chips\n定帧后 = 点拍照后，用定帧像素图走识别和结果页",
         fs=7.3, color=VIS)
    box(ax, c2, 33, 44, 9.8, "V3 定帧前 Chips（实时 chip 层）",
        "目标态核心：chip 贴在物体上\n名字和简介按实体 ID 取自卡片库", ec=VIS, fc=VIS_BG, status="new", fs=10)

    # tags
    for tx, ty, tt in ((c1 + 14.2, 72.8, "fork"), (c2 + 14.0, 58.8, "trigger")):
        ax.text(tx, ty, tt, fontsize=7.5, color="white", ha="center", va="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.25", fc=VIS, ec="none"))

    # 视觉端内部连线
    route(ax, [(c1 + cw, 76.8), (c2, 76.8)], color=VIS, n=6, npos=(c1 + cw + 1.0, 78.4))
    route(ax, [(c2 + 5, 71.5), (c2 + 5, 70.25), (c1 + 10, 70.25), (c1 + 10, 69.0)], color=VIS, n=8, npos=(c1 + 16.5, 70.25))
    route(ax, [(c1 + cw, 63.2), (c2, 63.2)], color=VIS)
    route(ax, [(c2 + cw, 63.2), (c3, 63.2)], color=VIS)
    route(ax, [(c1 + cw, 50), (c1 + cw + 1.0, 50), (c1 + cw + 1.0, 73.0), (c2, 73.0)], color=VIS, lw=1.0,
          ls=(0, (3, 2)))
    note(ax, c1 + cw + 1.4, 56.4, "跟踪框回写", fs=6.4, color=VIS)
    route(ax, [(c2 + cw, 94), (c3, 94)], color=VIS, n=29, npos=(c2 + cw + 1.0, 95.6))
    route(ax, [(c2 + cw, 87.1), (c3, 87.1)], color=VIS)

    # ---------------- 跨 HAL ↔ 视觉端
    route(ax, [(33.0, 84.6), (36.0, 84.6), (36.0, 88.0), (c1, 88.0)], color=HAL, n=5, npos=(36.0, 86.3))
    route(ax, [(33.0, 81.6), (37.0, 81.6), (37.0, 75.0), (c1, 75.0)], color=HAL)
    route(ax, [(33.0, 98.0), (35.2, 98.0), (35.2, 99.9), (73.5, 99.9), (73.5, 97.5)], color=HAL, n=30,
          npos=(42.0, 99.9), label="拍照事件（控制停流传深度）", lpos=(56.5, 99.9), lfs=6.6)
    route(ax, [(33.0, 61.5), (c1, 61.5)], color=HAL, ls=(0, (4, 2.5)), n=7, npos=(36.5, 61.5))
    route(ax, [(c1, 51.5), (33.0, 51.5)], color=VIS, ls=(0, (4, 2.5)), n=20, npos=(36.5, 51.5))
    route(ax, [(33.0, 48.5), (36.0, 48.5), (36.0, 40.0), (c2, 40.0)], color=HAL, ls=(0, (4, 2.5)), n=21,
          npos=(36.0, 44.0))
    note(ax, 40.0, 38.2, "(20) 下发：帧时间戳 + 归一化框\n       + target id（起 CPU 跟踪）\n(21) 回传：每帧新时间戳 / 新框\n       / 丢失状态 → chip 跟随",
         fs=6.2, color=HAL, va="top")
    note(ax, 3.0, 68.0, "(7) 运动元数据 globalMotionState / pixelShift", fs=6.2, color=HAL)

    # 顶部 → 视觉端
    route(ax, [(76, 109.2), (76, 105.5)], color=GRAY, n=1, npos=(76, 107.3), label="打开小艺视觉",
          lpos=(83.5, 107.3), lfs=7)
    route(ax, [(34, 110.4), (60, 110.4), (60, 105.5)], color=HAL, n=2, npos=(60, 107.6), label="相机配流（surface）",
          lpos=(47, 112.0), lfs=7)

    # ---------------- 泳道Ⅲ 云
    L, M, R = 119, 143.5, 170
    box(ax, L, 71.5, 21, 10.5, "C2 视频 / 帧接入", "RTI 流解码", ec=CLD, status="assume")
    box(ax, L, 57.5, 21, 11.5, "C1 AS 接入 / 路由", "receiver=HIVISION · eventName\nUCS 鉴权 · 8s 超时", ec=CLD)
    box(ax, M, 87, 23, 13.5, "C3 帧缓存 + 取帧服务",
        "保留最近几秒解码帧\n按「最近帧 + 容差」匹配\n容差 ≤ 半帧间隔 · 超时放弃", ec=CLD, status="new")
    box(ax, M, 60, 23, 22.5, "C4 认实体服务", "输出仅：实体 ID · 置信度 · 上位类", ec=CLD, status="new", valign="top")
    box(ax, M + 0.9, 64.0, 10.2, 8.5, "C4b 建筑", "向量检索\n+ 定位过滤", ec=CLD, fs=7.8, sfs=6.6, lw=0.9)
    box(ax, M + 11.9, 64.0, 10.2, 8.5, "C4a 动植物", "搜索服务\n只取实体", ec=CLD, fs=7.8, sfs=6.6, lw=0.9)
    note(ax, M + 6.0, 61.6, "未命中 → 不出 chip", fs=6.6, color=DOUBT, ha="center")
    cylinder(ax, M, 44, 23, 12.5, "C5 实体卡片库",
             "实体ID · 标准名 · 别名 · 上位类\n一句简介 · 分类正文 · 参考图 · 出处\n三源：垂域库 + 授权 + 离线生成审核", ec=CLD,
             status="new", sfs=6.3)
    box(ax, R, 87, 19.5, 13.5, "云侧说明", "C3–C5 是目标态新增：\n取帧 → 认实体 →\n卡片库 → 组装 chips",
        ec="#CBD5E1", fc="#FFFFFF", fs=8.2, sfs=7.0, lw=0.9)
    box(ax, R, 66, 19.5, 10.5, "C8 大搜", "图搜 / 识物\npetalSearch · visualsearch", ec=CLD,
        status="assume", sfs=6.6)
    box(ax, R, 47.5, 19.5, 11, "C7 AI 运营平台", "产品配置：chips / 产品\n商业化字段 / 阈值", ec=CLD,
        status="assume", sfs=6.8)
    box(ax, L, 44, 21, 10, "C9 单 / 多模对话", "DM-WS · seeTheWorld / 主对话", ec=CLD, sfs=6.6)
    box(ax, R, 78.5, 19.5, 6.5, "C10 MPS", "目标稿原样，无代码", ec=CLD, status="assume", fs=8.6, sfs=6.6)
    box(ax, L, 33, 71, 8.5, "C6 Chips 组装 + 分发服务（云）", "27B · 1.5s · 3 chips · 流式能力存疑",
        ec=CLD, status=("assume", "doubt"))

    # 云内连线
    route(ax, [(L + 10.5, 82.0), (L + 10.5, 93.7), (M, 93.7)], color=CLD, n=11, npos=(L + 10.5, 88.0),
          label="解码帧写入缓存", lpos=(L + 10.5, 84.2), lfs=6.6)
    route(ax, [(L + 21, 66.0), (L + 22.8, 66.0), (L + 22.8, 89.0), (M, 89.0)], color=CLD, lw=1.0)
    note(ax, L + 23.2, 85.0, "事件", fs=6.4, color=CLD)
    route(ax, [(M + 11.5, 87.0), (M + 11.5, 82.5)], color=CLD, n=12, npos=(M + 11.5, 84.75))
    note(ax, M + 13.0, 84.75, "取帧 · 用该帧自己的框裁图", fs=6.3, color=CLD)
    route(ax, [(M + 22.1, 68.2), (R, 70.5)], color=CLD, n=13, npos=(M + 23.6, 69.0))
    route(ax, [(M + 11.5, 60.0), (M + 11.5, 56.5)], color=CLD, n=15, npos=(M + 13.0, 58.2))
    route(ax, [(M + 6.0, 64.0), (M + 6.0, 62.6)], color=DOUBT, lw=1.0, n=14, npos=(M + 1.8, 63.0))
    route(ax, [(M + 11.5, 44.0), (M + 11.5, 41.5)], color=CLD, n=16, npos=(M + 13.4, 42.75))
    route(ax, [(R + 9.75, 47.5), (R + 9.75, 41.5)], color=CLD, n=17, npos=(R + 9.75, 44.5))

    # 视觉端 → 云
    route(ax, [(c3 + cw, 63.2), (L, 63.2)], color=VIS, n=9, npos=(112.5, 63.2), label="触发事件",
          lpos=(112.5, 65.2), lfs=6.8)
    route(ax, [(c3 + cw, 76.8), (L, 76.8)], color=VIS, n=10, npos=(112.5, 76.8), label="连续码流",
          lpos=(112.5, 78.8), lfs=6.8)

    # ---------------- 底部窄条
    by, bh = 14.3, 11.5
    box(ax, 2.5, by, 16, bh, "B4 AR Engine", "空间感知 + 定位跟踪\n灌流给 HiAI", ec=AR, fc="#EEF8F4",
        ls=(0, (4, 2.5)), status="assume", sfs=6.6, fs=8.8)
    box(ax, 21, by, 20, bh, "B3 HiAI", "二维码 / OCR / 视觉 SDK（实证）\n1B · 3B 大模型（假设）", ec=PERC,
        status="assume", sfs=6.6)
    box(ax, 43.5, by, 19.5, bh, "B2 UG 感知服务", "基于稳定帧事件\n调 HiAI 模型", ec=PERC, status="assume")
    box(ax, 65.5, by, 19, bh, "B5 端侧 chips 智能", "chipsMlp：coBackbone 特征\n+ MLP 打分 + AB 阈值", ec=PERC,
        sfs=6.6, fs=8.8)
    box(ax, 86.5, by, 24, bh, "B1 分发服务（端）", "Chips 匹配 + 服务分发 · AiDispatch\n端侧 chips 匹配实为 ChipDataSource\n+ CloudChipsCreator + chipsMlp",
        ec="#1D4ED8", lw=1.8, sfs=6.2)
    box(ax, 117, by, 22, bh, "B7 百科卡片页", "同一实体 ID\n预生成内容，点开即显\n(25) 定帧前 chip 也可直达", ec=CLD, status="new")
    box(ax, 142, by, 22, bh, "B8 对话", "带实体 ID + 卡片内容作依据\n不再看图重认", ec=CLD, status="new", sfs=6.8)
    box(ax, 167, by, 22, bh, "B6 小艺 App 端", "看世界 · 主对话", ec=CLD)

    route(ax, [(43.5, by + 4), (41, by + 4)], color=PERC, ls=(0, (4, 2.5)))
    route(ax, [(18.5, by + bh / 2), (21, by + bh / 2)], color=AR, ls=(0, (4, 2.5)), n=28, npos=(19.75, by + bh / 2 + 2.2))
    route(ax, [(c2 + 1.5, 57.5), (c2 + 1.5, 44.0), (c1 + cw + 1.0, 44.0), (c1 + cw + 1.0, 30.6), (56.0, 30.6),
               (56.0, by + bh)], color=PERC, ls=(0, (4, 2.5)), n=27, npos=(c1 + cw + 1.0, 34.0))
    note(ax, 50.0, 28.0, "UG（若走既有定帧后链路）", fs=6.2, color=PERC, ha="center")
    route(ax, [(92.0, by + bh), (92.0, 33)], color="#1D4ED8", n=19, npos=(92.0, 28.0))
    note(ax, 90.6, 28.0, "匹配结果 → 定帧前 chips 渲染", fs=6.2, color="#1D4ED8", ha="right")
    route(ax, [(L + 3, 33), (L + 3, 30.6), (106, 30.6), (106, by + bh)], color=CLD, n=18, npos=(106, 28.0))
    note(ax, 107.4, 28.0, "chips 配置\n下发（整包）", fs=6.0, color=CLD)
    route(ax, [(c3 + cw, 89.5), (113.0, 89.5), (113.0, 31.8), (178.0, 31.8), (178.0, by + bh)], color=VIS, n=22,
          npos=(178.0, 28.0))
    note(ax, 179.4, 28.0, "拉起对话 /\n看世界", fs=6.0, color=VIS)
    route(ax, [(128.0, 31.8), (128.0, by + bh)], color=VIS, n=23, npos=(128.0, 28.0))
    note(ax, 129.4, 28.0, "打开同一实体 ID 的卡片", fs=6.0, color=VIS)
    route(ax, [(c2 + 44, 36.5), (116.0, 36.5), (116.0, 30.0), (119.5, 30.0), (119.5, by + bh)], color=VIS, n=25,
          npos=(110.0, 36.5))
    route(ax, [(139, by + bh / 2), (142, by + bh / 2)], color=CLD, n=24, npos=(140.5, by + bh / 2 + 2.2))
    route(ax, [(189, by + bh / 2), (190.4, by + bh / 2), (190.4, 111.9), (186, 111.9)], color=APP, n=26,
          npos=(190.4, 70.0))

    # ---------------- 约束卡 + 图例
    cons = [
        ("① 两 Surface", "显示 Surface 由 RS 独占；\n分析路可降采样、降帧"),
        ("② 三方原文不上屏", "搜索只认实体；名字和简介\n按实体 ID 从卡片库取"),
        ("③ 实体只认一次", "chips、百科卡片、对话\n挂同一个实体 ID"),
        ("④ VQA / 大模型只在两处", "离线写卡片内容；点开后的对话\n不在出 chip 的链路上"),
        ("⑤ 不上云 6DoF pose", "chip 跟物体走\n靠 HAL 的 CPU 跟踪"),
    ]
    for i, (t, s) in enumerate(cons):
        box(ax, 1 + i * 27.6, 1, 26.6, 10.6, t, s, ec="#334155", fc="#F8FAFC", fs=8.6, sfs=6.9, lw=1.0)
    legend(ax, 140, 1, 51, 10.6, [
        (("line", INK, "-"), "实线：主链路"),
        (("line", INK, (0, (4, 2.5))), "虚线：旁路 / 回传"),
        (("num", "#6B7280"), "连线编号（主链 1→19）"),
        (("badge", "NEW", NEW), "目标态新增"),
        (("badge", "改造", VIS), "既有模块要改"),
        (("badge", "假设", ASSUME), "本地无代码，按接口推断"),
        (("badge", "存疑", DOUBT), "能力无法证实"),
        (("line", AR, (0, (4, 2.5))), "AR Engine 灌流"),
    ], cols=2, fs=6.6, title_="图例")

    save(fig, "fig1_target_architecture.png")


if __name__ == "__main__":
    fig1()
