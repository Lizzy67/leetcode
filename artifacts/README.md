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

- **文件**：`小艺视觉升级_百科推荐方案评审.pptx`（16 页）
- **生成脚本**：`build_xiaoyi_vision_encyclopedia_review_ppt.py`（架构图取自 `../docs/视觉chips/diagrams/vision_upgrade/`）
- **配套文档**：`../docs/视觉chips/xiaoyi-vision-chips-scheme.md`、`../docs/视觉chips/xiaoyi-vision-upgrade-diagrams.md`

## 页结构
1. 封面
2. 背景与目标体验
3. 业界调研（Apple / Google Lens / Seek / Search Live / 灵光 / 本方案）
4. 现状：已有资产与缺口
5. 问题：要解决的五件事
6. 设计原则与触发去重
7. 方案全景：四条候选链路对比（已定百科走看世界、推荐走 UG / 分发服务）
8. 推荐 chips 链路（图 4）
9. 百科 chips 链路（图 5）
10. 卡片内容方案 A–D（已定 A：大搜 + 8B 改写）
11. 关键机制：取帧、上报与一致性
12. 建议路线：端侧分流 → 两条链路 → 合并上屏
13. 评审点（一）：路线与云侧
14. 评审点（二）：内容、法务与产品
15. 风险与应对
16. 结论与请求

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
