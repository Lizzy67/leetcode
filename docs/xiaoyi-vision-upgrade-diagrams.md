# 小艺视觉升级 · 架构图

每张图有三种格式，都在 `docs/diagrams/vision_upgrade/`：

| 图 | 可编辑 HTML | SVG（文字未转曲） | PNG |
|---|---|---|---|
| 图 1 · 目标版系统架构 | `fig1_target_architecture.html` | `fig1_target_architecture.svg` | `fig1_target_architecture.png` |
| 图 2 · 妥协版系统架构 | `fig2_compromise_architecture.html` | `fig2_compromise_architecture.svg` | `fig2_compromise_architecture.png` |
| 图 3 · 百科推荐多链路方案详解 | `fig3_encyclopedia_multi_path.html` | `fig3_encyclopedia_multi_path.svg` | `fig3_encyclopedia_multi_path.png` |
| 图 4 · 推荐 chips 链路时序 | `fig4_capture_recommend_sequence.html` | `fig4_capture_recommend_sequence.svg` | `fig4_capture_recommend_sequence.png` |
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

## 图 4 · 小艺视觉升级 · 推荐 chips 链路时序

- **端侧**：小艺视觉端（含帧采集）调所有端模，HiAI 新主体检测（YOLO + 主体检测）出粗分类和主体框；targetId 交给 AREngine 跟踪去重。
- **分流**：二维码端上调 ScanKit 识别后弹 chip；身份证、表格端上直接弹 chips；Others + 框同时发两个事件。
  - 事件 A：走看世界链路取百科结果，见图 5。
  - 事件 B：交给 UG / 分发服务上云，分发服务（云）按端时间戳从 MPS 取帧，调 8B 模型（方长磊）和 AIGC 大模型（方荣杰）出单 / 多 chips。
- **图片来源**：视频流经看世界链路（RTI 编码）上云进 MPS，端只上报端时间戳，端侧情景感知不上传图片。
- **回调**：视觉端注册 service，分发服务有 chips 结果后回调弹出；百科 chip 和推荐 chips 按 targetId 合并，贴物体上屏。

![图 4 推荐 chips 链路](diagrams/vision_upgrade/fig4_capture_recommend_sequence.png)

待确认：

- **Q1**：targetId 由谁分配（HiAI 检测结果、视觉端，还是 AREngine 起跟踪时）；目标丢失后重新出现是否换新 id。
- **Q2**：分发服务（云）怎么按端时间戳从 MPS 取帧：和看世界 DM 是否同一套取帧接口、权限。
- **Q3**：8B 和 AIGC 大模型是都调再合并，还是按场景选一个；各自时延。
- **Q4**：同一 targetId 上百科 chip 和推荐 chips 先后到达时怎么合并：出几颗、什么顺序、先到先出还是等齐。

## 图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）

百科搜索不走推荐系统（云），单独成图。

- **端侧**：视觉端调 HiAI 新主体检测（YOLO + 主体检测），出粗分类和主体框；targetId 交给 AREngine 跟踪，按 targetId 去重。二维码、身份证、表格端上直出 chip，二维码先调 ScanKit 识别再弹 chip。
- **风控**：DM 调用两次，取到图片后先过图片风控，8B 生成的结果再过风控，都通过才下发。
- **事件 A（Others + 框）**：走小艺看世界视频流链路（RTI 编码上云，仅视频流，不开全双工、不涉及语音）。端上报「端时间戳 + 场景标识（小艺视觉升级）+ 主体框 + targetId」，DM 按时间戳从 MPS 取对应帧送大搜图片搜索，文字结果连同图片送 8B 模型出百科结果，经看世界下行带 targetId 和实体 ID 下发；端上按 targetId 取 AREngine 当前跟踪框，chip 贴物体上屏。

和图 4 推荐链路共用视觉端、HiAI、ScanKit、AREngine、MPS、8B 模型（图上标「共用」）；云侧事件 A 走看世界 DM、大搜和风控，事件 B 走 UG / 分发服务和 AIGC 大模型，所以分开画。

![图 5 百科搜索链路](diagrams/vision_upgrade/fig5_encyclopedia_search_sequence.png)

已定：

- MPS 帧时间戳就是 RTI 编码上云时的端时间戳，和视觉端上报的时间戳相近；取帧容差联调时再调。
- 上报带主体框和 targetId；targetId 同时交给 AREngine 跟踪，按 targetId 去重。
- 8B 输入为大搜文字结果 + 图片，改写后的内容可以直接上屏。
- 结果走看世界下行，下发带实体 ID，供卡片和后续对话复用。
- 风控由 DM 调用：图片风控和生成结果风控，任一拦截则不出百科 chip。

待确认：

- **Q1**：targetId 由谁分配（HiAI 检测结果、视觉端，还是 AREngine 起跟踪时）；目标丢失后重新出现是否换新 id。
- **Q2**：两次风控各自的时延；结果被拦截时是不出，还是退到只显示上位类。
- **Q3**：推荐链路（图 4）的 chips 是否也过风控：不经过 DM，由分发服务（云）调用还是另走一套。
