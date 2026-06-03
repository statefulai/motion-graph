# Scene Types Reference

## terminal

终端窗口，展示命令行操作。

**何时使用：** 展示安装命令、CLI 操作、脚本执行结果。

**动效：** 每行文本按 `t` 时间戳淡入；光标在最后一行持续闪烁。

**视觉元素：**
- 窗口标题栏（红/黄/绿三点 + 标题文字）
- 等宽字体内容区
- 提示符样式（`❯` 绿色，输出文字正常颜色）

**color 取值：**
- `primary` / `white` — 主文本色
- `green` — 成功、提示符
- `cyan` — 命令、关键词
- `amber` / `orange` — 高亮包名、路径
- `dim` / `gray` — 次要信息
- `red` — 错误

---

## chat_ui

AI 宿主对话界面（Claude / Cursor / Codex / Copilot / 通用）。

**何时使用：** 展示产品在 AI 宿主中的真实使用场景。

**host 取值：**
- `claude` — Claude 风格（暗色 + 琥珀色 logo，侧边栏项目列表）
- `cursor` — Cursor IDE 风格（VS Code 深色 + 右侧对话面板）
- `codex` — Codex 风格（简洁暗色）
- `copilot` — GitHub Copilot CLI 风格（终端内嵌）
- `generic` — 通用 AI Chat 界面（无品牌特征）

**动效：** 用户消息整体淡入；AI 回复逐行淡入，每行有独立延迟。

---

## step_flow

步骤序列，展示有序流程（安装→配置→使用）。

**何时使用：** Quick Start 流程、用户操作路径、系统启动步骤。

**direction：**
- `vertical`（默认）— 从上到下
- `horizontal` — 从左到右

**动效：** 节点依次淡入并高亮；连线 `stroke-dashoffset` 动画逐步绘制。

**icon 取值：** `download` / `config` / `chat` / `file` / `check` / `arrow` / `star`

---

## architecture

技术架构图，分层展示组件和依赖关系。

**何时使用：** 系统架构、插件关系、技术栈层级。

**动效：** 层从上到下依次淡入；箭头路径逐步绘制；最后所有节点同时呈现完整状态。

**arrows flow 类型：**
- `data` — 数据流（蓝色）
- `control` — 控制流（橙色）
- `plugin` — 插件关系（紫色）
- `output` — 输出（绿色）

---

## pipeline

数据/信号流 Pipeline，展示数据在处理节点间流动。

**何时使用：** 数据处理流程、报告生成管线、构建流水线。

**动效：** 节点先全部出现；数据包（小圆点）按 `pulse` 动效沿连线从左到右流动，循环播放。

**flow_direction：** `left_to_right`（默认）/ `top_to_bottom`
