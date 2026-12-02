# 小艺 Camera Tab（UEC）感知方案 · 评审 PPT

- **文件**：`小艺CameraTab_UEC感知方案_评审.pptx`（11 页）
- **生成脚本**：`build_xiaoyi_camera_uec_ppt.py`
- **配套文档**：`xiaoyi-camera-uec-preview-depth-architecture.md`（含完整接口清单与争议点 A～N）

## 页结构
1. 封面
2. 背景与目标
3. 总体架构
4. 关键设计 ①：预览流获取与三路分发
5. 关键设计 ②：稳定帧门控 → 感知 → 模型
6. 关键设计 ③：点击拍摄 RGB + 深度
7. 接口清单
8. 风险与应对
9. 待评审决策点
10. 推进与验证计划
11. 结论与请求

---

# 小艺视觉升级 · 百科推荐方案评审 PPT

- **文件**：`小艺视觉升级_百科推荐方案评审.pptx`（17 页）
- **生成脚本**：`build_xiaoyi_vision_encyclopedia_review_ppt.py`（架构图取自 `../docs/diagrams/vision_upgrade/`）
- **配套文档**：`../docs/xiaoyi-vision-chips-scheme.md`、`../docs/xiaoyi-vision-upgrade-diagrams.md`

## 页结构
1. 封面
2. 背景与目标体验
3. 业界调研（Apple / Google Lens / Seek / Search Live / 灵光 / 本方案）
4. 现状：已有资产与缺口
5. 问题：要解决的五件事
6. 设计原则与触发去重
7. 方案全景：四条候选链路对比
8. 建议方案（目标态）：图 1 目标版
9. 建议方案（过渡主线）：图 2 妥协版
10. 图 3 百科推荐多链路
11. 卡片内容方案 A–D（建议 C）
12. 关键机制：取帧、上图与一致性
13. 建议路线：短期 → 过渡 → 目标态
14. 评审点（一）：路线与云侧
15. 评审点（二）：内容、法务与产品
16. 风险与应对
17. 结论与请求

---

# 小艺应用分身 · 平台架构 PPT

- **主文件**：`小艺应用分身_平台架构.pptx`（7 页精简版）
- **生成脚本**：`build_xiaoyi_avatar_ppt.py`
- **旧版**：`应用记忆对接小艺_方案架构.pptx`（可忽略）

## 页结构
1. 封面
2. 分身模型（资产包 + 独立会话）
3. Skill Tag Channel 运行时
4. 隔离（应用×设备）+ 一键接入
5. 记忆回流/摘要 + Habit API Schema & 性能
6. 公共 Skill 边界原则
7. 总览一页纸 / 拍板结论
