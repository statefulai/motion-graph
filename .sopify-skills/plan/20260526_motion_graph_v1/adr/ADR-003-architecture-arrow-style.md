# ADR-003: architecture v1 箭头使用直线

## 状态
已采纳（v1 范围）

## 上下文

architecture 场景包含节点之间的有向箭头。箭头有两种路由选项：
1. 直线（source 中心 → target 中心）
2. 折线 orthogonal（source edge → 水平/垂直段 → target edge）

## 决策

v1 使用直线箭头：

```xml
<line x1="{sx}" y1="{sy}" x2="{tx}" y2="{ty}" 
      stroke="{color}" stroke-width="1.5"
      marker-end="url(#arrow)"/>
```

同层节点之间（水平方向）自动加 offset，避免完全重叠。

## 理由

- v1 场景以分层架构为主（不同层之间箭头），直线足以清晰表达
- orthogonal 路由需要障碍物检测或手动 waypoints，实现复杂度高 3 倍
- tech-report demo 已使用直线 + offset 方案，效果已验证
- 折线保留为 v2 功能（Scene IR 中 `"arrow_style": "orthogonal"` 字段预留）

## 替代方案

- 折线 orthogonal（v1 实现）：拒绝，当前方案够用，v1 不过度投入
- Bezier 曲线：适合 graph/网状结构，architecture 主要是分层场景，不适用

## 影响

- `templates/architecture.py` 中 arrow 渲染使用 `<line>`
- `<defs>` 中需要定义 arrowhead `<marker>`
- Scene IR 中的 `arrows[].t` 控制箭头出现时序（淡入动效，非绘制动效）
- v2 可在 Scene IR 中增加 `arrow_style: "orthogonal"` 字段，向后兼容
