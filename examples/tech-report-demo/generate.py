import xml.etree.ElementTree as ET

def esc(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"','&quot;')

W, H = 900, 580
BG = "#0f0f0f"
TERM_BG = "#161616"
CHAT_BG = "#1e1e1e"
SIDEBAR_BG = "#111111"
USER_BUBBLE = "#2d2d2d"
AI_BUBBLE = "#252525"
BORDER = "#2a2a2a"
TEXT_PRI = "#e8e8e8"
TEXT_SEC = "#888888"
TEXT_DIM = "#444444"
AMBER = "#f59e0b"
GREEN = "#22c55e"
CYAN = "#06b6d4"
DIM = "#555555"
SIDEBAR_W = 190

lines = []
def add(s): lines.append(s)

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add('<defs>')
add(f'  <clipPath id="main-clip"><rect width="{W}" height="{H}" rx="12"/></clipPath>')
add('</defs>')

# ===================== CSS =====================
# Scene 1 = terminal (0-12s), Scene 2 = Claude UI (12-30s), loops every 30s
SCENE1_DUR = "12s"
SCENE2_DUR = "18s"
TOTAL = "30s"

css = '<style>\n'
# Scene switching
css += f'.scene1 {{ animation: sc1vis {TOTAL} linear infinite; }}\n'
css += f'@keyframes sc1vis {{ 0% {{opacity:1}} 36% {{opacity:1}} 40% {{opacity:0}} 100% {{opacity:0}} }}\n'
css += f'.scene2 {{ animation: sc2vis {TOTAL} linear infinite; opacity:0; }}\n'
css += f'@keyframes sc2vis {{ 0% {{opacity:0}} 40% {{opacity:0}} 44% {{opacity:1}} 96% {{opacity:1}} 100% {{opacity:0}} }}\n'

# Terminal line animations - appear within scene1 (0-12s)
term_lines_timing = [
    (0.3, 0.5),   # prompt + command
    (1.5, 0.4),   # resolving
    (2.2, 0.3),   # fetching
    (3.0, 0.3),   # installing agent
    (3.6, 0.3),   # installing claude
    (4.2, 0.3),   # installing codex
    (4.8, 0.3),   # installing cursor
    (5.5, 0.5),   # success
    (6.5, 0.4),   # agents count
    (7.2, 0.5),   # done msg
]
for i, (start, dur) in enumerate(term_lines_timing):
    pct_start = start / 30 * 100
    pct_end = 38
    css += f'.tl{i} {{ animation: tl{i}anim {TOTAL} linear infinite; opacity:0; }}\n'
    css += f'@keyframes tl{i}anim {{ 0%{{opacity:0}} {pct_start:.1f}%{{opacity:0}} {(pct_start+1):.1f}%{{opacity:1}} {pct_end}%{{opacity:1}} 40%{{opacity:0}} 100%{{opacity:0}} }}\n'

# Claude UI line animations - appear within scene2 (12-30s = 40%-100%)
chat_lines_timing = [
    (0.0, 0.4),  # user message  (offset from scene2 start)
    (1.2, 0.3),  # claude bubble header
    (2.0, 0.3),  # step 1
    (2.6, 0.2),  # plugin 1
    (2.9, 0.2),  # plugin 2
    (3.3, 0.3),  # plugins ready
    (3.9, 0.3),  # step 2
    (4.5, 0.3),  # step 3
    (5.0, 0.2),  # section 1-6 (batch)
    (5.5, 0.2),  # section 2
    (5.8, 0.2),  # section 3
    (6.1, 0.2),  # section 4
    (6.4, 0.2),  # section 5
    (6.7, 0.2),  # section 6
    (7.5, 0.4),  # step 4
    (8.2, 0.3),  # diagram 1
    (9.0, 0.3),  # diagram 2
    (9.8, 0.3),  # step 6
    (10.5, 0.3), # step 7
    (11.2, 0.3), # output path
    (11.8, 0.4), # success
]
SCENE2_OFFSET = 12.0  # scene 2 starts at 12s
for i, (rel_start, dur) in enumerate(chat_lines_timing):
    abs_start = SCENE2_OFFSET + rel_start
    pct_start = abs_start / 30 * 100
    pct_end = 96
    css += f'.cl{i} {{ animation: cl{i}anim {TOTAL} linear infinite; opacity:0; }}\n'
    css += f'@keyframes cl{i}anim {{ 0%{{opacity:0}} {pct_start:.1f}%{{opacity:0}} {(pct_start+0.5):.1f}%{{opacity:1}} {pct_end}%{{opacity:1}} 100%{{opacity:0}} }}\n'

css += '.cursor { animation: blink 1s step-end infinite; }\n'
css += '@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }\n'
css += '</style>\n'
add(css)

# ===================== OUTER CHROME =====================
add(f'<rect width="{W}" height="{H}" rx="12" fill="{BG}" clip-path="url(#main-clip)"/>')
# Title bar (always visible)
add(f'<rect width="{W}" height="38" fill="#0a0a0a"/>')
add(f'<rect x="0" y="38" width="{W}" height="1" fill="{BORDER}"/>')
add(f'<circle cx="16" cy="19" r="5.5" fill="#ff5f57"/>')
add(f'<circle cx="32" cy="19" r="5.5" fill="#febc2e"/>')
add(f'<circle cx="48" cy="19" r="5.5" fill="#28c840"/>')

# ===================== SCENE 1: TERMINAL =====================
add(f'<g class="scene1">')
add(f'  <text x="{W//2}" y="23" text-anchor="middle" fill="{TEXT_DIM}" font-size="12" font-family="-apple-system,monospace">bash — 120×30</text>')
add(f'  <rect x="0" y="39" width="{W}" height="{H-39}" fill="{TERM_BG}"/>')

TX = 24
TY = 74
TLH = 24
PROMPT = f'<tspan fill="{GREEN}">❯</tspan><tspan fill="{TEXT_SEC}"> </tspan>'

def term_line(content_parts, cls, y):
    tspans = "".join(f'<tspan fill="{c}" {"font-weight=\"600\"" if b else ""}>{esc(t)}</tspan>' for t,c,b in content_parts)
    add(f'  <text x="{TX}" y="{y}" font-size="13" font-family="Menlo,Monaco,monospace" class="{cls}">{tspans}</text>')

# Line 0: prompt + command
term_line([
    ("❯ ", GREEN, False),
    ("npx", CYAN, False),
    (" skills add ", TEXT_PRI, False),
    ("statefulai/tech-report", AMBER, True),
    (" -g", TEXT_PRI, False),
], "tl0", TY)
TY += TLH

# Line 1: resolving
term_line([("  Resolving ", DIM, False), ("statefulai/tech-report", TEXT_SEC, False), (" from GitHub...", DIM, False)], "tl1", TY)
TY += TLH

# Line 2: fetching
term_line([("  Fetching latest release ", DIM, False), ("v1.3.0", GREEN, False), ("...", DIM, False)], "tl2", TY)
TY += TLH

# Lines 3-6: installing to hosts
for i, host in enumerate(["~/.agents/skills/", "~/.claude/skills/", "~/.codex/skills/", "~/.cursor/skills/"]):
    term_line([
        ("  ✓ Installed to ", GREEN, False),
        (host, TEXT_SEC, False),
        ("tech-report", AMBER, False),
    ], f"tl{3+i}", TY)
    TY += TLH

TY += 6
# Line 7: success
term_line([
    ("  ✅ ", GREEN, False),
    ("tech-report", AMBER, True),
    (" installed to ", TEXT_PRI, False),
    ("4 hosts", GREEN, True),
], "tl7", TY)
TY += TLH

# Line 8: skill count
term_line([
    ("  Skills active: ", DIM, False),
    ("fireworks-tech-graph", CYAN, False),
    ("  doc-to-sketch", CYAN, False),
    ("  feishu-docs", CYAN, False),
], "tl8", TY)
TY += TLH + 12

# Line 9: next step hint
term_line([
    ("  💡 Now use ", DIM, False),
    ("@report", AMBER, True),
    (" in Claude, Cursor, or Codex to generate reports.", DIM, False),
], "tl9", TY)

add(f'</g>') # end scene1

# ===================== SCENE 2: CLAUDE UI =====================
add(f'<g class="scene2">')
add(f'  <text x="{W//2}" y="23" text-anchor="middle" fill="{TEXT_DIM}" font-size="12" font-family="-apple-system,sans-serif">claude.ai</text>')

# Sidebar
add(f'  <rect x="0" y="39" width="{SIDEBAR_W}" height="{H-39}" fill="{SIDEBAR_BG}"/>')
add(f'  <rect x="{SIDEBAR_W}" y="39" width="1" height="{H-39}" fill="{BORDER}"/>')
add(f'  <text x="12" y="62" fill="{TEXT_DIM}" font-size="10" font-family="-apple-system,sans-serif" font-weight="600" letter-spacing="0.5">PROJECTS</text>')
add(f'  <rect x="5" y="68" width="{SIDEBAR_W-10}" height="32" rx="5" fill="#1f1a10"/>')
add(f'  <rect x="5" y="68" width="3" height="32" rx="1.5" fill="{AMBER}"/>')
add(f'  <text x="14" y="84" fill="{TEXT_PRI}" font-size="12" font-family="-apple-system,sans-serif" font-weight="500">tech-report</text>')
add(f'  <text x="14" y="96" fill="{TEXT_SEC}" font-size="10" font-family="-apple-system,sans-serif">arch analysis</text>')
for i, item in enumerate(["data-sprite-portal", "api-design"]):
    y = 112 + i * 30
    add(f'  <text x="12" y="{y+14}" fill="{TEXT_DIM}" font-size="11" font-family="-apple-system,sans-serif">{esc(item)}</text>')
add(f'  <circle cx="18" cy="{H-18}" r="11" fill="#1f1a10"/>')
add(f'  <text x="18" y="{H-13}" text-anchor="middle" fill="{AMBER}" font-size="10" font-family="-apple-system,sans-serif" font-weight="700">W</text>')
add(f'  <text x="34" y="{H-22}" fill="{TEXT_PRI}" font-size="11" font-family="-apple-system,sans-serif">weixin.li</text>')
add(f'  <text x="34" y="{H-10}" fill="{DIM}" font-size="10" font-family="-apple-system,sans-serif">Pro</text>')

# Chat area
CX = SIDEBAR_W + 1
CW = W - CX
add(f'  <rect x="{CX}" y="39" width="{CW}" height="{H-39}" fill="{CHAT_BG}"/>')
# Header
add(f'  <rect x="{CX}" y="39" width="{CW}" height="44" fill="{CHAT_BG}"/>')
add(f'  <rect x="{CX}" y="83" width="{CW}" height="1" fill="{BORDER}"/>')
add(f'  <text x="{CX+12}" y="60" fill="{TEXT_PRI}" font-size="13" font-family="-apple-system,sans-serif" font-weight="600">tech-report 架构分析</text>')
add(f'  <text x="{CX+12}" y="75" fill="{TEXT_SEC}" font-size="10" font-family="-apple-system,sans-serif">Claude Sonnet 4.5</text>')
add(f'  <rect x="{W-146}" y="51" width="106" height="17" rx="8.5" fill="#0d1f0d"/>')
add(f'  <circle cx="{W-136}" cy="59.5" r="3.5" fill="{GREEN}"/>')
add(f'  <text x="{W-129}" y="63" fill="{GREEN}" font-size="10" font-family="-apple-system,sans-serif">3 skills active</text>')

# User message
UM_Y = 92
add(f'  <g class="cl0">')
add(f'    <rect x="{CX+10}" y="{UM_Y}" width="{CW-20}" height="48" rx="7" fill="{USER_BUBBLE}"/>')
add(f'    <circle cx="{CX+22}" cy="{UM_Y+14}" r="8" fill="#1f1a10"/>')
add(f'    <text x="{CX+22}" y="{UM_Y+18}" text-anchor="middle" fill="{AMBER}" font-size="9" font-family="-apple-system,sans-serif" font-weight="700">W</text>')
add(f'    <text x="{CX+36}" y="{UM_Y+13}" fill="{TEXT_SEC}" font-size="10" font-family="-apple-system,sans-serif">weixin.li</text>')
add(f'    <text x="{CX+36}" y="{UM_Y+30}" font-size="12" font-family="-apple-system,monospace"><tspan fill="{AMBER}" font-weight="600">@report</tspan><tspan fill="{TEXT_PRI}"> 分析 tech-report 项目架构，生成图表</tspan></text>')
add(f'    <text x="{CX+36}" y="{UM_Y+44}" fill="{TEXT_DIM}" font-size="10" font-family="-apple-system,sans-serif">今天 16:20</text>')
add(f'  </g>')

# Claude bubble
AI_Y = 150
add(f'  <g class="cl1">')
add(f'    <rect x="{CX+10}" y="{AI_Y}" width="{CW-20}" height="372" rx="7" fill="{AI_BUBBLE}"/>')
add(f'    <circle cx="{CX+22}" cy="{AI_Y+14}" r="8" fill="#1f1a10"/>')
add(f'    <text x="{CX+22}" y="{AI_Y+18}" text-anchor="middle" fill="{AMBER}" font-size="10" font-family="-apple-system,sans-serif" font-weight="700">C</text>')
add(f'    <text x="{CX+36}" y="{AI_Y+12}" fill="{TEXT_PRI}" font-size="11" font-family="-apple-system,sans-serif" font-weight="500">Claude</text>')
add(f'    <text x="{CX+36}" y="{AI_Y+24}" fill="{TEXT_DIM}" font-size="9" font-family="-apple-system,sans-serif">tech-report skill</text>')
add(f'  </g>')

RX2 = CX + 22
RY2 = AI_Y + 40
LH2 = 20

def chat_line(parts, cls, size=11, indent=0):
    global RY2
    tspans = "".join(f'<tspan fill="{c}" {"font-weight=\"600\"" if b else ""}>{esc(t)}</tspan>' for t,c,b in parts)
    add(f'  <text x="{RX2+indent}" y="{RY2}" font-size="{size}" font-family="-apple-system,monospace" class="{cls}">{tspans}</text>')
    RY2 += LH2

def chat_gap(n=4):
    global RY2
    RY2 += n

chat_line([("Step 1", CYAN, True), (" — Resolve Plugins", TEXT_SEC, False)], "cl2", size=12)
chat_line([("  fireworks-tech-graph", TEXT_PRI, False), ("  →  diagram", GREEN, False)], "cl3", size=10, indent=8)
chat_line([("  doc-to-sketch", TEXT_PRI, False), ("         →  illustration", GREEN, False)], "cl4", size=10, indent=8)
chat_line([("  3 plugins ready ✓", GREEN, True)], "cl5", size=10, indent=8)
chat_gap(4)

chat_line([("Step 2", CYAN, True), (" — Spine: ", TEXT_SEC, False), ("architecture", AMBER, True)], "cl6", size=12)
chat_gap(4)

chat_line([("Step 3", CYAN, True), (" — Sections", TEXT_SEC, False)], "cl7", size=12)
sections = ["系统定位", "架构总览", "核心组件", "数据流", "设计决策", "总结"]
for i, sec in enumerate(sections):
    chat_line([("• " + sec, TEXT_SEC, False)], f"cl{8+i}", size=10, indent=10)
chat_gap(4)

chat_line([("Step 4", CYAN, True), (" — fireworks-tech-graph 生成图表", TEXT_SEC, False)], "cl14", size=12)
chat_line([("  ✓ arch-overview.svg", GREEN, False), ("  (960×600, Style 2 Dark)", TEXT_DIM, False)], "cl15", size=10, indent=8)
chat_line([("  ✓ execution-flow.svg", GREEN, False), ("  (960×600, Style 2 Dark)", TEXT_DIM, False)], "cl16", size=10, indent=8)
chat_gap(4)

chat_line([("Step 6", CYAN, True), (" — Consistency Gate  ", TEXT_SEC, False), ("5/5 passed ✓", GREEN, True)], "cl17", size=12)
chat_gap(4)

chat_line([("Step 7", CYAN, True), (" — Output", TEXT_SEC, False)], "cl18", size=12)
chat_line([("reports/2026-05-25_architecture_self-analysis/report.md", TEXT_PRI, True)], "cl19", size=10, indent=8)
chat_gap(6)

# Success bg
add(f'  <rect x="{RX2-2}" y="{RY2-13}" width="{CW-40}" height="20" rx="3" fill="#052e16" class="cl20"/>')
chat_line([("✅ 报告生成完成  ", GREEN, True), ("查看 reports/ 目录 →", TEXT_SEC, False)], "cl20", size=11)

# Input box
IN_Y = H - 46
add(f'  <rect x="{CX+10}" y="{IN_Y}" width="{CW-20}" height="32" rx="16" fill="{USER_BUBBLE}" stroke="{BORDER}" stroke-width="1"/>')
add(f'  <text x="{CX+24}" y="{IN_Y+21}" fill="{TEXT_DIM}" font-size="11" font-family="-apple-system,sans-serif">@report 继续分析...</text>')
add(f'  <rect x="{CX+24}" y="{IN_Y+9}" width="1" height="14" fill="{AMBER}" class="cursor"/>')
add(f'  <circle cx="{W-20}" cy="{IN_Y+16}" r="12" fill="#d97706"/>')
add(f'  <text x="{W-20}" y="{IN_Y+21}" text-anchor="middle" fill="white" font-size="13" font-family="-apple-system,sans-serif">↑</text>')

add(f'</g>') # end scene2

add('</svg>')

svg_content = '\n'.join(lines)
with open('/tmp/full-demo.svg', 'w', encoding='utf-8') as f:
    f.write(svg_content)

ET.parse('/tmp/full-demo.svg')
print(f"Valid: {len(lines)} lines, {len(svg_content)//1024}KB")
