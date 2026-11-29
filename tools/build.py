#!/usr/bin/env python3
"""Builds the SVG images used by README.md.

Run from the repo root:  python3 tools/build.py

The profile is drawn as a Blueprint-style node graph. GitHub only allows one
link per image, so the main graph and the side-projects panel are drawn once
and then cut into slices (same drawing, different viewBox) so each node can
link somewhere different. Edit the data below and re-run to regenerate.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
W = 828

# ---- content -----------------------------------------------------------------

TITLE = "Colby Madrid"
TAGLINE = ["Solo game developer. The lit wire is what I'm", "working on now. Click a project to open it."]

# The three project nodes, top to bottom. `active` marks the lit path.
PROJECTS = [
    {"title": "Kinetic Engine", "active": True},
    {"title": "Getaway Crew", "active": False},
    {"title": "Portfolio Website", "active": False},
]

ABOUT_ROWS = [
    ("Role", "Solo Game Developer", "#f472b6"),
    ("Engine", "Unreal Engine 5", "#56d4dd"),
    ("Languages", "C++, C#, Python", "#bc8cff"),
    ("Coding Since", "2021", "#8ddb6a"),
    ("Studying", "Software Engineering", "#f472b6"),
]
ABOUT_TEXT = [
    "I work alone on design, code, and environments.",
    "Right now most of my time goes into Kinetic, the",
    "engine I want my next games to run on.",
]

STACK = [
    ("Languages", "#2a2145", "#bc8cff", ["C++", "C#", "Blueprints", "Python"]),
    ("Engine and graphics", "#12343a", "#56d4dd", ["Unreal Engine 5", "Vulkan"]),
    ("Tools", "#3a2c12", "#ffb454", ["Rider", "Visual Studio", "Blender", "Claude", "Codex"]),
    ("Operating systems", "#16331f", "#8ddb6a", ["Windows", "macOS"]),
]

SIDE_PROJECTS = [
    ("console-duels", "Console Duels", "C++23", ["Turn-based console fighter", "against an AI opponent"]),
    ("baseline", "Baseline", "C++23", ["Qt 6 and QML desktop app", "starter"]),
    ("all-packed", "All Packed", "C#", ["Desktop packing-list app", "built with Avalonia and .NET"]),
    ("calculator", "Calculator", "C++23", ["Console calculator with", "input validation"]),
]

# ---- drawing helpers -----------------------------------------------------------


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, content, size=12.5, fill="#e6edf3", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{esc(content)}</text>')


def exec_pin(x, cy, filled=True, color="#ffffff"):
    style = f'fill="{color}"' if filled else f'fill="none" stroke="{color}" stroke-width="1.5"'
    return f'<path transform="translate({x} {cy - 7})" d="M2 2 L8 2 L12 7 L8 12 L2 12 Z" {style}/>'


def open_icon(x, y, color):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="M5 2 H2 V11 H11 V8"/>'
            f'<path d="M7.5 1.5 H11.5 V5.5"/><path d="M11.5 1.5 L6 7"/></g>')


def node(x, y, w, h, title, header, active=False, dim=False, link=False):
    """A Blueprint node: rounded body, coloured header strip, title."""
    body = "#161c24" if dim else "#1b222c"
    title_fill = "#dbe6f5" if dim else "#ffffff"
    if active:
        outline = f'stroke="#ffffff" stroke-width="2" filter="url(#glow)"'
    else:
        outline = 'stroke="#05070a" stroke-width="2"'
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{body}" {outline}/>',
        f'<path d="M{x + 1} {y + 31} V{y + 9} a8 8 0 0 1 8 -8 H{x + w - 9} a8 8 0 0 1 8 8 V{y + 31} Z" fill="{header}"/>',
        text(x + 12, y + 21, title, 13.5, title_fill, 500),
    ]
    if link:
        parts.append(open_icon(x + w - 24, y + 9, title_fill))
    return "".join(parts)


def document(w, h, body, view=None):
    """Wrap a drawing in an <svg>. `view` = (x, y, w, h) cuts out a slice."""
    vx, vy, vw, vh = view or (0, 0, w, h)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx} {vy} {vw} {vh}" width="{vw}" height="{vh}">
<defs>
<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0 H0 V20" fill="none" stroke="#141b24"/></pattern>
<filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="#ffffff" flood-opacity="0.55"/></filter>
<clipPath id="panel"><rect width="{w}" height="{h}" rx="10"/></clipPath>
</defs>
<style>
text {{ font-family: {FONT}; }}
.live {{ stroke-dasharray: 10 8; animation: flow 0.9s linear infinite; }}
@keyframes flow {{ to {{ stroke-dashoffset: -18; }} }}
@media (prefers-reduced-motion: reduce) {{ .live {{ animation: none; }} }}
</style>
<g clip-path="url(#panel)">
<rect width="{w}" height="{h}" fill="#0b0f14"/>
<rect width="{w}" height="{h}" fill="url(#grid)"/>
{body}
</g>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="#30363d"/>
</svg>
'''


def write(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")


# ---- main graph ------------------------------------------------------------------

GRAPH_H = 424
PROJECT_X, PROJECT_W, PROJECT_H = 454, 200, 86
PROJECT_Y = [93, 203, 313]          # top of each project node
SWITCH_ROWS = [230, 260, 290]       # y of each Switch output pin
# Slice boundaries: columns split around the project nodes, rows between them.
GRAPH_COLS = [0, 454, 654, W]
GRAPH_ROWS = [0, 191, 301, GRAPH_H]


def graph_body():
    parts = []
    pin_y = [y + 57 for y in PROJECT_Y]

    # Wires first so nodes sit on top of them.
    for i, project in enumerate(PROJECTS):
        y0, y1 = SWITCH_ROWS[i], pin_y[i]
        d = f"M404 {y0} L454 {y1}" if y0 == y1 else f"M404 {y0} C 432 {y0}, 426 {y1}, 454 {y1}"
        if project["active"]:
            parts.append(f'<path class="live" d="{d}" fill="none" stroke="#ffffff" stroke-width="3" filter="url(#glow)"/>')
            parts.append(f'<path class="live" d="M654 {y1} L704 {y1}" fill="none" stroke="#ffffff" stroke-width="3" filter="url(#glow)"/>')
        else:
            parts.append(f'<path d="{d}" fill="none" stroke="#4a5563" stroke-width="2.5"/>')
    parts.append('<path class="live" d="M174 230 L224 230" fill="none" stroke="#ffffff" stroke-width="3" filter="url(#glow)"/>')

    parts.append(text(24, 58, TITLE, 40, "#f0f6fc", 500))
    for i, line in enumerate(TAGLINE):
        parts.append(text(24, 90 + i * 22, line, 14.5, "#b1bac4"))

    # Event Tick
    parts.append(node(24, 173, 150, 86, "Event Tick", "#b42d3a", active=True))
    parts.append(exec_pin(148, 230))

    # Switch on project
    parts.append(node(224, 173, 180, 146, "Switch on project", "#4b5563", active=True))
    parts.append(exec_pin(236, SWITCH_ROWS[0]))
    for i, project in enumerate(PROJECTS):
        lit = project["active"]
        parts.append(text(370, SWITCH_ROWS[i] + 4.5, project["title"], 12.5, "#e6edf3" if lit else "#9aa4af", anchor="end"))
        parts.append(exec_pin(378, SWITCH_ROWS[i], filled=lit, color="#ffffff" if lit else "#9aa4af"))

    # Project nodes
    for i, project in enumerate(PROJECTS):
        lit = project["active"]
        y = PROJECT_Y[i]
        parts.append(node(PROJECT_X, y, PROJECT_W, PROJECT_H, project["title"],
                          "#2563a8" if lit else "#1f4472", active=lit, dim=not lit, link=True))
        parts.append(exec_pin(PROJECT_X + 12, pin_y[i], filled=lit, color="#ffffff" if lit else "#9aa4af"))
        if lit:
            parts.append(exec_pin(PROJECT_X + PROJECT_W - 26, pin_y[i]))
            # Git push sits beside whichever project is lit.
            parts.append(node(704, y, 100, PROJECT_H, "Git push", "#2a7a4b", active=True))
            parts.append(exec_pin(716, pin_y[i]))
    return "".join(parts)


def build_graph():
    body = graph_body()
    write("graph.svg", document(W, GRAPH_H, body))
    for r in range(3):
        for c in range(3):
            view = (GRAPH_COLS[c], GRAPH_ROWS[r], GRAPH_COLS[c + 1] - GRAPH_COLS[c], GRAPH_ROWS[r + 1] - GRAPH_ROWS[r])
            write(f"graph-r{r + 1}c{c + 1}.svg", document(W, GRAPH_H, body, view))


# ---- About Me ----------------------------------------------------------------------

def build_about():
    h = 214
    x, y, w = 24, 16, 350
    parts = [node(x, y, w, 30 + 12 + 27 * len(ABOUT_ROWS) + 10, "Get Developer Info", "#1f5f8b")]
    for i, (label, value, color) in enumerate(ABOUT_ROWS):
        cy = y + 30 + 12 + 27 * i + 13
        parts.append(text(x + 12, cy + 4.5, label, 12.5, "#9aa4af"))
        parts.append(text(x + 138, cy + 4.5, value, 12.5))
        parts.append(f'<circle cx="{x + w - 18}" cy="{cy}" r="5.5" fill="{color}"/>')
    for i, line in enumerate(ABOUT_TEXT):
        parts.append(text(420, 62 + i * 26, line, 16, "#c9d1d9"))
    write("about.svg", document(W, h, "".join(parts)))


# ---- Stack ---------------------------------------------------------------------------

def build_stack():
    row_h, top = 46, 18
    h = top * 2 + row_h * len(STACK) - 10
    parts = []
    for r, (label, fill, pin, items) in enumerate(STACK):
        cy = top + r * row_h + 18
        parts.append(text(24, cy + 4.5, label, 13.5, "#9aa4af"))
        x = 194
        for item in items:
            w = round(len(item) * 8.2) + 56          # estimated text width + padding + pin
            parts.append(f'<rect x="{x}" y="{cy - 18}" width="{w}" height="36" rx="18" fill="{fill}" stroke="#000000"/>')
            parts.append(text(x + 17, cy + 4.5, item, 13.5))
            parts.append(f'<circle cx="{x + w - 20}" cy="{cy}" r="5.5" fill="{pin}"/>')
            x += w + 10
    write("stack.svg", document(W, h, "".join(parts)))


# ---- Side Projects ---------------------------------------------------------------------

SIDE_H = 150
SIDE_COLS = [0, 215, 414, 613, W]


def build_side_projects():
    parts = []
    node_w, node_h = 183, 110
    for i, (_, title, language, lines) in enumerate(SIDE_PROJECTS):
        x, y = 24 + i * (node_w + 16), 20
        parts.append(node(x, y, node_w, node_h, title, "#1f4472", link=True))
        parts.append(text(x + 12, y + 53, language, 12.5))
        for j, line in enumerate(lines):
            parts.append(text(x + 12, y + 72 + j * 18, line, 12, "#9aa4af"))
    body = "".join(parts)
    for i, (slug, *_rest) in enumerate(SIDE_PROJECTS):
        view = (SIDE_COLS[i], 0, SIDE_COLS[i + 1] - SIDE_COLS[i], SIDE_H)
        write(f"side-{slug}.svg", document(W, SIDE_H, body, view))


def stamp_readme():
    """Add ?v=<hash> to every image link in README.md.

    GitHub and browsers cache images by URL, so without this a changed image
    keeps showing its old version for a while. The hash changes whenever any
    image does.
    """
    import hashlib
    import re
    digest = hashlib.sha1()
    for path in sorted(OUT.glob("*.svg")):
        digest.update(path.read_bytes())
    version = digest.hexdigest()[:8]
    readme = OUT.parent / "README.md"
    content = readme.read_text(encoding="utf-8")
    content = re.sub(r'(assets/[\w-]+\.svg)(\?v=\w+)?', rf'\1?v={version}', content)
    readme.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    build_graph()
    build_about()
    build_stack()
    build_side_projects()
    stamp_readme()
    print(f"Wrote {len(list(OUT.glob('*.svg')))} images to {OUT}")
