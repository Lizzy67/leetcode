# 小艺视觉升级 · 架构图

每张图有三种格式，都在 `docs/diagrams/vision_upgrade/`：

| 图 | 可编辑 HTML | SVG（文字未转曲） | PNG |
|---|---|---|---|
| 图 1 · 目标版系统架构 | `fig1_target_architecture.html` | `fig1_target_architecture.svg` | `fig1_target_architecture.png` |
| 图 2 · 妥协版系统架构 | `fig2_compromise_architecture.html` | `fig2_compromise_architecture.svg` | `fig2_compromise_architecture.png` |
| 图 3 · 百科推荐多链路方案详解 | `fig3_encyclopedia_multi_path.html` | `fig3_encyclopedia_multi_path.svg` | `fig3_encyclopedia_multi_path.png` |
| 图 4 · 相机帧采集与推荐系统端云时序 | `fig4_capture_recommend_sequence.html` | `fig4_capture_recommend_sequence.svg` | `fig4_capture_recommend_sequence.png` |
| 图 5 · 百科搜索链路时序（样图） | `fig5_encyclopedia_search_sequence.html` | `fig5_encyclopedia_search_sequence.svg` | `fig5_encyclopedia_search_sequence.png` |

## 编辑 HTML

下载 HTML 后用 Chrome / Edge 打开（单文件，不联网也能用）：

- **改文字**（默认模式）：点任意文字直接改。Enter 确认，Shift+Enter 换行，清空后确认即删除该行。
- **移动 / 框选**：点选元素（Shift 多选）后拖动；在空白处或按住 Ctrl 拖框，可以把一个模块的框、文字、角标一起选中再拖。方向键微调，Delete 删除。
- **加文字**：在画布上点一下新建一行。
- **撤销**：Ctrl+Z。
- **保存 HTML**：下载包含修改的新 HTML，下次打开继续改。也可以导出 SVG / PNG。

连线不会跟着模块自动走，挪动模块后要单独挪线。

## 用 SVG 在其他工具里改

SVG 里的文字是真文本，可以导入 PowerPoint（插入 → 图片 → SVG，右键「转换为形状」后可逐个改）、Figma、draw.io。

## 重新生成

脚本在 `artifacts/vision_upgrade/`：先跑 `fig1.py`～`fig5.py`（图 4、图 5 的时序画法在 `seqdiag.py`）（输出 PNG + SVG），再跑 `build_html.py` 生成 HTML。

## 图 1 · 目标版系统架构

![图 1 目标版](diagrams/vision_upgrade/fig1_target_architecture.png)

## 图 2 · 妥协版系统架构（hivision 云新接口「小艺视觉升级」）

![图 2 妥协版](diagrams/vision_upgrade/fig2_compromise_architecture.png)

## 图 3 · 百科推荐多链路方案详解

![图 3 多链路](diagrams/vision_upgrade/fig3_encyclopedia_multi_path.png)

## 图 4 · 小艺视觉相机帧采集与推荐系统 · 端云时序

按「整体架构：小艺视觉相机帧采集与推荐系统」原图的编号（0、①～⑤、阶段 1 / 2）展开成时序。右栏是原图右下角的五个关键问题（Q1～Q5）和建议，以及与当前 chips 方案一致（C1～C4）和有差异（D1～D4）的地方。

![图 4 端云时序](diagrams/vision_upgrade/fig4_capture_recommend_sequence.png)

与当前方案的差异：

- **D1**：百科文字来自「图检索 + 模型生成」，没有实体 ID 和卡片库，chip、卡片、对话可能各说各的。建议搜索只认实体，文字取卡片库。
- **D2**：27B 约 1.5s，对不上 300–500ms 的触发节奏。建议 27B 只出话题 chips 和点开后的对话，不挡百科 chip。
- **D3**：返回的 chips 没带 target id 和主体框，chip 无法贴物体、无法按目标去重。建议推荐结果回带 target id。
- **D4**：③ 的结果先回端，再由端发阶段 2 请求，多一次端云往返。建议云侧理解完成后在云内直接串到推荐系统。

同一时序的 Mermaid 版本，便于在支持 Mermaid 的文档工具里直接改文字：

```mermaid
sequenceDiagram
    autonumber
    participant UI as 相机小艺（视觉端 UI）
    participant CAP as 帧采集（定帧 / 稳帧）
    participant EP as 端侧情景感知（含 ② 端侧理解）
    participant ED as 分发端侧（推荐）
    participant MPS as MPS 存储（OBS / SFS）
    participant CP as 云侧情景感知
    participant V8 as 理解分析 VLM 8B
    participant RS as 推荐系统（云）
    participant KB as 搜索知识（百科 · 图检索）
    participant V27 as VLM 27B

    UI->>CAP: 0 进入相机小艺，起预览、开始推荐
    CAP->>CAP: 定帧 / 预览稳定性检测（Q1）
    par 上图
        CAP->>MPS: 0 采集图片 → 云：RTT 通道上传（Q1）
        MPS-->>CAP: 存储 id（fileId）
    and 阶段 1：不带图
        CAP->>EP: ① 上报采集结果：端 / 云图握手标识（Q1）
        EP->>EP: ② 端侧理解（可选）：分类 / 实体提取 / 主体坐标（Q5）
        EP->>ED: ④ 感知上报：理解结果
        ED->>RS: 阶段 1 推荐请求：分类 + 主体坐标（不带图）
        RS->>RS: 主要特征 / 规则匹配
        RS-->>ED: 技能 chips（D3）
        ED->>UI: 第一批 chips 上屏（Q4）
    end
    CAP->>EP: 上图完成：握手标识 ↔ fileId
    opt 云侧理解（可选）
        EP->>CP: ③ 云侧理解请求：握手标识 + fileId
        CP->>MPS: 读取图片（按 fileId）（Q2）
        MPS-->>CP: 图片
        CP->>V8: 分类 / 实体信息提取
        V8-->>CP: 分类 + 实体 + 置信度
        CP-->>EP: 返回上传结果 + 感知理解结果（D4）
    end
    EP->>ED: ⑤ 感知上报：上传图结果（fileId）+ 理解结果
    ED->>RS: 阶段 2 推荐请求：带图标识（fileId）（D4）
    opt 百科
        RS->>KB: 图检索（依据分类）（Q3）
        KB-->>RS: 百科知识（D1）
    end
    opt 话题
        RS->>V27: 复杂理解 / 话题生成（D2）
        V27-->>RS: 话题
    end
    RS->>RS: 阶段 2：更贴业务的模型理解，组装 chips
    RS-->>ED: 技能 chips + 话题 chips（含百科）（D3）
    ED->>UI: 第二批 chips 上屏 / 补全（Q4）
```

## 图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）

百科搜索不走推荐系统（云），单独成图。

- **端侧**：HiAI 小模型（YOLO + 主体检测）出粗分类和主体框；targetId 交给 AREngine 跟踪，按 targetId 去重。二维码、身份证、表格端上直出 chip，二维码先调 ScanKit 识别再弹 chip。
- **百科类**：走小艺看世界视频流链路（RTI 编码上云，仅视频流，不开全双工、不涉及语音）。端上报「端时间戳 + 场景标识（小艺视觉升级）+ 主体框 + targetId」，DM 按时间戳从 MPS 取对应帧送大搜图片搜索，文字结果再送 8B 模型出百科结果，带 targetId 下发；端上按 targetId 取 AREngine 当前跟踪框，chip 贴物体上屏。

和图 4 推荐链路共用的只有小艺视觉端、MPS、8B 模型三个模块（图上标「共用」），其余模块都不同，所以分开画。

![图 5 百科搜索链路](diagrams/vision_upgrade/fig5_encyclopedia_search_sequence.png)

已定：

- MPS 帧时间戳就是 RTI 编码上云时的端时间戳，和视觉端上报的时间戳相近；取帧容差联调时再调。
- 上报带主体框和 targetId；targetId 同时交给 AREngine 跟踪，按 targetId 去重。

待确认：

- **Q1**：8B 只吃大搜文字，还是文字 + 图片；8B 改写三方文字后上屏要过法务（此前结论是三方原文不上屏）。
- **Q2**：结果走看世界下行，还是另走通道；下发是否带实体 ID，供卡片和后续对话复用。
- **Q3**：targetId 由谁分配（HiAI 检测结果、视觉端，还是 AREngine 起跟踪时）；目标丢失后重新出现是否换新 id。
