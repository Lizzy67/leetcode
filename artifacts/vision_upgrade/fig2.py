from vu_common import (APP, ASSUME, CLD, CLD_BG, DOUBT, GRAY, HAL, HAL_BG, HAL_EDGE, INK, MUTED, NEW, PERC, VIS,
                       VIS_BG, FancyArrowPatch, FancyBboxPatch, badge, box, canvas, cylinder, dropped, legend, note,
                       person, plt, route, save, title)

W, H = 192, 124
MONO = ["DejaVu Sans Mono", "WenQuanYi Micro Hei"]
GREEN_BG = "#ECFDF3"


def risk(ax, x, y, tag):
    ax.text(x, y, f"⚠ {tag}", fontsize=7.2, color="white", ha="center", va="center", zorder=12, weight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc=DOUBT, ec="none"))


def gbox(ax, x, y, w, h, t, sub=None, fs=8.4, sfs=6.4, **kw):
    box(ax, x, y, w, h, t, sub, ec=NEW, fc="white", fs=fs, sfs=sfs, lw=1.6, **kw)


def fig2():
    fig, ax = canvas(W, H)
    title(ax, H, "图 2 · 小艺视觉升级系统架构 — 妥协版",
          "不走 UG 感知服务、不走分发服务（云）：在 hivision 云通路上新增业务接口「小艺视觉升级」，"
          "内部串 cv-mep → 大搜图搜 → 实体归一 / 卡片库 → AI 运营配置 → 组装 chips 回端")

    # ---------------- 顶部
    from vu_common import panel
    panel(ax, 1, 108.5, 190, 8.6, "用户 / 宿主 / 其他应用", GRAY, fc="#FAFAFA", fs=8.5)
    box(ax, 3, 109.3, 18.5, 5.6, "U2 相机 App 宿主", "UEC 容器", ec=HAL_EDGE, fc=HAL_BG, fs=8.2, sfs=6.4)
    box(ax, 23.5, 109.3, 19, 5.6, "U3 其他应用", "chips 跳转目标", ec=APP, fc="#F5EAF2", fs=8.2, sfs=6.4)
    person(ax, 60, 112.2, 0.9)
    box(ax, 62.5, 109.6, 12, 5.0, "U1 用户", ec=GRAY, fs=8.4)
    ax.add_patch(FancyBboxPatch((84, 109.3), 106, 5.6, boxstyle="round,pad=0,rounding_size=0.5", fc="#FFF5F5",
                                ec=DOUBT, lw=1.0, zorder=3))
    note(ax, 85.2, 113.4, "与图 1 的差异", fs=7.6, color=DOUBT, weight="bold")
    note(ax, 99.5, 113.4, "删除：B2 UG 感知服务 ✕ · C6 分发服务（云）27B ✕ · B3 中 1B/3B 大模型 ✕ · C3 帧缓存 + 取帧 ✕",
         fs=7.0, color=INK)
    note(ax, 99.5, 110.9, "新增：hivision 云「小艺视觉升级」接口（绿色容器）· 端侧 VisionUpgradeModel 适配层 · 端侧随事件上传裁剪图",
         fs=7.0, color=NEW)

    # ---------------- 泳道
    panel(ax, 1, 34, 21.5, 72.5, "端-HAL", HAL, fc="#FFFBEB", fs=9.5)
    panel(ax, 25, 34, 61, 72.5, "小艺视觉端", VIS, fc="#FFF7ED", fs=9.5)
    panel(ax, 88, 34, 68, 72.5, "hivision 云", CLD, fc="#F5F9FE", fs=9.5)
    panel(ax, 1, 13.5, 155, 18.5, "端侧 SDK / 消费端 / 本版不走的模块", PERC, fc="#F7FAFD", fs=8.5)

    # HAL
    box(ax, 2.3, 88, 19, 9, "相机框架", "surface 配流", ec=HAL_EDGE, fc=HAL_BG, fs=8.6, sfs=6.6)
    box(ax, 2.3, 74, 19, 10, "相机 HAL", "拍照流 / 预览流\n内部细节本地无代码", ec=HAL_EDGE, fc=HAL_BG, fs=8.6,
        sfs=6.4, status="assume")
    route(ax, [(11.8, 84), (11.8, 88)], color=HAL)
    note(ax, 2.6, 68.5, "本版不依赖 HAL 内部\n稳定帧 / CPU 跟踪，\n稳定判定在视觉端做", fs=6.4, color=HAL, va="top")

    # ---------------- 视觉端
    cw = 18.5
    c1, c2, c3 = 26.5, 46.5, 66.5
    r = {1: 94.8, 2: 83.5, 3: 72.2, 4: 61.0, 5: 49.8, 6: 38.0}
    rh = 8.6
    box(ax, c1, r[1], cw, 7.6, "V2 实时分析分支", "ImageReceiver\n降采样 / 降帧", ec=VIS, fs=8.0, sfs=6.4)
    box(ax, c2, r[1], cw, 7.6, "V1 预览送显", "XComponent · RS 独占", ec=VIS, fs=8.0, sfs=6.4)
    box(ax, c1, r[2], cw, rh, "V4 端侧实时检测", "粗类 动物/植物/建筑 + 框\n+ target id · 复用\nMultiObjDetectAnalyzer",
        ec=VIS, fs=8.0, sfs=6.0, status="mod")
    box(ax, c2, r[2], cw, rh, "V5 稳定帧判定", "连续帧 + 位移阈值 + 时长\n复用 objectDetectedTimes≥7\n中心位移 <30 忽略",
        ec=VIS, fs=8.0, sfs=6.0, status="new")
    box(ax, c3, r[2], cw, rh, "V6 触发与去重", "每 target id 一次\n复用 secondDetectResult\n按 id 缓存", ec=VIS,
        fs=8.0, sfs=6.0, status="new")
    box(ax, c3, r[3], cw, rh, "V7' 裁剪取图", "稳定帧成立时裁框\nJPEG ≈ 几十 KB\nImageUtil.compressPicture", ec=VIS,
        fs=8.0, sfs=6.0, status="new")
    box(ax, c3, r[4], cw, rh, "V8' OBS 上传", "getUploadUrlV3 → 直传\n→ fileId（唯一上云图片通道）", ec=VIS, fs=8.0,
        sfs=6.0)
    box(ax, c3, r[5], cw, rh, "V9' 视觉升级请求适配层", "VisionUpgradeModel\nextends BaseHiVisionModel\neventName='visionUpgrade'",
        ec=VIS, fc=VIS_BG, fs=7.6, sfs=6.0, status="new", lw=2.6)
    box(ax, c2, r[5], cw, rh, "V10' 定帧后 Chips 渲染", "ChipItem 流 · ChipDataSource\n/ ChipActionDispatcher\n/ ChipJumper", ec=VIS,
        fs=7.8, sfs=6.0)
    box(ax, c1, r[5], cw, rh, "V11' chip 点击分发", "ChipActionDispatcher.handle()\n按 ChipType 分支：卡片 /\n对话 / 看世界 / 其他应用",
        ec=VIS, fs=7.8, sfs=5.9)
    box(ax, c2, r[6], cw + 20, 8.4, "V12' 端侧兜底匹配（弱网 / 超时）",
        "ChipsMlpManager.getClassification() + 运营配置阈值离线匹配", ec=VIS, fs=7.8, sfs=6.2, ls=(0, (4, 2.5)))
    box(ax, c2, r[4] + 1.0, cw, 6.6, "BaseHiVisionModel（现网）", "receiver='HIVISION'\nauthType='ucs' · 8s 超时",
        ec="#94A3B8", fc="#F8FAFC", fs=7.0, sfs=6.0)
    ax.add_patch(FancyArrowPatch((c3, r[5] + 6.6), (c2 + cw, r[4] + 4.3), arrowstyle="-|>", mutation_scale=13,
                                 fc="white", ec="#64748B", lw=1.1, zorder=6, connectionstyle="angle,angleA=180,angleB=90"))
    note(ax, c2 + 0.5, r[4] - 0.6, "继承：零新增协议，只新增 eventName", fs=6.0, color="#64748B", va="top")
    note(ax, c1 + 0.3, r[3] + 6.6, "定帧前：实时分析帧上检测 / 判稳 / 去重\n定帧后：用该帧自己的框裁图上云，\n不依赖云端帧缓存，"
         "本版没有 RTI 码流上云", fs=6.3, color=VIS, va="top")
    note(ax, c1 + 0.3, r[4] + 5.5, "改造 = 复用现网类，补粗类映射\n（ObjectModel.getScene()\n已有 animal / plant / landmark）",
         fs=6.0, color=MUTED, va="top")

    # 视觉端连线
    route(ax, [(76, 109.3), (76, 106.5)], color=GRAY, n=1, npos=(76, 107.9), label="打开小艺视觉", lpos=(83.0, 107.9),
          lfs=6.6)
    route(ax, [(21.3, 92.5), (23.8, 92.5), (23.8, 98.6), (c1, 98.6)], color=HAL, n=2, npos=(23.8, 95.5))
    route(ax, [(23.8, 98.6), (23.8, 103.3), (c2 + 9, 103.3), (c2 + 9, r[1] + 7.6)], color=HAL)
    note(ax, 36.0, 104.9, "相机配流（surface）→ V2 分析 / V1 送显", fs=6.3, color=HAL)
    route(ax, [(c1 + 9, r[1]), (c1 + 9, r[2] + rh)], color=VIS, n=3, npos=(c1 + 9, r[1] - 1.5))
    note(ax, c1 + 10.6, r[1] - 1.5, "分析帧（降采样/降帧）", fs=6.0, color=VIS)
    route(ax, [(c1 + cw, r[2] + 4.3), (c2, r[2] + 4.3)], color=VIS, n=4, npos=(c1 + cw + 1.0, r[2] + 2.0))
    route(ax, [(c2 + cw, r[2] + 4.3), (c3, r[2] + 4.3)], color=VIS)
    route(ax, [(c3 + 9, r[2]), (c3 + 9, r[3] + rh)], color=VIS, n=5, npos=(c3 + 9, r[2] - 1.35))
    route(ax, [(c3 + 9, r[3]), (c3 + 9, r[4] + rh)], color=VIS, n=6, npos=(c3 + 9, r[3] - 1.3))
    route(ax, [(c3 + cw, r[4] + 4.3), (89.5, r[4] + 4.3)], color=VIS, label="fileId", lpos=(87.2, r[4] + 6.4),
          lfs=5.8)
    route(ax, [(89.5, r[5] + 4.3), (c3 + cw, r[5] + 4.3)], color=CLD, lw=1.8, n=11, npos=(87.4, r[5] + 4.3))
    route(ax, [(c3, r[5] + 4.3), (c2 + cw, r[5] + 4.3)], color=VIS, n=12, npos=(c2 + cw + 1.0, r[5] + 6.4))
    route(ax, [(c2, r[5] + 4.3), (c1 + cw, r[5] + 4.3)], color=VIS)
    route(ax, [(c3 + 12, r[5]), (c3 + 12, r[6] + 8.4)], color=VIS, ls=(0, (4, 2.5)), n=14, npos=(c3 + 14.0, r[6] + 9.6))
    note(ax, c3 + 15.4, r[6] + 9.6, "超时/弱网", fs=5.9, color=VIS)
    route(ax, [(c2 + 9, r[6] + 8.4), (c2 + 9, r[5])], color=VIS, ls=(0, (4, 2.5)))
    risk(ax, c3 + 4.2, r[6] + 1.0, "R4")

    # ---------------- hivision 云
    ax.add_patch(FancyBboxPatch((89.5, 38.5), 9.5, 63.5, boxstyle="round,pad=0,rounding_size=0.6", fc=CLD_BG, ec=CLD,
                                lw=1.6, zorder=3))
    ax.text(94.25, 98.8, "G0", fontsize=9, weight="bold", ha="center", va="center", zorder=5, color=INK)
    ax.text(94.25, 95.4, "AS 接入\n/ 路由", fontsize=7.6, weight="bold", ha="center", va="center", zorder=5,
            color=INK, linespacing=1.2)
    ax.text(94.25, 79.5, "receiver=\nHIVISION\n\neventName=\nvision\nUpgrade\n\nUCS 鉴权\n超时控制\n\n复用\nBaseHiVision\nModel 通道\n\n不新增协议",
            fontsize=5.9, ha="center", va="center", zorder=5, color=MUTED, linespacing=1.25)

    gx, gy, gw, gh = 101, 38.5, 37.5, 63.5
    ax.add_patch(FancyBboxPatch((gx, gy), gw, gh, boxstyle="round,pad=0,rounding_size=0.8", fc=GREEN_BG, ec=NEW, lw=3.2,
                                zorder=2))
    ax.text(gx + 1.0, gy + gh - 1.6, "hivision 云 · 新增业务接口「小艺视觉升级」", fontsize=8.8, weight="bold", color=NEW,
            va="center", zorder=4)
    badge(ax, gx + gw + 0.4, gy + gh, "NEW", NEW, fs=7.5)
    risk(ax, gx + gw - 4.5, gy + gh - 4.0, "R1")

    ix, iw = gx + 1.5, 34.5
    bh, step = 6.0, 7.9
    top = 93.0
    ys = [top - i * step for i in range(7)]
    gbox(ax, ix, ys[0], iw, bh, "G1 接口层：校验 / 幂等 / 限流", "幂等键 targetId + timestamp · 与现网 petalSearch 同级并列",
         status="new")
    gbox(ax, ix, ys[1], iw, bh, "G2 cv-mep 模型对接", "裁剪质量判别 / 分类归一 / 特征\n扩展现网 cvQuery / cvQueryV3（category:'cvIdentify'）",
         status="new", sfs=6.1)
    gbox(ax, ix, ys[2], iw, bh, "G3 大搜-图搜对接", "相似图 + 实体候选 · 只取实体，不取三方原文", status="new")
    gbox(ax, ix, ys[3], iw, bh, "G4 实体归一与置信度", "输出：实体 ID / 置信度 / 上位类 · 空结果 → 不出 chip",
         status="new")
    cylinder(ax, ix, ys[4] - 0.4, iw, bh + 0.8, "G5 实体卡片库", "标准名 / 别名 / 上位类 / 一句简介 / 分类正文 / 参考图 / 出处",
             ec=CLD, fs=8.2, sfs=6.0)
    note(ax, ix + iw - 0.6, ys[4] + bh + 0.1, "数据源保留 · 云内直查", fs=5.8, color=CLD, ha="right", va="bottom", z=6)
    gbox(ax, ix, ys[5], iw, bh, "G6 AI 运营平台配置对接",
         "产品/商品配置 · chips 模板 · 商业化字段 · 阈值 · 展示策略\n→ Chip.commercialType / activityId / recommendObjId\n"
         "   / recommendExt.source='OPERATE_CONFIG'", status="new", sfs=5.6)
    gbox(ax, ix, ys[6], 23.0, bh, "G7 chips 组装", "实体字段 + 产品配置 → chips[]\n含卡片摘要（结构见右侧接口卡片）",
         status="new", sfs=5.9)
    gbox(ax, ix + 24.5, ys[6], 10.0, bh, "G8 埋点回流", "曝光 / 点击\n/ 失败原因", fs=7.4, sfs=5.8, status="new")

    route(ax, [(99, ys[0] + 3.0), (ix, ys[0] + 3.0)], color=CLD, lw=1.8, n=7, npos=(100.0, ys[0] + 5.0))
    labels = {1: (7, "校验通过 → cv-mep 识别"), 2: (8, "图搜：相似图 / 实体候选"), 3: (9, "实体归一"), 4: (9, "查卡片"),
              5: (10, "叠运营配置"), 6: (10, "组装 chips")}
    for i in range(1, 7):
        y0, y1 = ys[i - 1], ys[i] + bh + (0.4 if i == 4 else 0)
        if i == 5:
            y0 -= 0.4
        xx = ix + 6.0
        route(ax, [(xx, y0), (xx, y1)], color=NEW, lw=1.6)
        n, lab = labels[i]
        if i in (2, 3, 5):
            ax.text(xx - 2.2, (y0 + y1) / 2, str(n), fontsize=6.6, color="white", ha="center", va="center", zorder=10,
                    weight="bold", bbox=dict(boxstyle="circle,pad=0.18", fc=NEW, ec="white", lw=0.8))
        note(ax, xx + 1.0, (y0 + y1) / 2, lab, fs=5.9, color=NEW)
    route(ax, [(ix, ys[6] + 3.0), (99, ys[6] + 3.0)], color=CLD, lw=1.8)
    note(ax, 100.0, ys[6] - 1.7, "11 返回 chips[] + 卡片摘要 → G0 → V9'", fs=5.8, color=CLD)
    route(ax, [(ix + 23.0, ys[6] + 3.0), (ix + 24.5, ys[6] + 3.0)], color=NEW, ls=(0, (3, 2)), lw=1.2)
    ax.text(ix + 23.75, ys[6] + 5.0, "13", fontsize=6.0, color="white", ha="center", va="center", zorder=10,
            weight="bold", bbox=dict(boxstyle="circle,pad=0.15", fc=NEW, ec="white", lw=0.8))

    # 外部依赖 + 已删 C3
    ex, ew = 141, 14
    note(ax, ex, 100.8, "外部依赖（属于别人）", fs=6.8, color=CLD, weight="bold")
    dropped(ax, ex, 92.0, ew, 6.6, "C3 帧缓存 + 取帧 ✕", None, fs=7.0)
    note(ax, ex + ew / 2, 89.6, "无 RTI 帧缓存依赖\n改为端侧随事件带裁剪图", fs=5.9, color=DOUBT, ha="center")
    box(ax, ex, ys[2] - 0.5, ew, bh + 1.0, "C8 大搜", "图搜 / 识物", ec=CLD, fs=7.8, sfs=6.0)
    box(ax, ex, ys[4] - 0.5, ew, bh + 1.0, "C5x 卡片库", "若独立部署则外挂", ec=CLD, fs=7.6, sfs=5.8,
        status="assume")
    box(ax, ex, ys[5] - 0.5, ew, bh + 1.0, "C7 AI 运营平台", "产品配置源", ec=CLD, fs=7.4, sfs=6.0)
    route(ax, [(ix + iw, ys[2] + 3.0), (ex, ys[2] + 3.0)], color=CLD, both=True, lw=1.1)
    route(ax, [(ix + iw, ys[4] + 3.0), (ex, ys[4] + 3.0)], color=CLD, ls=(0, (3, 2)), lw=1.0)
    route(ax, [(ix + iw, ys[5] + 3.0), (ex, ys[5] + 3.0)], color=CLD, both=True, lw=1.1)
    risk(ax, ex + 11.0, ys[2] + bh + 1.4, "R3")
    risk(ax, 87.2, r[4] + 9.2, "R2")

    # ---------------- 底部
    by, bhh = 15, 12.5
    box(ax, 2.3, by, 13.5, bhh, "B3' HiAI SDK", "OCR / 布局分析\n多类检测\n端内保留", ec=PERC, fs=8.0, sfs=6.2)
    dropped(ax, 16.6, by, 7.4, bhh, "1B/3B\n大模型", None, fs=6.8)
    box(ax, 26.5, by, 18.5, bhh, "B7 百科卡片页", "同一实体 ID\n卡片摘要来自卡片库", ec=CLD, status="new", fs=8.2,
        sfs=6.4)
    box(ax, 47, by, 18.5, bhh, "B8 对话", "带 entityId + 卡片内容\n追问不重认", ec=CLD, status="new", fs=8.2, sfs=6.4)
    box(ax, 67.5, by, 18.5, bhh, "B6 小艺 App 端", "看世界 / 主对话", ec=CLD, fs=8.2, sfs=6.4)
    dropped(ax, 89.5, by + 3.2, 28, bhh - 3.2, "B2 UG 感知服务 ✕", None, fs=8.4)
    note(ax, 103.5, by + 1.6, "本版不依赖稳定帧事件去调 HiAI 模型，\n稳定判定留在端侧", fs=6.0, color=DOUBT, ha="center")
    dropped(ax, 121, by + 3.2, 34, bhh - 3.2, "C6 分发服务（云）27B ✕", None, fs=8.4)
    note(ax, 138, by + 1.6, "本版 chips 由 hivision 云新接口直接产出，\n不经 27B 分发", fs=6.0, color=DOUBT, ha="center")

    route(ax, [(c1 + 6, r[5]), (c1 + 6, 33.0), (76.75, 33.0), (76.75, by + bhh)], color=VIS)
    route(ax, [(35.75, 33.0), (35.75, by + bhh)], color=VIS)
    route(ax, [(56.25, 33.0), (56.25, by + bhh)], color=VIS)
    ax.text(c1 + 6, 40.0, "12", fontsize=6.6, color="white", ha="center", va="center", zorder=10, weight="bold",
            bbox=dict(boxstyle="circle,pad=0.18", fc=VIS, ec="white", lw=0.8))
    note(ax, c1 + 7.6, 40.0, "卡片 / 对话 /\n看世界", fs=6.0, color=VIS)
    route(ax, [(c1, r[5] + 2.0), (23.8, r[5] + 2.0), (23.8, 105.5), (33.0, 105.5), (33.0, 109.3)], color=APP, lw=1.1)
    note(ax, 22.9, r[5] + 10.0, "其他应用", fs=6.0, color=APP, ha="right")
    route(ax, [(45, by + 6.2), (47, by + 6.2)], color=CLD, n=15, npos=(46.0, by + 8.6))

    # ---------------- 接口卡片
    kx, ky, kw, kh = 158, 13.5, 33, 93
    ax.add_patch(FancyBboxPatch((kx, ky), kw, kh, boxstyle="round,pad=0,rounding_size=0.8", fc="#FFFFFF", ec=NEW,
                                lw=1.6, zorder=2))
    ax.text(kx + 1.0, ky + kh - 1.8, "接口卡片 · visionUpgrade", fontsize=9, weight="bold", color=NEW, va="center",
            zorder=4)
    ax.text(kx + 1.0, ky + kh - 4.0, "与 petalSearch / serviceRecommend 并列", fontsize=6.3, color=MUTED, va="center",
            zorder=4)
    req = ("请求（端 → AS → hivision 云）\n"
           "eventName   : visionUpgrade\n"
           "receiver    : HIVISION\n"
           "auth        : ucs（沿用 BaseHiVisionModel）\n"
           "requestBody:\n"
           "  category  : 'visionUpgrade'\n"
           "  imageId   : <fileId>    // OBS 直传\n"
           "  photo     : <base64>    // 兜底，二选一\n"
           "  scene     : animal|plant|landmark\n"
           "  crop_box  : {width,center_x,center_y,height}\n"
           "  boxes     : [{left,top,width,height}]\n"
           "  targetId  : <端 target id>  // 幂等键\n"
           "  timestamp : <端时间戳>      // 同帧源\n"
           "  source    : 'vision'\n"
           "  + BaseCloudModel 公共字段（traceId…）")
    ax.text(kx + 1.0, ky + kh - 6.2, req, fontsize=5.6, family=MONO, color=INK, va="top", zorder=4, linespacing=1.32)
    resp = ("响应（云 → 端）\n"
            "result.entity : {entityId, name,\n"
            "                 topClass, confidence}\n"
            "result.card   : {entityId, name, alias[],\n"
            "                 category, brief,\n"
            "                 sections[], refImageUrl,\n"
            "                 sourceTag}\n"
            "result.chips[]:\n"
            "  chipId, chipType, entityId,\n"
            "  title, subTitle, iconUrl,\n"
            "  displayIndex, threshold,\n"
            "  commercialType, activityId,\n"
            "  recommendObjId, recommendExt,\n"
            "  jumpType: card|dialog|seeworld|app\n"
            "  jumpParams: {query,fileId,imageId,\n"
            "               entityId,bundleName}\n"
            "result.degrade: name_only|topclass_only|none")
    ax.text(kx + 1.0, ky + 68.6, resp, fontsize=5.6, family=MONO, color=INK, va="top", zorder=4, linespacing=1.32)
    ax.plot([kx + 1, kx + kw - 1], [ky + 70.0, ky + 70.0], color="#D1D5DB", lw=0.8, zorder=4)

    mx, my = kx + 1.0, ky + 38.5
    ax.plot([kx + 1, kx + kw - 1], [my + 9.0, my + 9.0], color="#D1D5DB", lw=0.8, zorder=4)
    ax.text(mx, my + 7.6, "字段映射 → 端侧既有 Chip 协议（可复用）", fontsize=6.3, weight="bold", color=VIS, zorder=4,
            va="center")
    pairs = [("commercialType", "Chip.commercialType"), ("activityId", "Chip.activityId"),
             ("recommendObjId", "Chip.recommendObjId"), ("recommendExt", "recommendExt.source")]
    for i, (a, b) in enumerate(pairs):
        yy = my + 5.4 - i * 1.75
        ax.text(mx + 0.2, yy, a, fontsize=5.6, family=MONO, color=INK, va="center", zorder=4)
        route(ax, [(mx + 11.8, yy), (mx + 15.8, yy)], color=VIS, lw=1.0)
        ax.text(mx + 16.3, yy, b, fontsize=5.6, family=MONO, color=VIS, va="center", zorder=4)
    note(ax, mx + 16.3, my - 1.9, "='OPERATE_CONFIG'|'SEARCH'", fs=5.4, color=VIS, family=MONO)

    ax.plot([kx + 1, kx + kw - 1], [ky + 31.0, ky + 31.0], color="#D1D5DB", lw=0.8, zorder=4)
    ax.text(mx, ky + 29.4, "上屏门槛", fontsize=6.4, weight="bold", color=DOUBT, va="center", zorder=4)
    ax.plot([kx + 1, kx + kw - 1], [ky + 19.0, ky + 19.0], color="#D1D5DB", lw=0.8, zorder=4)
    ax.text(mx, ky + 17.4, "显示分档（degrade）", fontsize=6.4, weight="bold", color=CLD, va="center", zorder=4)
    note(ax, mx, ky + 12.4, "高置信 → 标准名 + 一句简介（卡片库）\n中置信 → name_only，只显示标准名\n"
         "低置信 → topclass_only 或 none\nbrief 只来自卡片库，不透传图搜文案", fs=6.0, color=INK)
    note(ax, mx, ky + 25.4, "chips 为空 → 不出 chip\ndegrade='name_only' → 只显示标准名\n置信度低 / 建筑未命中 → degrade='none'",
         fs=6.0, color=INK)
    route(ax, [(ix + 11.5, ys[6]), (ix + 11.5, 36.0), (kx, 36.0)], color=NEW, ls=(0, (3, 2)), lw=1.0)
    note(ax, 145.5, 37.3, "返回体结构", fs=5.8, color=NEW, ha="center")

    # ---------------- 风险 + 图例
    risks = [
        ("R1 hivision 云承担编排", "cv + 图搜 + 运营三跳串联，与「云端能力分层」\n冲突；以后迁回分发服务（云）要再改一次接口"),
        ("R2 无云端帧缓存 / 取帧", "图片只能端侧随事件上传 → 上行每目标几十 KB；\n需限频 + 去重（targetId + timestamp 幂等）"),
        ("R3 三方原文不上屏", "云侧只回实体归一结果，brief 只取自卡片库，\n不透传图搜文案；sourceTag 是否上卡片待法务"),
        ("R4 兜底链路质量", "图搜未命中 → 不出 chip，需与产品对齐；若走 8B\nVLM 兜底，必须先由识别服务定名（图 3 思路 B）"),
    ]
    for i, (t, s) in enumerate(risks):
        x = 1 + i * 34.2
        box(ax, x, 1, 33.4, 11, "⚠ " + t, s, ec=DOUBT, fc="#FFF5F5", fs=8.0, sfs=6.2, lw=1.1)
    legend(ax, 138.5, 1, 52.5, 11, [
        (("badge", "NEW", NEW), "本版新增"),
        (("badge", "改造", VIS), "复用现网类 + 小改"),
        (("cross",), "本版删除（灰化 + 红 ✕）"),
        (("badge", "假设", ASSUME), "本地无代码"),
        (("line", INK, "-"), "实线：主链路 1→12、15"),
        (("line", INK, (0, (3, 2))), "虚线：13 回流 / 14 兜底"),
        (("fill", GREEN_BG, NEW), "hivision 云新接口容器"),
        (("badge", "⚠", DOUBT), "风险 R1–R4"),
    ], cols=2, fs=6.3, title_="图例")

    save(fig, "fig2_compromise_architecture.png")


if __name__ == "__main__":
    fig2()
