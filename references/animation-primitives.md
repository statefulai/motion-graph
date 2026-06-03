# Animation Primitives Reference

所有动效均通过 CSS `@keyframes` 实现，不使用 SMIL。

## 基础动效

### fade_in
```css
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(4px); }
  to   { opacity: 1; transform: translateY(0); }
}
/* 用法 */
.element { animation: fadeIn 0.3s ease forwards; animation-delay: Xs; opacity: 0; }
```

### slide_in_left
```css
@keyframes slideInLeft {
  from { opacity: 0; transform: translateX(-12px); }
  to   { opacity: 1; transform: translateX(0); }
}
```

### highlight_pulse
```css
@keyframes highlightPulse {
  0%, 100% { background-color: var(--node-bg); }
  50%       { background-color: var(--node-active-bg); }
}
```

### draw_path
```css
/* SVG path 需预先计算 pathLength */
@keyframes drawPath {
  from { stroke-dashoffset: var(--path-length); }
  to   { stroke-dashoffset: 0; }
}
/* 用法 */
path {
  stroke-dasharray: var(--path-length);
  stroke-dashoffset: var(--path-length);
  animation: drawPath 0.6s ease forwards;
}
```

### data_pulse
```css
/* 数据包沿路径流动（pipeline 专用）*/
@keyframes dataPulse {
  0%   { opacity: 0; offset-distance: 0%; }
  10%  { opacity: 1; }
  90%  { opacity: 1; }
  100% { opacity: 0; offset-distance: 100%; }
}
.data-packet {
  offset-path: path('M...');
  animation: dataPulse 2s ease-in-out infinite;
}
```

### blink
```css
@keyframes blink {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0; }
}
.cursor { animation: blink 1s step-end infinite; }
```

### scene_switch
```css
/* 场景显隐控制（多场景时使用）*/
@keyframes scene1Vis {
  0%  { opacity: 1; }
  36% { opacity: 1; }
  40% { opacity: 0; }
  100%{ opacity: 0; }
}
@keyframes scene2Vis {
  0%  { opacity: 0; }
  40% { opacity: 0; }
  44% { opacity: 1; }
  96% { opacity: 1; }
  100%{ opacity: 0; }
}
```

## 延迟计算规则

多元素顺序出现时，`animation-delay` 递增：

```python
# 元素出现间隔
TERMINAL_LINE_INTERVAL = 0.35  # 终端每行
CHAT_LINE_INTERVAL     = 0.25  # 对话每行
STEP_NODE_INTERVAL     = 0.5   # 步骤节点
ARCH_LAYER_INTERVAL    = 0.8   # 架构层级
```

## 动效组合规则

1. **场景内**：元素按时间戳 `t` 依次出现，使用 `animation-delay`
2. **场景间**：opacity 0/1 切换，切换时间 = 场景开始时间 ± 0.4s 缓冲
3. **总时长**内：所有时间归一化为百分比（`animation-delay: Ns` → `X%` keyframe）
4. **循环**：所有动画最终在总时长结束前 fade out，自然衔接下一轮
