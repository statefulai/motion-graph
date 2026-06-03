# ADR-002: step_flow 连线动效使用 stroke-dashoffset

## 状态
已采纳

## 上下文

step_flow 场景中，相邻步骤之间需要有连接线。连线需要有出现动效，以配合步骤节点的逐步显现。

## 决策

使用 CSS `stroke-dasharray` / `stroke-dashoffset` 动效（"绘制"效果）：

```css
@keyframes draw_line_{i} {
  0%   { stroke-dashoffset: {line_length}px }
  100% { stroke-dashoffset: 0 }
}

.step_line_{i} {
  stroke-dasharray: {line_length}px;
  stroke-dashoffset: {line_length}px;
  animation: draw_line_{i} 0.4s ease forwards;
  animation-delay: {step.t + 0.2}s;
}
```

## 理由

- `stroke-dashoffset` 绘制效果视觉上更有层次感，符合「技术解释内容」的专业感
- 与步骤节点淡入配合：节点出现（step.t）→ 连线绘制（step.t + 0.2s）
- 线长度已知（固定布局），dasharray 值可预计算

## 替代方案

- opacity 淡入：简单但视觉较平，拒绝（step_flow 需要比 terminal 更有动感）
- SMIL `<animate>` 标签：GitHub 可能过滤，拒绝

## 影响

- `templates/step_flow.py` 需要计算每条连线的像素长度（vertical: 固定间距；horizontal: 固定间距）
- 线长度硬编码为步骤间距 - 节点半径 × 2（约 60px vertical，约 100px horizontal）
