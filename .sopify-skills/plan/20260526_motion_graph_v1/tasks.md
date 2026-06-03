# 任务清单: motion-graph v1

目录: `.sopify-skills/plan/20260526_motion_graph_v1/`

> v1 收窄范围：terminal + chat_ui + step_flow + dark style。
> architecture / pipeline / 其他 style 延后至 v1.1。

## 1. styles/ — 颜色主题模块（v1 只做 dark）

- [ ] 1.1 在 `styles/dark.py` 中实现 COLORS dict（来自 references/style-guide.md dark 主题）

验收：`python3 -c "import sys; sys.path.insert(0,'styles'); import dark; assert 'BG' in dark.COLORS"` 通过

> 1.2–1.4（light / claude / vscode）延后至 v1.1

## 2. templates/terminal.py — 终端场景

- [ ] 2.1 在 `templates/terminal.py` 中实现 `render(scene, meta, colors, scene_index, total_scenes)` 接口
  - 窗口外框 + 三色圆点标题栏
  - 每行文本逐行淡入（animation-delay 递增）
  - 彩色 parts 用 `<tspan fill="{color}">`
  - 光标 blink keyframe
  - 参考: `examples/tech-report-demo/generate.py` → `render_terminal_scene()`
- [ ] 2.2 验证: 手写 terminal Scene IR JSON，运行 `scripts/generate.py`，浏览器打开确认动画播放

## 3. templates/chat_ui.py — AI 宿主对话 UI

- [ ] 3.1 在 `templates/chat_ui.py` 中实现 `render()` 接口
  - 左侧边栏 + 顶部 header + 聊天区 + 底部输入框
  - 用户消息气泡右对齐，AI 回复逐行淡入
  - 各元素按 message.t 控制出现时序
  - 参考: `examples/tech-report-demo/generate.py` → `render_chat_scene()`
- [ ] 3.2 验证: 手写 chat_ui Scene IR JSON，运行 `scripts/generate.py`，浏览器确认

## 4. 端到端测试（terminal + chat_ui）

- [ ] 4.1 在 `examples/` 中创建 `test_terminal_chatui.json`（含 2 个场景的 Scene IR）
- [ ] 4.2 运行 `python3 scripts/generate.py --scene-ir examples/test_terminal_chatui.json --output /tmp/test.svg`
- [ ] 4.3 XML 验证通过（`python3 -c "import xml.etree.ElementTree as ET; ET.parse('/tmp/test.svg')"`)
- [ ] 4.4 浏览器打开 `/tmp/test.svg`，场景切换动画正常

## 5. templates/step_flow.py — 步骤序列

- [ ] 5.1 在 `templates/step_flow.py` 中实现 `render()` 接口
  - 步骤节点：圆形编号 + 标签，按 step.t 依次淡入
  - 连接线：stroke-dasharray / dashoffset 绘制动效（见 ADR-002）
  - 支持 direction: vertical（默认）和 horizontal
- [ ] 5.2 在 `examples/step-flow/` 创建 Scene IR JSON 和生成结果
- [ ] 5.3 验证：浏览器确认步骤依次出现，连线绘制动效正常

## 5.5 generate.py — 回退策略修复

- [ ] 5.5.1 在 `scripts/generate.py` 中添加 `--dev` flag
  - 默认（非 dev）模式：模板 import 失败时打印错误信息并以非零状态退出，不输出占位场景
  - `--dev` 模式：保留现有回退行为（占位场景），方便开发期调试
- [ ] 5.5.2 验证：不带 `--dev` 时调用不存在的场景类型应返回错误信息而非生成 SVG

## 6. templates/architecture.py — 技术架构（v1.1，延后）

> 延后至 v1.1，不在当前任务范围内

## 7. templates/pipeline.py — 数据流 Pipeline（v1.1，延后）

> 延后至 v1.1，不在当前任务范围内

## 8. 收尾

- [ ] 8.1 创建 `.gitignore`（`__pycache__/`, `*.pyc`, `*.png`（临时文件）, `.DS_Store`）
- [ ] 8.2 git init + 初始 commit（包含所有已完成文件）
- [ ] 8.3 推送到 GitHub（statefulai/motion-graph）
- [ ] 8.4 更新 `blueprint/background.md` 和 `blueprint/tasks.md`（勾选完成项）

## 变更文件（v1 范围）

```
styles/dark.py
templates/terminal.py
templates/chat_ui.py
templates/step_flow.py
scripts/generate.py  ← 添加 --dev flag，修复回退策略
examples/test_terminal_chatui.json
examples/step-flow/scene.json + output.svg
.gitignore
```
