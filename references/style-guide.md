# Style Guide

## 主题色板

### dark（默认）

```python
BG        = "#0f0f0f"   # 最外层背景
SURFACE   = "#161616"   # 内容区背景（terminal）
CHAT_BG   = "#1e1e1e"   # 对话区背景
SIDEBAR   = "#111111"   # 侧边栏背景
BORDER    = "#2a2a2a"   # 边框、分隔线
BUBBLE_U  = "#2d2d2d"   # 用户消息气泡
BUBBLE_A  = "#252525"   # AI 回复气泡

TEXT_PRI  = "#e8e8e8"   # 主文本
TEXT_SEC  = "#888888"   # 次要文本
TEXT_DIM  = "#444444"   # 极弱文本
TEXT_MUTE = "#333333"   # 几乎不可见（装饰用）

GREEN     = "#22c55e"   # 成功、✓
CYAN      = "#06b6d4"   # Step 标签、命令
AMBER     = "#f59e0b"   # 品牌色、高亮（Claude）
ORANGE    = "#ea580c"   # 警告、次高亮
RED       = "#ef4444"   # 错误
PURPLE    = "#8b5cf6"   # 插件、扩展
BLUE      = "#3b82f6"   # 数据流、链接
```

### claude

继承 dark，覆盖：
```python
ACCENT    = "#f59e0b"   # 琥珀色品牌
ACCENT_BG = "#1f1a10"   # 琥珀色浅背景
```

### vscode

```python
BG        = "#1e1e2e"
SURFACE   = "#181825"
BORDER    = "#313244"
ACCENT    = "#cba6f7"   # Catppuccin Mocha purple
```

### light

```python
BG        = "#ffffff"
SURFACE   = "#f8f8f8"
BORDER    = "#e5e5e5"
TEXT_PRI  = "#171717"
TEXT_SEC  = "#666666"
```

---

## 尺寸规范

```python
# ViewBox
DEFAULT_W = 900
DEFAULT_H = 580
TALL_H    = 720    # 内容多时使用

# 圆角
RADIUS_SM = 5
RADIUS_MD = 8
RADIUS_LG = 12
RADIUS_PILL = 20

# 间距
PAD_SM = 8
PAD_MD = 12
PAD_LG = 16

# 字体大小
FONT_SM  = 10
FONT_MD  = 11
FONT_STD = 12
FONT_LG  = 13
FONT_XL  = 14
FONT_H   = 16

# 行高
LINE_H_SM  = 18
LINE_H_MD  = 20
LINE_H_STD = 22
LINE_H_LG  = 24
```

---

## 窗口标题栏

所有场景共享相同标题栏：

```
高度: 38-42px
背景: #0a0a0a (比内容区更暗)
圆角: 只有顶部 (rx=12 on outer rect)
三点圆: 红 #ff5f57 / 黄 #febc2e / 绿 #28c840，半径 5.5px，间距 16px
标题文字: 居中，12px，TEXT_DIM 颜色
```

---

## 字体

```css
font-family: -apple-system, BlinkMacSystemFont, sans-serif  /* UI 文字 */
font-family: Menlo, Monaco, 'Courier New', monospace        /* 代码/终端 */
```

不使用 @import 外部字体（cairosvg 无法加载）。

---

## 箭头 Marker

```svg
<defs>
  <marker id="arrow-{color}" markerWidth="10" markerHeight="7"
          refX="10" refY="3.5" orient="auto">
    <polygon points="0 0, 10 3.5, 0 7" fill="{color}"/>
  </marker>
</defs>
```

---

## 文字转义

SVG 文本中必须转义：`& → &amp;`  `< → &lt;`  `> → &gt;`  `" → &quot;`
