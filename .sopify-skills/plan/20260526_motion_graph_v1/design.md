# 技术设计: motion-graph v1

## 核心技术

- 语言/框架: Python 3.8+（标准库）
- 动效引擎: CSS `@keyframes` + `opacity`
- 场景切换: opacity 淡入淡出（0.5s），多场景 → `animation-name: scene_i`
- 验证: `xml.etree.ElementTree.parse()`
- PNG 导出: `cairosvg`（可选依赖）

## 架构设计

```
用户输入（自然语言 / 步骤列表 / JSON IR）
         │
         ▼
    [Step 1] Parse Brief → Scene IR (JSON)
         │
         ▼
    [Step 2] Select Style → styles/{dark,light,claude,vscode}.py
         │                  → COLORS dict
         ▼
    [Step 3] scripts/generate.py
         │   ├── generate_svg_header()     ← ViewBox / font
         │   ├── generate_global_css()     ← scene switch keyframes
         │   ├── for each scene:
         │   │     importlib.import_module(scene.type)
         │   │     → templates/{terminal,chat_ui,...}.py
         │   │     → render(scene, meta, colors, scene_index, total_scenes)
         │   │     → returns: [SVG lines], [CSS keyframes]
         │   └── generate_svg_footer()
         │
         ▼
    [Step 4] XML validation (ET.parse)
         │
         ▼
    [Step 5] output.svg  ←── 主输出
             output.png  ←── 可选（cairosvg）
```

## 模块接口规范

### styles/{name}.py

```python
COLORS = {
    "BG": str,        # 最外层背景
    "SURFACE": str,   # 终端/内容区背景
    "CHAT_BG": str,   # 对话区背景
    "SIDEBAR": str,   # 侧边栏
    "BORDER": str,    # 边框
    "BUBBLE_U": str,  # 用户消息气泡
    "BUBBLE_A": str,  # AI 回复气泡
    "TEXT_PRI": str,  # 主文本
    "TEXT_SEC": str,  # 次要文本
    "TEXT_DIM": str,  # 弱文本
    "GREEN": str, "CYAN": str, "AMBER": str,
    "ORANGE": str, "RED": str, "PURPLE": str, "BLUE": str,
}
```

### templates/{type}.py

```python
def render(
    scene: dict,         # Scene IR 中的单个场景对象
    meta: dict,          # { width, height, total_duration, style }
    colors: dict,        # COLORS dict（来自 styles/）
    scene_index: int,    # 0-based 场景序号
    total_scenes: int,   # 场景总数
) -> tuple[list[str], list[str]]:
    """
    返回 (svg_lines, css_lines)
    svg_lines: 场景内 SVG 元素（不含 <svg> 和 <style> 标签）
    css_lines: 场景专属 CSS keyframes
    """
```

### CSS 时序映射

```
场景 i 的可见时间窗口：
  start_pct = elapsed / total_duration * 100
  end_pct   = (elapsed + scene.duration) / total_duration * 100

场景切换 keyframe：
  @keyframes scene_{i} {
    0%           { opacity: {1 if i==0 else 0} }
    {start+fade} { opacity: 1 }
    {end-fade}   { opacity: 1 }
    {end}        { opacity: 0 }
    100%         { opacity: 0 }
  }
  
  animation: scene_{i} {total_duration}s infinite

元素出现延迟（场景内）：
  animation-delay: {elapsed + element.t}s
  （配合 @keyframes fadeIn: 0%{opacity:0} 100%{opacity:1}）
```

## 各场景类型设计

### terminal

| 元素 | 实现 |
|------|------|
| 窗口外框 | `<rect>` 圆角矩形 |
| 标题栏三圆点 | 3个 `<circle>`，颜色 #ff5f57 / #febc2e / #28c840 |
| 标题文本 | `<text>` centered |
| 每行命令/输出 | `<text>` 逐行，animation-delay 递增 |
| 彩色 parts | `<tspan fill="{color}">` |
| 光标 | `<text>` + blink keyframe |

**参考**：`examples/tech-report-demo/generate.py` → `render_terminal_scene()`

### chat_ui

| 元素 | 实现 |
|------|------|
| 左侧边栏 | `<rect>` + 项目名 `<text>` |
| 顶部 header | `<rect>` + 标题 `<text>` |
| 用户消息气泡 | `<rect>`（圆角）+ `<text>`，右侧对齐，animation-delay=message.t |
| AI 回复行 | 逐行 `<text>`，animation-delay=(message.t + line.t) |
| 彩色 parts | `<tspan fill="{color}">` |
| 底部输入框 | `<rect>` + 光标 blink |

**参考**：`examples/tech-report-demo/generate.py` → `render_chat_scene()`

### step_flow

| 元素 | 实现 |
|------|------|
| 步骤节点 | 圆形编号 `<circle>` + 标签 `<text>`，animation-delay=step.t |
| 连接线（vertical） | `<line>` + stroke-dasharray / dashoffset 动效 |
| direction: horizontal | 水平排列，连线为水平 `<line>` |

**关键决策**：连线用 `stroke-dashoffset` 绘制动效（见 ADR-002）

### architecture

| 元素 | 实现 |
|------|------|
| 层级容器 | `<rect>` dashed border + 层级标签 |
| 节点 | `<rect>` 圆角 + `<text>`，按层从上到下依次淡入 |
| 箭头 | `<line>` + `<marker>` arrowhead，animation-delay=arrow.t |
| 箭头标签 | `<text>` + 背景 `<rect>` |

**关键决策**：v1 使用直线箭头（见 ADR-003）

### pipeline

| 元素 | 实现 |
|------|------|
| 节点 | `<rect>` 圆角均匀分布 |
| 连线 | `<line>` |
| 数据包（pulse） | `<circle>` + CSS translateX 沿连线移动 |

## 文件布局

```
motion-graph/
├── .sopify-skills/plan/20260526_motion_graph_v1/   ← 本方案包
├── SKILL.md ✅  package.json ✅  README.md ✅
├── scripts/
│   ├── generate.py ✅（骨架完成）
│   └── export-png.py ✅
├── styles/
│   ├── dark.py   🔲  light.py  🔲
│   ├── claude.py 🔲  vscode.py 🔲
├── templates/
│   ├── terminal.py 🔲  chat_ui.py  🔲
│   ├── step_flow.py 🔲 architecture.py 🔲
│   └── pipeline.py 🔲
├── references/ ✅  examples/tech-report-demo/ ✅
└── .gitignore 🔲
```

## 安全与性能

- 安全: SVG 输出为静态文件，无 JS，不存在 XSS 风险；用户输入只用于生成文本内容
- 性能: 目标文件大小 <30KB（tech-report demo 16KB 已验证）；单场景渲染 <100ms
