# ADR-001: Scene IR 作为核心中间表示

## 状态
已采纳

## 上下文

用户输入形式多样：自然语言 brief、Markdown 步骤列表、或者直接提供 JSON。渲染脚本（generate.py）需要一个确定性的输入格式。
同时，本 skill 需要支持被 tech-report 等 skill 以插件方式调用，调用方必须知道输入格式。

## 决策

定义 Scene IR（Intermediate Representation）作为唯一渲染输入格式：

```json
{
  "meta": { "title", "total_duration", "width", "height", "style" },
  "scenes": [
    { "id", "type", "duration", "title", "content（各类型扩展字段）" }
  ]
}
```

AI 宿主（Claude、Cursor、Codex）负责将用户输入翻译为 Scene IR，然后调用 `scripts/generate.py`。

## 理由

- 渲染脚本不需要感知 NLP；AI 的 NLU 能力更强且无需维护
- Scene IR 可被版本化、被其他 skill 引用、被用户手写
- 与 tech-report 的插件调用协议一致（JSON 接口）

## 替代方案

- 直接 NLP 解析（在 generate.py 中）：拒绝，增加脚本复杂度，且 AI 做得更好
- 每种场景类型各自独立脚本：拒绝，难以维护，无法复用 style/CSS 生成逻辑

## 影响

- SKILL.md 中必须清楚描述 Scene IR 格式（已完成）
- 所有 templates/ 模块必须实现统一的 render() 接口
