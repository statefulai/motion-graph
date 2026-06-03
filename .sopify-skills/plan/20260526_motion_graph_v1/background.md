# 变更提案: motion-graph v1

## 需求背景

在 AI 宿主（Claude、Cursor、Codex）中使用技术类 skill（如 tech-report）时，用户需要将 Demo 演示、步骤流程、架构说明等内容以「动态图形」方式嵌入 README 或文档。

现有方案的痛点：
- VHS：需要 ffmpeg + ttyd，macOS 12 下 brew 安装失败，只产出 GIF
- Excalimate / Motion Canvas：需要离开 IDE，手动操作，学习成本高
- 直接写 SVG：工程师手写困难，无法从自然语言描述自动生成
- 无任何 skill 能在 AI 宿主中直接从对话触发、生成动态图形

motion-graph 的定位：在 AI 宿主内触发，自然语言 → Scene IR → animated SVG，零强制依赖，Python 3 标准库，CSS `@keyframes` 驱动，GitHub `<img>` 可直接播放。

评分:
- 方案质量: 8/10
- 落地就绪: 7/10

评分理由:
- 优点: 明确的定位差异（skill-native + zero-dep），核心技术路线（CSS keyframes + opacity）已经过 tech-report demo 验证，16KB animated SVG 在 GitHub 正常播放
- 扣分: templates/ 5个场景类型中 terminal/chat_ui 有参考实现，step_flow/architecture/pipeline 需从零实现，有一定不确定性

## 变更内容

**v1（当前范围）：**
1. 实现 `styles/dark.py`（v1 只做 dark 一套，其他主题延后）
2. 实现 `templates/terminal.py`（从参考实现提取）
3. 实现 `templates/chat_ui.py`（从参考实现提取）
4. 实现 `templates/step_flow.py`（新建）
5. 端到端测试 + examples
6. SKILL.md / README 文案收口（已完成）

**v1.1（延后）：**
- styles/light.py, claude.py, vscode.py
- templates/architecture.py, pipeline.py
- 自然语言 brief parser（scripts 层）
- tech-report 自动插件协议
- GitHub/npm 发布

## 影响范围

- 模块: styles/, templates/, scripts/, examples/
- 文件: 见 tasks.md
- 不影响: SKILL.md（已完成）、references/（已完成）、package.json（已完成）

## 风险评估

- 风险: GitHub README 里 CSS animated SVG 不能播放（GitHub 官方限制）
- 缓解: 主场景改为 browser-first；GitHub README 放静态 PNG 预览 + 外链 demo；SKILL.md 已明确标注
- 风险: step_flow/architecture/pipeline 动效逻辑无现有参考，可能需要 2-3 轮调试
- 缓解: architecture/pipeline 延后到 v1.1；v1 只做 step_flow
- 风险: cairosvg 中文渲染为□（已知）
- 缓解: v1 主输出为 SVG，PNG 为可选降级，SKILL.md 中已注明限制
- 风险: generate.py 回退策略掩盖未实现模板
- 缓解: 添加 `--dev` flag，非 dev 模式缺失模板时报错退出而非输出占位场景
