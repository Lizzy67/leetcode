# 小艺视觉升级 · 架构图

每张图有三种格式，都在 `docs/diagrams/vision_upgrade/`：

| 图 | 可编辑 HTML | SVG（文字未转曲） | PNG |
|---|---|---|---|
| 图 1 · 目标版系统架构 | `fig1_target_architecture.html` | `fig1_target_architecture.svg` | `fig1_target_architecture.png` |
| 图 2 · 妥协版系统架构 | `fig2_compromise_architecture.html` | `fig2_compromise_architecture.svg` | `fig2_compromise_architecture.png` |
| 图 3 · 百科推荐多链路方案详解 | `fig3_encyclopedia_multi_path.html` | `fig3_encyclopedia_multi_path.svg` | `fig3_encyclopedia_multi_path.png` |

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

脚本在 `artifacts/vision_upgrade/`：先跑 `fig1.py`、`fig2.py`、`fig3.py`（输出 PNG + SVG），再跑 `build_html.py` 生成 HTML。

## 图 1 · 目标版系统架构

![图 1 目标版](diagrams/vision_upgrade/fig1_target_architecture.png)

## 图 2 · 妥协版系统架构（hivision 云新接口「小艺视觉升级」）

![图 2 妥协版](diagrams/vision_upgrade/fig2_compromise_architecture.png)

## 图 3 · 百科推荐多链路方案详解

![图 3 多链路](diagrams/vision_upgrade/fig3_encyclopedia_multi_path.png)
