---
name: motion-graph
description: >-
  把技术解释内容编译成 animated SVG。适用场景：产品 Demo（安装+使用演示）、
  步骤序列（Step 1→2→3 逐步展示）、AI 宿主 UI mockup。
  触发词："@motion" 或 "@motion-graph" 或 "做一个动态 SVG" "生成演示动画" "demo svg"。
  当前稳定输入：Scene IR JSON（自然语言 parsing 由宿主负责）。
  v1 支持场景类型：terminal / chat_ui / step_flow。
---

# motion-graph

把「技术解释内容」编译成 animated SVG，静态 PNG 作为降级输出。

零强制依赖（Python 3 标准库），CSS `@keyframes` 驱动动效。

> **当前状态（v1 开发中）**：框架已搭，`terminal` 和 `chat_ui` 场景已有验证样例，
> `templates/` 和 `styles/` 尚未全部落地。稳定输入为 Scene IR JSON；
> 自然语言 → Scene IR 的翻译由 AI 宿主负责，不由本 skill 的脚本处理。
>
> **平台说明**：animated SVG 在浏览器、本地预览、文档站（docs site）中播放正常。
> GitHub README 的 `<img>` 渲染器会裁剪 CSS 动画，建议在 README 中放静态预览图，
> 并提供外链指向可播放的 demo 页面。

## Install

```bash
npx skills add statefulai/motion-graph -g
```

## Activation

以下任一条件触发本 skill：
- 用户输入以 `@motion` 或 `@motion-graph` 开头
- 被其他 skill（如 tech-report）通过插件协议调用，能力类型为 `animated_diagram`
- 用户描述明确包含"动态 SVG""演示动画""demo svg"等关键词

## Execution Flow

接收到触发后，按以下步骤执行：

### Step 1 — Parse Brief → Scene IR

将用户输入翻译为结构化 Scene IR（中间表示）。

**当前稳定输入**：Scene IR JSON（见下方格式）。宿主负责将自然语言或 Markdown 步骤列表翻译为 JSON，再传给渲染脚本。

**宿主翻译的典型输入格式（供参考，不由脚本解析）：**

1. **自然语言 brief**
   ```
   @motion 展示 tech-report 的安装和使用流程，两个场景：
   场景1 终端安装，场景2 在 Claude 里触发 @report
   ```

2. **Markdown 步骤列表**
   ```
   @motion
   - 安装: npx skills add statefulai/tech-report -g
   - 触发: 在 Claude 对话里输入 @report
   - 输出: reports/ 目录下生成报告
   ```

3. **直接 JSON Scene IR**（最稳定，推荐高级用户直接提供）
   ```json
   {
     "scenes": [...],
     "style": "dark",
     "duration": 30
   }
   ```

**Scene IR 结构：**

```json
{
  "meta": {
    "title": "demo title",
    "total_duration": 30,
    "width": 900,
    "height": 580,
    "style": "dark"
  },
  "scenes": [
    {
      "id": "scene_id",
      "type": "terminal | chat_ui | step_flow | architecture | pipeline",
      "duration": 12,
      "title": "窗口标题",
      "content": "场景特定内容（见各 Scene 类型说明）"
    }
  ]
}
```

解析完成后，在对话中输出 Scene IR 摘要（场景数量、各场景类型和时长），供用户确认或调整。

### Step 2 — Select Style

根据用户指定或自动推断选择视觉风格：

| Style | 背景色 | 适用场景 |
|-------|--------|---------|
| `dark`（默认）| `#0f0f0f` | 浏览器预览、技术文章、文档站 |
| `light` | `#ffffff` | 文档、PPT |
| `claude` | `#1a1a1a` + 琥珀 | Claude 宿主 UI mockup |
| `vscode` | `#1e1e2e` | VS Code / Cursor 场景 |

### Step 3 — Render SVG

调用渲染脚本生成 animated SVG：

```bash
python3 ~/.agents/skills/motion-graph/scripts/generate.py \
  --scene-ir /tmp/motion-scene.json \
  --output ./[title].svg \
  --style dark
```

**渲染规则：**

**场景切换动效：**
- 多场景时，使用 CSS `@keyframes` opacity 切换
- 每个场景在总时长中按 `duration` 占比确定显隐时间窗口
- 场景切换淡入淡出 0.5s

**元素出现动效（按场景类型）：**

- `terminal`：每行文本依次淡入（`animation-delay` 递增），光标闪烁
- `chat_ui`：用户消息先出现，AI 回复逐行淡入，输入框光标闪烁
- `step_flow`：节点依次高亮，连线 `stroke-dashoffset` 绘制
- `architecture`：层级从上到下依次淡入，箭头路径绘制
- `pipeline`：节点先出现，数据包 `pulse` 动效沿路径流动

**技术约束：**
- ViewBox: 默认 `0 0 900 580`，高内容用 `0 0 900 720`
- 字体: `-apple-system, BlinkMacSystemFont, Menlo, monospace`（系统字体，无外部 @import）
- 动画: CSS `@keyframes` only，不用 SMIL
- 总时长: 默认 30s，支持 15-60s，无限循环
- 目标文件大小: < 30KB

### Step 4 — Validate SVG

```bash
python3 -c "import xml.etree.ElementTree as ET; ET.parse('output.svg'); print('✓ Valid XML')"
```

如验证失败，自动修复并重试，最多 2 次。

### Step 5 — Export PNG（可选）

如果目标平台需要静态图（飞书、Notion），且 `cairosvg` 可用：

```bash
python3 -c "
import cairosvg
cairosvg.svg2png(url='output.svg', write_to='output.png', scale=2)
print('✓ PNG exported')
"
```

如果 `cairosvg` 未安装，告知用户安装方式：`pip install cairosvg`

### Step 6 — Output

报告生成结果：

```
✅ motion-graph 生成完成

输出文件:
  ./[title].svg    (animated, XX KB) — 适用于浏览器 / 文档站 / 本地预览
  ./[title].png    (static, XX KB)  — 适用于飞书 / Notion / GitHub README（如已安装 cairosvg）

使用方式:
  浏览器:      open [title].svg
  文档站:      <img src="./[title].svg" width="100%" />
  GitHub:      建议放 PNG 静态预览，或外链可播放 demo 页面
  飞书/Notion: 上传 [title].png
```

## Scene 类型详解（v1 支持）

> v1 已实现：`terminal`、`chat_ui`、`step_flow`
> v1.1 计划：`architecture`、`pipeline`

### terminal — 终端窗口

展示命令行操作（安装、执行等）。

```json
{
  "type": "terminal",
  "title": "bash — 120×30",
  "lines": [
    { "t": 0.3, "parts": [{"text": "❯ ", "color": "green"}, {"text": "npx skills add ...", "color": "primary"}] },
    { "t": 1.5, "parts": [{"text": "  ✓ Installed", "color": "green"}] }
  ]
}
```

### chat_ui — AI 宿主对话界面

展示在 Claude / Cursor / Codex 等 AI 宿主中的交互。

```json
{
  "type": "chat_ui",
  "host": "claude",
  "sidebar_project": "tech-report",
  "header_title": "架构分析",
  "messages": [
    { "role": "user", "content": "@report 分析项目架构", "t": 0 },
    { "role": "assistant", "lines": [
      { "parts": [{"text": "Step 1", "color": "cyan", "bold": true}, {"text": " — Resolve Plugins", "color": "dim"}], "t": 1.2 }
    ]}
  ]
}
```

### step_flow — 步骤序列

展示从上到下或从左到右的步骤流程。

```json
{
  "type": "step_flow",
  "direction": "vertical",
  "steps": [
    { "id": "install", "label": "安装 Skill", "icon": "download", "t": 0 },
    { "id": "trigger", "label": "触发 @report", "icon": "chat", "t": 1.5 },
    { "id": "output", "label": "生成报告", "icon": "file", "t": 3.0 }
  ]
}
```

### architecture — 技术架构（v1.1 计划）

展示分层架构，节点和连接依次显现。

```json
{
  "type": "architecture",
  "layers": [
    { "label": "用户层", "nodes": [{"id": "user", "label": "用户"}] },
    { "label": "Skill 层", "nodes": [{"id": "skill", "label": "tech-report"}] }
  ],
  "arrows": [
    { "from": "user", "to": "skill", "label": "@report", "t": 2.0 }
  ]
}
```

### pipeline — 数据流 Pipeline（v1.1 计划）

展示数据从左到右流经各处理节点。

```json
{
  "type": "pipeline",
  "nodes": [
    { "id": "input", "label": "代码输入" },
    { "id": "parse", "label": "解析" },
    { "id": "report", "label": "生成报告" }
  ],
  "flow_direction": "left_to_right"
}
```

## 与 tech-report 的插件集成（v1.1 计划）

> 插件协议接口已预留，v1 先专注模板实现，v1.1 再打通自动集成。

当 tech-report 检测到本 skill 已安装，注册能力类型为 `animated_diagram`。

tech-report 在以下场景调用本 skill：
- 报告包含「步骤演示」章节
- 报告包含「工作流动画」需求
- 用户明确请求动态图表

调用接口（tech-report 内部使用）：

```bash
python3 ~/.agents/skills/motion-graph/scripts/generate.py \
  --scene-ir '{"scenes": [...]}' \
  --output ./assets/workflow-demo.svg
```

## 非目标（v1 明确不做）

- 自然语言 brief 的脚本级解析（由 AI 宿主负责）
- 可视化编辑器
- 任意 SVG 导入后二次动画
- GIF / WebP 默认输出
- 视频导出（MP4/WebM）
- 复杂 camera / timeline 编辑
- GitHub README 内 CSS 动画播放承诺
- 飞书内联动画兼容承诺
- 状态机、时序图、甘特图的动态版
- architecture / pipeline 场景（v1.1）
- tech-report 自动插件协议（v1.1）

## 依赖

| 依赖 | 是否必须 | 用途 |
|------|---------|------|
| Python 3.8+ | ✅ 必须 | 核心渲染 |
| `xml.etree.ElementTree` | ✅（标准库）| SVG 验证 |
| `cairosvg` | 可选 | `pip install cairosvg` — PNG 导出 |

## 文件结构

```
motion-graph/
├── SKILL.md                    # 本文件（AI 读）
├── package.json
├── README.md
├── scripts/
│   ├── generate.py             # 主渲染器：Scene IR → animated SVG
│   └── export-png.py           # SVG → static PNG（cairosvg）
├── templates/
│   ├── terminal.py             # 终端场景 [v1]
│   ├── chat_ui.py              # AI 宿主 UI [v1]
│   ├── step_flow.py            # 步骤流 [v1]
│   ├── architecture.py         # 架构图 [v1.1]
│   └── pipeline.py             # Pipeline [v1.1]
├── styles/
│   ├── dark.py                 # 暗色主题
│   ├── light.py                # 亮色主题
│   ├── claude.py               # Claude 风格
│   └── vscode.py               # VS Code 风格
├── references/
│   ├── scene-types.md          # 场景类型参考
│   ├── animation-primitives.md # 动效原语
│   └── style-guide.md          # 视觉规范
└── examples/
    ├── tech-report-demo/
    ├── step-flow/
    └── pipeline/
```
