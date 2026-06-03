#!/usr/bin/env python3
"""
SVG → static PNG（飞书 / Notion 嵌入用）
需要: pip install cairosvg
"""
import sys
import os

def export_png(svg_path: str, png_path: str = None, scale: float = 2.0):
    try:
        import cairosvg
    except ImportError:
        print("❌ cairosvg 未安装。请运行: pip install cairosvg", file=sys.stderr)
        sys.exit(1)

    if png_path is None:
        png_path = svg_path.replace(".svg", ".png")

    cairosvg.svg2png(url=svg_path, write_to=png_path, scale=scale)
    size_kb = os.path.getsize(png_path) / 1024
    print(f"✅ PNG 导出完成: {png_path} ({size_kb:.0f} KB, {scale}x)")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="SVG → static PNG")
    parser.add_argument("svg", help="输入 SVG 文件")
    parser.add_argument("--output", help="输出 PNG 文件（默认同名 .png）")
    parser.add_argument("--scale", type=float, default=2.0, help="缩放倍数（默认 2x）")
    args = parser.parse_args()
    export_png(args.svg, args.output, args.scale)
