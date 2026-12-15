from vu_common import (ASSUME, CLD, DOUBT, INK, MUTED, NEW, PURPLE, TEAL, VIS, FancyArrowPatch, FancyBboxPatch, box,
                       canvas, note, plt, route, save, title)

W, H = 240, 150
MONO = ["DejaVu Sans Mono", "WenQuanYi Micro Hei"]
BLUE = CLD
OK, BAD, WARN = "#15803D", "#DC2626", "#D97706"
TINT = {"ok": "#DCFCE7", "bad": "#FEE2E2", "warn": "#FEF3C7", "mid": "#F1F5F9"}


def tw(text, fs, mono=False):
    w = 0.0
    for ch in text:
        if ord(ch) < 128:
            w += (0.6 if mono else 0.56) * fs / 7.2
        else:
            w += 1.0 * fs / 7.2
    return w


def pill(ax, x, y, text, kind, fs=6.6):
    col = {"ok": OK, "bad": BAD, "warn": WARN}[kind]
    w = tw(text, fs) + 1.6
    ax.add_patch(FancyBboxPatch((x, y - 1.05), w, 2.1, boxstyle="round,pad=0,rounding_size=0.9", fc=TINT[kind],
                                ec=col, lw=0.9, zorder=6))
    ax.text(x + 0.8, y, text, fontsize=fs, color=col, va="center", zorder=7, weight="bold")
    return w


def lane_frame(ax, y, h, color, fc, name, status):
    ax.add_patch(FancyBboxPatch((1, y), 238, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec=color, lw=1.6,
                                zorder=0))
    ax.add_patch(FancyBboxPatch((1.6, y + 0.6), 20.5, h - 1.2, boxstyle="round,pad=0,rounding_size=0.6", fc=color,
                                ec="none", zorder=1))
    ax.text(11.85, y + h / 2 + 2.6, name, fontsize=11, color="white", weight="bold", ha="center", va="center",
            zorder=2, linespacing=1.25)
    ax.text(11.85, y + h / 2 - 3.6, status, fontsize=6.8, color="white", ha="center", va="center", zorder=2,
            linespacing=1.3)


def tagbar(ax, y, items, x0=23.5):
    x = x0
    for text, kind in items:
        x += pill(ax, x, y, text, kind) + 0.8


def card(ax, x, y, w, h, head, lines, color, fs=5.5, hfs=7.4, hl=()):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.5", fc="#FFFFFF", ec=color, lw=1.1,
                                ls=(0, (3, 1.6)), zorder=3))
    ax.text(x + 0.8, y + h - 1.2, head, fontsize=hfs, color=INK, weight="bold", va="center", zorder=4)
    lh = fs * 1.32 / 7.2
    for i, ln in enumerate(lines):
        c = VIS if i in hl else INK
        ax.text(x + 0.8, y + h - 2.9 - i * lh, ln, fontsize=fs, family=MONO, color=c, va="center", zorder=4,
                weight="bold" if i in hl else "normal")


def ret_arrow(ax, x0, x1, y, color, ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=16, color=color, lw=2.4, ls=ls,
                                 shrinkA=0, shrinkB=0, zorder=5))


def fig3():
    fig, ax = canvas(W, H)
    title(ax, H, "图 3 · 百科推荐 chips · 三条既有通路 × 两种结果承载",
          "图注：本图三条是「chips 来源通路」；与图 2 的关系是「图 2 = 方案 3 的能力在 hivision 云内重做 + 去掉 UG / 分发服务（云）」")

    # 列头
    for x, w, t in ((1, 21.5, "链路"), (23.5, 64, "端侧入口 / 取图"), (89.5, 50, "云侧接口 / 服务"),
                    (141.5, 97.5, "回端形态（chips / 卡片 / 流式）")):
        ax.add_patch(FancyBboxPatch((x, 137.0), w, 3.2, boxstyle="round,pad=0,rounding_size=0.5", fc="#334155",
                                    ec="none", zorder=1))
        ax.text(x + w / 2, 138.6, t, fontsize=8.6, color="white", weight="bold", ha="center", va="center", zorder=2)

    # ================= 方案 1 看世界
    y0, hh = 113.0, 23.2
    lane_frame(ax, y0, hh, TEAL, "#EFF8F6", "方案 1\n看世界", "已实现\n最强流式能力")
    top = y0 + 13.2
    bh = 8.6
    box(ax, 23.5, top, 19.5, bh, "P1-1 视觉端取图", "定帧图 / 裁剪图\nVisionMainPage 定帧", ec=TEAL, fs=7.8, sfs=6.0)
    box(ax, 45.0, top, 19.5, bh, "P1-2 OBS 上传 → fileId", "getUploadUrlV3\n+ OBS 直传", ec=TEAL, fs=7.6, sfs=6.0)
    box(ax, 66.5, top, 21.0, bh, "P1-3 看世界会话（全双工）",
        "SeeWorldServiceAbility\nMultimodalClient\nbusinessName='seeWorld'", ec=TEAL, fs=7.3, sfs=5.8)
    route(ax, [(43.0, top + 4.3), (45.0, top + 4.3)], color=TEAL)
    route(ax, [(64.5, top + 4.3), (66.5, top + 4.3)], color=TEAL)
    note(ax, 23.8, y0 + 8.6, "可复用：全双工通道 + streamingText 增量渲染 + 看世界卡片布局\n要补：entityId 贯通、chips 场景化（百科 / 产品）",
         fs=6.4, color=TEAL)
    box(ax, 89.5, top, 24, bh, "P1-4 AS 转发（通道）", "messageName='seeTheWorld'\nreceiver='DM-WS'\nAudioImageDataCreator",
        ec=TEAL, fc="#E0F2EF", fs=7.4, sfs=5.8)
    box(ax, 115.5, top, 24, bh, "P1-6 多模对话（DM-WS）", "可挂 8B VLM 总结", ec=TEAL, fs=7.4, sfs=6.2,
        status="assume")
    route(ax, [(87.5, top + 4.3), (89.5, top + 4.3)], color=TEAL)
    route(ax, [(113.5, top + 4.3), (115.5, top + 4.3)], color=TEAL)
    card(ax, 89.5, y0 + 3.6, 50, 8.6, "P1-5 Payload", [
        "File/FileInfo{fileId,fileType,fileSize,",
        "  fileWidth,fileHeight,timeStamp}",
        "System/ClientContext{isSeeWorld:true,startMode,isSupportRTC}"], TEAL, fs=5.4)
    ret_arrow(ax, 139.5, 161.0, top + 4.3, TEAL)
    pill(ax, 145.0, top + 6.6, "流式", "ok", fs=7.2)
    note(ax, 150.25, top + 1.6, "streamingText 增量\n+ dialogPartialResult\nonStreamResult 实证", fs=5.9, color=TEAL,
         ha="center", va="top")
    box(ax, 161.0, y0 + 3.6, 37.5, 18.2, "P1-8 看世界技能卡片 / ChipsPayload",
        "ChatRecord（看世界技能卡类型）\nChipsPayload\n\n回端形态：对话里的卡片 + chips", ec=TEAL, fs=7.6, sfs=6.2)
    box(ax, 200.5, y0 + 3.6, 38, 18.2, "P1-9 卡片渲染 → 点 chip 继续对话",
        "isSeeWorldPage\nailayer/.../ChatItem · AbilityCard", ec=TEAL, fs=7.4, sfs=6.2)
    route(ax, [(198.5, y0 + 12.7), (200.5, y0 + 12.7)], color=TEAL)
    tagbar(ax, y0 + 1.7, [("✔ 原生流式 · 可多轮 · 卡片体系完备", "ok"), ("✘ 进入对话态才出结果，无法「贴着物体」出 chip", "bad"),
                          ("✘ 无 entityId，与卡片库 / 产品配置未打通", "bad")])

    # ================= 方案 2 主对话
    y0, hh = 87.0, 25.0
    lane_frame(ax, y0, hh, BLUE, "#EEF4FC", "方案 2\n主对话", "已实现\n实体上下文承载位已就绪")
    top = y0 + 15.0
    box(ax, 23.5, top, 17.5, bh, "P2-1 入口", "主对话「+ 图片 / 拍照」\n→ 带图提问\nKitModelMain", ec=BLUE, fs=7.8,
        sfs=5.9)
    card(ax, 43.0, top, 44.5, bh, "P2-2 上下文 OnAppMultiModalContext", [
        "{fileId, pageParseResult, selectArea,",
        " selectEntity, selectText, selectElementType}",
        "prepareOnAppMultiModalContext · 已有 selectEntity 承载位"], BLUE, fs=5.4, hl=(1,))
    route(ax, [(41.0, top + 4.3), (43.0, top + 4.3)], color=BLUE)
    card(ax, 23.5, y0 + 3.6, 64, 10.0, "P2-3 多图上传 File/MultiFileInfo  ·  prepareMultiImageContext", [
        "{fileId, fileType, fileSize, fileSha256, fileWidth,",
        " fileHeight, source, videoId, mediaType, ...}"], BLUE, fs=5.6)
    box(ax, 89.5, top, 24, bh, "P2-4 AS → DM-WS（通道）", "与看世界同一套 WSS\nMultimodalClient / WssEventTask", ec=BLUE,
        fc="#E3EDFA", fs=7.3, sfs=5.8)
    box(ax, 115.5, top, 24, bh, "P2-5 云端对话", "可插「识图 + 百科总结」技能", ec=BLUE, fs=7.6, sfs=6.0,
        status="assume")
    route(ax, [(87.5, top + 4.3), (89.5, top + 4.3)], color=BLUE)
    route(ax, [(113.5, top + 4.3), (115.5, top + 4.3)], color=BLUE)
    ax.add_patch(FancyBboxPatch((89.5, y0 + 3.6), 50, 10.0, boxstyle="round,pad=0,rounding_size=0.5", fc="#FFF7ED",
                                ec=VIS, lw=1.0, zorder=3))
    note(ax, 90.4, y0 + 8.6, "可复用：ChipsPayload 全套字段\n= 图 2「AI 运营平台 → chips 属性」的现成协议\n+ OnAppMultiModalContext 的实体上下文位",
         fs=6.4, color=VIS, weight="bold")
    ret_arrow(ax, 139.5, 159.5, top + 4.3, BLUE)
    pill(ax, 141.6, top + 6.6, "流式 markdown", "ok", fs=7.0)
    note(ax, 149.5, top + 1.6, "streamingText 增量\nmarkdown\n+ dialogPartialResult", fs=5.9, color=BLUE, ha="center",
         va="top")
    lines = ["ChipsPayload{chipsType, chipsList, activities, timeout,",
             "  abParams, displayStyle, rewriteQuery, isImageSendArea,",
             "  fileId, imageId}",
             "Chip{type, subType, content, icon,",
             "  commercialType, activityId, recommendObjId,",
             "  recommendExt{source:'SEARCH'|'OPERATE_CONFIG'|...},",
             "  agentSlotParam{fileId, queryContent}}",
             "common/aikitbase/base/bean/ui/ChipsPayload.ts"]
    card(ax, 159.5, y0 + 3.6, 53.5, 20.6, "P2-7 ChipsPayload / Chip（字段展开）", lines, BLUE, fs=5.5, hl=(4, 5))
    note(ax, 160.3, y0 + 4.9, "橙色 = 商业化 / 运营字段（图 2 可复用协议的证据）", fs=5.7, color=VIS)
    box(ax, 215, y0 + 3.6, 23.5, 20.6, "P2-8 对话卡片 / chips 渲染",
        "点 chip 带 fileId / query\n再提问\n\nailayer/.../chatItem", ec=BLUE, fs=7.4, sfs=6.0)
    route(ax, [(213.0, y0 + 13.9), (215, y0 + 13.9)], color=BLUE)
    tagbar(ax, y0 + 1.7, [("✔ 成熟度最高 · 流式 markdown · chips 协议已含商业化 / 运营配置字段", "ok"),
                          ("✘ 入口是「用户发起对话」，不是相机实时", "bad"), ("✘ chips 需云端按场景定制，百科类尚未配置", "bad")])

    # ================= 方案 3 UG + 分发
    y0, hh = 62.5, 23.5
    lane_frame(ax, y0, hh, PURPLE, "#F6F0FC", "方案 3\nUG + 分发", "设计目标态\n代码仅半套")
    ax.text(130, y0 + hh / 2 + 1.0, "存疑", fontsize=78, color="#6B7280", alpha=0.14, ha="center", va="center",
            rotation=8, zorder=1, weight="bold")
    top = y0 + 13.5
    box(ax, 23.5, top, 17.5, bh, "P3-1 定帧 / 稳定帧事件", "归一化框 + targetId\n事件协议需新建", ec=PURPLE, fs=7.2, sfs=5.9,
        status="new")
    box(ax, 43.0, top, 20.5, bh, "P3-2 UG：感知服务", "基于稳定帧事件\n调 HiAI 模型 · 本地无代码", ec=PURPLE, fs=7.6, sfs=5.9,
        status="assume")
    box(ax, 65.5, top, 22.0, bh, "P3-3 HiAI + AR Engine", "二维码 / OCR（实证）· 1B·3B（假设）\nAR Engine 灌流：空间感知 + 定位跟踪",
        ec="#43AA8B", fs=7.4, sfs=5.6, ls=(0, (4, 2.5)))
    route(ax, [(41.0, top + 4.3), (43.0, top + 4.3)], color=PURPLE)
    route(ax, [(63.5, top + 4.3), (65.5, top + 4.3)], color=PURPLE)
    box(ax, 43.0, y0 + 3.6, 44.5, 8.0, "P3-4 分发服务（端）：Chips 匹配 + 服务分发",
        "AiDispatch / AiDataService（RPC）实证；「chips 匹配」实际由\nChipDataSource + CloudChipsCreator + chipsMlp 分担", ec=PURPLE,
        fs=7.4, sfs=5.7)
    route(ax, [(76.5, top), (76.5, y0 + 11.6)], color=PURPLE)
    box(ax, 89.5, top, 50, bh, "P3-5 分发服务（云）· 27B · 1.5s · 3 chips + chips 配置",
        "本地无代码；据反馈「当前不支持流式模型结果直接下端」", ec=DOUBT, fs=7.4, sfs=6.0, status=("assume", "doubt"))
    route(ax, [(87.5, y0 + 7.6), (88.5, y0 + 7.6), (88.5, top + 2.0), (89.5, top + 2.0)], color=PURPLE, both=True)
    ax.add_patch(FancyBboxPatch((89.5, y0 + 3.6), 50, 8.0, boxstyle="round,pad=0,rounding_size=0.5", fc="#FEF2F2",
                                ec=DOUBT, lw=1.0, zorder=3))
    note(ax, 90.4, y0 + 7.6, "分发服务（云）是否支持流式模型结果直接下端——存疑，需云端确认；\n若不支持，方案 3 的 chips 只能整包回，"
         "端侧体验退化为「等结果」", fs=6.2, color=DOUBT, weight="bold")
    ret_arrow(ax, 139.5, 161.0, top + 4.3, DOUBT, ls=(0, (4, 2.5)))
    pill(ax, 141.8, top + 6.6, "整包 / 无流式 ⚠", "bad", fs=6.8)
    note(ax, 150.25, top + 1.6, "P3-6 chips 整包下发\n（无增量，与 P1-7 /\nP2-6 的流式对比）", fs=5.8, color=DOUBT,
         ha="center", va="top")
    box(ax, 161.0, y0 + 3.6, 37.5, 18.4, "P3-7 chips 渲染", "→ 拉起对话 / 看世界 / 其他应用\nChipActionDispatcher",
        ec=PURPLE, fs=7.8, sfs=6.2)
    ax.add_patch(FancyBboxPatch((200.5, y0 + 3.6), 38, 18.4, boxstyle="round,pad=0,rounding_size=0.5", fc="#FFFBEB",
                                ec=WARN, lw=1.0, zorder=3))
    note(ax, 201.4, y0 + 12.8, "⚠ 节奏冲突\n27B 1.5s+ 与「300~500ms 触发」\n不匹配；整包回 → 端侧无法\n增量渲染，与实时 chip 冲突",
         fs=6.3, color=WARN, weight="bold")
    tagbar(ax, y0 + 1.7, [("✔ 唯一能「贴物体 + 事件驱动 + 运营配置」的形态", "ok"),
                          ("✘ 三段（UG / HiAI 大模型 / 分发服务云）本地无代码", "bad"),
                          ("⚠ 流式能力存疑：27B 结果整包回", "warn"), ("⚠ 27B 1.5s 与 300~500ms 触发节奏不匹配", "warn")])

    # ================= 中部：两种承载思路
    my, mh = 33.0, 28.0
    ax.add_patch(FancyBboxPatch((1, my), 118, mh, boxstyle="round,pad=0,rounding_size=0.8", fc="#FFF8F8", ec=BAD,
                                lw=1.5, zorder=0))
    ax.text(2.2, my + mh - 1.8, "思路 A · 图搜相似图 + 文字结果 + 实体卡片（撑不起产品开域）", fontsize=9.4, weight="bold",
            color=BAD, va="center")
    code_a = ["图/裁剪图 → AS → eventName='visualsearch'（receiver='MULTISERP'）",
              "  请求：image(base64) + extra_info{action:'highlight', boxs}",
              "        + source('hitouch'|'scan'|'circle')",
              "  响应：{ ret, message, onlineAnalysis:{ url } }   ← 只有 url！",
              "  ├─ UIExtension(bundleName='com.huawei.hmsapp.hisearch',",
              "  │    abilityName='CeliaSearchUIExtAbility',",
              "  │    parameters{udmfKey(裁剪图经UDMF), imageWidth/Height,",
              "  │      searchList{list,selectedIndex,searchType,actionType}})",
              "  └─ H5（onlineAnalysis.url，encodeURI）",
              "→ 相似图 + 文字结果页由「大搜的 H5 / UIExtension」持有",
              "→ 端侧只能在结果页外面再挂一张「实体卡片」"]
    for i, ln in enumerate(code_a):
        ax.text(2.4, my + mh - 4.6 - i * 1.32, ln, fontsize=6.0, family=MONO, color=BAD if i in (3,) else INK,
                va="center", zorder=4, weight="bold" if i == 3 else "normal")
    rows_a = [("✘ 无法开域", "结果页 UI 不在小艺手上，插不进产品 chip / 商业化位", "bad"),
              ("✘ 无结构化字段", "VisionSearchDetectModel.convertResult() 只取\nret / message / url，拿不到实体 ID / 上位类 / 简介", "bad"),
              ("✘ 无法打点回流", "曝光 / 点击发生在三方页面，运营数据拿不到", "bad"),
              ("△ 可做的事", "作为兜底 / 降级：结果页外侧挂一张卡片库渲染的\n实体卡（点开进小艺卡片页）", "warn"),
              ("代码锚点", "visionkit/model/visionSearch/VisionSearchDetectModel.ets\nimageoverlay/.../VisionSearchExplorer.ets", "mid")]
    tx, ty = 64.5, my + mh - 4.0
    for i, (k, v, kind) in enumerate(rows_a):
        yy = ty - i * 4.5
        ax.add_patch(FancyBboxPatch((tx, yy - 2.0), 53.5, 4.0, boxstyle="round,pad=0,rounding_size=0.3",
                                    fc=TINT[kind], ec="none", zorder=2))
        ax.text(tx + 0.6, yy, k, fontsize=6.6, weight="bold", color={"bad": BAD, "warn": WARN, "mid": INK}[kind],
                va="center", zorder=4)
        ax.text(tx + 12.6, yy, v, fontsize=5.8, color=INK, va="center", zorder=4, linespacing=1.25)
    ax.add_patch(FancyBboxPatch((2.2, my + 0.8), 60.5, 4.6, boxstyle="round,pad=0,rounding_size=0.4", fc="#FEE2E2",
                                ec=BAD, lw=1.0, zorder=3))
    note(ax, 3.0, my + 3.1, "判定①  convertResult() 只取 url（ret / message / onlineAnalysis.url）\n"
         "判定②  结果页由 com.huawei.hmsapp.hisearch（CeliaSearchUIExtAbility / H5）承载", fs=6.2, color=BAD,
         weight="bold")

    bx0 = 121
    ax.add_patch(FancyBboxPatch((bx0, my), 118, mh, boxstyle="round,pad=0,rounding_size=0.8", fc="#F3FBF5", ec=OK,
                                lw=1.5, zorder=0))
    ax.text(bx0 + 1.2, my + mh - 1.8, "思路 B · 对接 8B VLM 总结（可开域，需治理幻觉）", fontsize=9.4, weight="bold", color=OK,
            va="center")
    steps = [("裁剪图 / fileId", "端侧上传"), ("识别服务先「定名」", "entityId + 上位类\n+ 置信度"),
             ("8B VLM 只「写内容」", "brief（限字数）\nsellingPoints[] · sections[]"),
             ("合并实体卡片库", "库里有的以库为准\n库外走兜底"), ("AI 运营平台挂产品配置", "→ chips 组装\n→ 回端 chips + 卡片")]
    sw, sg = 21.4, 2.0
    for i, (t, s) in enumerate(steps):
        sx = bx0 + 1.2 + i * (sw + sg)
        box(ax, sx, my + 15.2, sw, 8.2, t, s, ec=OK if i != 2 else NEW, fs=7.0, sfs=5.8, lw=1.6 if i == 2 else 1.2)
        if i:
            route(ax, [(sx - sg, my + 19.3), (sx, my + 19.3)], color=OK)
    rows_b = [("✔ 可开域", "字段自控，chip 可挂产品 / 商品 / 服务；可打点", "ok"),
              ("✔ 可控时延", "单次生成，无 27B 多候选开销", "ok"),
              ("⚠ 成本", "在线生成按 QPS 计费 → 建议「离线批量写库 + 在线只兜底」", "warn"),
              ("代码锚点", "端侧仅 cvQuery / cvQueryV3（category:'cvIdentify'）与对话 streamingText\n可作链路参考；VLM 本体云侧无代码【假设】", "mid")]
    for i, (k, v, kind) in enumerate(rows_b):
        yy = my + 12.6 - i * 3.3
        ax.add_patch(FancyBboxPatch((bx0 + 1.2, yy - 1.5), 56.5, 3.0, boxstyle="round,pad=0,rounding_size=0.3",
                                    fc=TINT[kind], ec="none", zorder=2))
        ax.text(bx0 + 1.8, yy, k, fontsize=6.4, weight="bold", color={"ok": OK, "warn": WARN, "mid": INK}[kind],
                va="center", zorder=4)
        ax.text(bx0 + 11.0, yy, v, fontsize=5.6, color=INK, va="center", zorder=4, linespacing=1.2)
    hx = bx0 + 59.5
    ax.add_patch(FancyBboxPatch((hx, my + 0.8), 57.3, 13.4, boxstyle="round,pad=0,rounding_size=0.5", fc="#FFFBEB",
                                ec=WARN, lw=1.4, zorder=2))
    ax.text(hx + 0.8, my + 12.7, "⚠ 幻觉风险 → 三条硬约束", fontsize=7.6, weight="bold", color=WARN, va="center", zorder=4)
    note(ax, hx + 0.8, my + 10.6, "前期实测：chips 与卡片说成两种植物；chips 上写「可食用」", fs=5.9, color=MUTED)
    for i, t in enumerate(["① 名字必须由识别服务确认，不许模型定名", "② 结果按 entityId 缓存，chips / 卡片 / 对话三处共用",
                           "③「能不能吃 / 有没有毒」不在兜底里生成"]):
        note(ax, hx + 1.2, my + 8.0 - i * 2.4, t, fs=6.7, color=INK, weight="bold")

    # ================= 底部矩阵
    ax.text(1.5, 31.4, "对比矩阵", fontsize=9, weight="bold", color=INK, va="center")
    cols = ["维度", "方案1 看世界", "方案2 主对话", "方案3 UG+分发", "承载A 图搜URL", "承载B 8B VLM"]
    rows = [
        ("代码成熟度", [("高", "ok"), ("高", "ok"), ("端半套 / 云无码", "warn"), ("高（但只有 url）", "warn"), ("无（云侧）", "bad")]),
        ("流式", [("✔ streamingText", "ok"), ("✔ streamingText / dialogPartialResult", "ok"), ("⚠ 存疑（整包）", "warn"),
                ("✘", "bad"), ("✔ 单次生成可流式吐字", "ok")]),
        ("贴物体出 chip", [("✘", "bad"), ("✘", "bad"), ("✔", "ok"), ("✘", "bad"), ("依赖前置识别", "warn")]),
        ("产品开域", [("中", "warn"), ("中", "warn"), ("✔", "ok"), ("✘", "bad"), ("✔", "ok")]),
        ("实体 ID 贯通", [("✘ 缺", "bad"), ("△ 有承载位", "warn"), ("设计上有", "warn"), ("✘", "bad"), ("✔ 由识别服务给", "ok")]),
        ("时延", [("秒级", "mid"), ("秒级", "mid"), ("1.5s+（27B）", "warn"), ("快但只出页面", "warn"), ("数百 ms ~ 秒级", "mid")]),
        ("建库依赖", [("无", "mid"), ("无", "mid"), ("有", "mid"), ("有", "mid"), ("有（+ 生成流水线）", "warn")]),
        ("主要缺口", [("入口是对话", "bad"), ("入口是用户发起", "bad"), ("UG / 27B / 流式三处不确定", "bad"), ("结果页不归我", "bad"),
                  ("幻觉治理", "warn")]),
    ]
    mx0, cw0, cwn, rh = 1, 18, 29.2, 3.15
    ytop = 29.6
    for j, c in enumerate(cols):
        x = mx0 if j == 0 else mx0 + cw0 + (j - 1) * cwn
        w = cw0 if j == 0 else cwn
        ax.add_patch(plt.Rectangle((x, ytop - rh), w, rh, fc="#334155", ec="white", lw=0.8, zorder=2))
        ax.text(x + w / 2, ytop - rh / 2, c, fontsize=7.0, color="white", weight="bold", ha="center", va="center",
                zorder=3)
    for i, (dim, cells) in enumerate(rows):
        yy = ytop - rh * (i + 2)
        ax.add_patch(plt.Rectangle((mx0, yy), cw0, rh, fc="#E2E8F0", ec="white", lw=0.8, zorder=2))
        ax.text(mx0 + cw0 / 2, yy + rh / 2, dim, fontsize=6.8, color=INK, weight="bold", ha="center", va="center",
                zorder=3)
        for j, (t, kind) in enumerate(cells):
            x = mx0 + cw0 + j * cwn
            ax.add_patch(plt.Rectangle((x, yy), cwn, rh, fc=TINT[kind], ec="white", lw=0.8, zorder=2))
            ax.text(x + cwn / 2, yy + rh / 2, t, fontsize=6.2,
                    color={"ok": OK, "bad": BAD, "warn": "#92400E", "mid": INK}[kind], ha="center", va="center",
                    zorder=3)

    # ================= 结论卡
    kx, kw = 167, 72
    ax.add_patch(FancyBboxPatch((kx, 1), kw, 31.0, boxstyle="round,pad=0,rounding_size=0.8", fc="#FFFFFF", ec="#334155",
                                lw=1.6, zorder=2))
    ax.text(kx + 1.2, 30.2, "结论与推荐顺序", fontsize=9.4, weight="bold", color=INK, va="center", zorder=4)
    concl = [
        ("短期", OK, "方案 2（主对话）承载点开后的百科内容 + 思路 B（8B VLM\n+ 卡片库）产出结构化字段；ChipsPayload 与\nOnAppMultiModalContext 已就绪，改造量最小"),
        ("目标态", PURPLE, "方案 3 才是「贴物体出 chip」的正解，但被流式能力（存疑）\n+ UG / HiAI / 27B 无码卡住 → 需要云端给明确结论"),
        ("过渡", NEW, "图 2 妥协版：方案 3 的编排搬进 hivision 云新接口，绕开 UG 与\n分发服务（云），裁剪图 + fileId 替代 RTI 取帧，先跑通闭环"),
        ("兜底", BAD, "思路 A（图搜 URL）只做兜底：结果页在别人手里，永远撑不起\n开域诉求；不要把主链路押在它上面"),
    ]
    yy = 27.6
    for i, (tag, col, txt) in enumerate(concl):
        ax.text(kx + 1.4, yy - 0.2, f"{i + 1}", fontsize=7, color="white", ha="center", va="center", zorder=5,
                weight="bold", bbox=dict(boxstyle="circle,pad=0.2", fc=col, ec="none"))
        ax.text(kx + 3.0, yy - 0.2, tag, fontsize=7.6, color=col, weight="bold", va="center", zorder=5)
        ax.text(kx + 10.0, yy + 0.6, txt, fontsize=6.2, color=INK, va="top", zorder=5, linespacing=1.3)
        yy -= 7.0 if i == 0 else 6.2

    save(fig, "fig3_encyclopedia_multi_path.png")


if __name__ == "__main__":
    fig3()
