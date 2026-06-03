#!/usr/bin/env python3
"""
motion-graph: 主渲染器
Scene IR (JSON) → animated SVG

用法:
  python3 generate.py --scene-ir scene.json --output output.svg --style dark
  python3 generate.py --scene-ir '{"scenes":[...]}' --output output.svg
"""

import argparse
import json
import sys
import os
import xml.etree.ElementTree as ET

# 导入各场景模板（运行时加载）
TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), '..', 'templates')
sys.path.insert(0, TEMPLATES_DIR)

STYLES_DIR = os.path.join(os.path.dirname(__file__), '..', 'styles')
sys.path.insert(0, STYLES_DIR)


def load_style(style_name: str) -> dict:
    """加载颜色主题"""
    try:
        import importlib
        mod = importlib.import_module(style_name)
        return mod.COLORS
    except ImportError:
        # 默认 dark 主题
        return {
            "BG": "#0f0f0f", "SURFACE": "#161616", "CHAT_BG": "#1e1e1e",
            "SIDEBAR": "#111111", "BORDER": "#2a2a2a", "BUBBLE_U": "#2d2d2d",
            "BUBBLE_A": "#252525", "TEXT_PRI": "#e8e8e8", "TEXT_SEC": "#888888",
            "TEXT_DIM": "#444444", "GREEN": "#22c55e", "CYAN": "#06b6d4",
            "AMBER": "#f59e0b", "ORANGE": "#ea580c", "RED": "#ef4444",
            "PURPLE": "#8b5cf6", "BLUE": "#3b82f6",
        }


def render_scene(scene: dict, meta: dict, colors: dict, scene_index: int, total_scenes: int) -> list:
    """渲染单个场景，返回 SVG 行列表"""
    scene_type = scene.get("type", "terminal")

    # 动态导入对应模板
    try:
        import importlib
        mod = importlib.import_module(scene_type)
        return mod.render(scene, meta, colors, scene_index, total_scenes)
    except ImportError:
        # 回退：渲染占位场景
        W = meta.get("width", 900)
        H = meta.get("height", 580)
        return [
            f'<rect x="0" y="38" width="{W}" height="{H-38}" fill="{colors["SURFACE"]}"/>',
            f'<text x="{W//2}" y="{H//2}" text-anchor="middle" fill="{colors["TEXT_SEC"]}" '
            f'font-size="14" font-family="-apple-system,sans-serif">'
            f'[Scene: {scene_type}]</text>',
        ]


def generate_scene_switch_css(scenes: list, total_duration: float) -> str:
    """生成多场景切换的 CSS keyframes"""
    if len(scenes) == 1:
        return ""

    css_parts = []
    elapsed = 0.0

    for i, scene in enumerate(scenes):
        duration = scene.get("duration", total_duration / len(scenes))
        start_pct = (elapsed / total_duration) * 100
        end_pct = ((elapsed + duration) / total_duration) * 100
        fade_in_pct = start_pct + (0.5 / total_duration * 100)
        fade_out_pct = end_pct - (0.5 / total_duration * 100)

        visible_start = "1" if i == 0 else "0"
        css_parts.append(f"""
.scene-{i} {{
  animation: sc{i}vis {total_duration}s linear infinite;
  opacity: {visible_start};
}}
@keyframes sc{i}vis {{
  0% {{ opacity: {visible_start}; }}
  {start_pct:.1f}% {{ opacity: 0; }}
  {fade_in_pct:.1f}% {{ opacity: 1; }}
  {fade_out_pct:.1f}% {{ opacity: 1; }}
  {end_pct:.1f}% {{ opacity: 0; }}
  100% {{ opacity: 0; }}
}}""")
        elapsed += duration

    return "\n".join(css_parts)


def render_svg(scene_ir: dict) -> str:
    """主渲染函数：Scene IR → animated SVG string"""
    meta = scene_ir.get("meta", {})
    scenes = scene_ir.get("scenes", [])
    style_name = meta.get("style", "dark")

    W = meta.get("width", 900)
    H = meta.get("height", 580)
    total_duration = meta.get("total_duration", 30)

    colors = load_style(style_name)

    lines = []
    lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    lines.append('<defs>')
    lines.append(f'  <clipPath id="main-clip"><rect width="{W}" height="{H}" rx="12"/></clipPath>')
    lines.append('</defs>')

    # 全局 CSS
    scene_switch_css = generate_scene_switch_css(scenes, total_duration)
    lines.append(f'<style>')
    lines.append('  .fade-in { animation: fadeIn 0.3s ease forwards; opacity: 0; }')
    lines.append('  @keyframes fadeIn { from {opacity:0;transform:translateY(4px)} to {opacity:1;transform:translateY(0)} }')
    lines.append('  .cursor { animation: blink 1s step-end infinite; }')
    lines.append('  @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }')
    # 延迟类
    for i in range(50):
        lines.append(f'  .d{i} {{ animation-delay: {i * 0.35:.2f}s; }}')
    lines.append(scene_switch_css)
    lines.append('</style>')

    # 外层背景
    lines.append(f'<rect width="{W}" height="{H}" rx="12" fill="{colors["BG"]}" clip-path="url(#main-clip)"/>')

    # 标题栏（所有场景共享）
    lines.append(f'<rect width="{W}" height="40" fill="#0a0a0a"/>')
    lines.append(f'<rect x="0" y="40" width="{W}" height="1" fill="{colors["BORDER"]}"/>')
    lines.append(f'<circle cx="16" cy="20" r="5.5" fill="#ff5f57"/>')
    lines.append(f'<circle cx="32" cy="20" r="5.5" fill="#febc2e"/>')
    lines.append(f'<circle cx="48" cy="20" r="5.5" fill="#28c840"/>')

    # 渲染各场景
    for i, scene in enumerate(scenes):
        scene_class = f"scene-{i}" if len(scenes) > 1 else ""
        scene_lines = render_scene(scene, meta, colors, i, len(scenes))
        lines.append(f'<g class="{scene_class}">')
        # 场景标题（显示在标题栏）
        title = scene.get("title", meta.get("title", ""))
        lines.append(f'  <text x="{W//2}" y="25" text-anchor="middle" fill="{colors["TEXT_DIM"]}" '
                     f'font-size="12" font-family="-apple-system,sans-serif">{title}</text>')
        lines.extend([f"  {l}" for l in scene_lines])
        lines.append('</g>')

    lines.append('</svg>')
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="motion-graph: Scene IR → animated SVG")
    parser.add_argument("--scene-ir", required=True, help="Scene IR JSON 文件路径或 JSON 字符串")
    parser.add_argument("--output", required=True, help="输出 SVG 文件路径")
    parser.add_argument("--style", default="dark", choices=["dark", "light", "claude", "vscode"],
                        help="视觉主题（默认 dark）")
    args = parser.parse_args()

    # 加载 Scene IR
    if os.path.isfile(args.scene_ir):
        with open(args.scene_ir) as f:
            scene_ir = json.load(f)
    else:
        scene_ir = json.loads(args.scene_ir)

    # 覆盖 style（命令行优先）
    if "meta" not in scene_ir:
        scene_ir["meta"] = {}
    scene_ir["meta"]["style"] = args.style

    # 渲染
    svg_content = render_svg(scene_ir)

    # 验证
    try:
        import io
        ET.parse(io.StringIO(svg_content))
    except ET.ParseError as e:
        print(f"❌ SVG 验证失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 写入
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(svg_content)

    size_kb = len(svg_content) / 1024
    print(f"✅ 生成完成: {args.output} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
