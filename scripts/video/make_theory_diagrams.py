#!/usr/bin/env python3
"""Generate clean, vector-crisp conceptual theory diagrams for the slides.

Outputs SVG and high-DPI PNG files into ``video/slide_assets/``.
Uses the exact DE261 pastel palette and Inter typography.
"""

from __future__ import annotations

from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "video" / "slide_assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Palette (matching make_slides.py)
GRAY = "#545454"
GRAY_LIGHT = "#8C9296"
BORDER = "#CFD4D8"
CELL_BG = "#FAFBFC"
OBS = "#4A5157"
GREEN = "#2E6417"
GREEN_BG = "#D9F4CD"
BLUE = "#0081CC"
BLUE_BG = "#CAF5F7"
ORANGE = "#CC7A00"
ORANGE_BG = "#FFF3C2"
RED = "#CC0000"
RED_BG = "#FFD6D6"
PURPLE = "#6B3FA0"
PURPLE_BG = "#E9E0F7"
TEAL = "#007A6E"
TEAL_BG = "#D9F2EE"


def _svg_to_png(name: str, svg: str, width: int = 1600) -> None:
    svg_path = ASSETS / f"{name}.svg"
    png_path = ASSETS / f"{name}.png"
    svg_path.write_text(svg, encoding="utf-8")
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=width)
    print(f"Wrote {png_path.name} ({width}px)")


def make_astar_diagram() -> None:
    cs = 84
    ox, oy = 48, 72
    cols, rows = 6, 5
    obstacles = {(3, 2), (3, 3)}
    closed = {(0, 3), (1, 3)}
    open_set = {(2, 1), (3, 1), (2, 3), (1, 2)}

    cells = []
    for r in range(rows):
        for c in range(cols):
            x, y = ox + c * cs, oy + r * cs
            fill = CELL_BG
            if (c, r) in obstacles:
                fill = OBS
            elif (c, r) == (0, 3):
                fill = BLUE_BG
            elif (c, r) == (5, 1):
                fill = GREEN_BG
            elif (c, r) == (2, 2):
                fill = ORANGE_BG
            elif (c, r) in closed:
                fill = "#E6F4FA"
            elif (c, r) in open_set:
                fill = "#FFFBEF"
            cells.append(
                f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" '
                f'fill="{fill}" stroke="{BORDER}" stroke-width="2"/>'
            )

    def ctr(c, r):
        return ox + c * cs + cs / 2, oy + r * cs + cs / 2

    sx, sy = ctr(0, 3)
    m1x, m1y = ctr(1, 3)
    nx, ny = ctr(2, 2)
    gx, gy = ctr(5, 1)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 585" font-family="Inter, DejaVu Sans, sans-serif">
  <rect width="600" height="585" fill="#FFFFFF" rx="12"/>
  <text x="300" y="38" text-anchor="middle" font-size="22" font-weight="700" fill="{GRAY}">Minh họa f(n) = g(n) + h(n)</text>

  {''.join(cells)}

  <!-- g(n) solid path S -> (1,3) -> n(2,2) -->
  <polyline points="{sx},{sy} {m1x},{m1y} {nx},{ny}"
            fill="none" stroke="{BLUE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- h(n) dashed octile estimate n -> G -->
  <line x1="{nx}" y1="{ny}" x2="{gx}" y2="{gy}"
        stroke="{GREEN}" stroke-width="5" stroke-dasharray="11,8" stroke-linecap="round"/>

  <!-- Nodes -->
  <circle cx="{sx}" cy="{sy}" r="22" fill="{BLUE}" />
  <text x="{sx}" y="{sy + 7}" text-anchor="middle" font-size="20" font-weight="700" fill="#FFFFFF">S</text>

  <circle cx="{gx}" cy="{gy}" r="22" fill="{GREEN}" />
  <text x="{gx}" y="{gy + 7}" text-anchor="middle" font-size="20" font-weight="700" fill="#FFFFFF">G</text>

  <circle cx="{nx}" cy="{ny}" r="20" fill="{ORANGE}" />
  <text x="{nx}" y="{ny + 7}" text-anchor="middle" font-size="19" font-weight="700" fill="#FFFFFF">n</text>

  <!-- Callout badges -->
  <rect x="64" y="408" width="145" height="36" rx="8" fill="{BLUE_BG}" stroke="{BLUE}" stroke-width="1.5"/>
  <text x="136.5" y="432" text-anchor="middle" font-size="16" font-weight="700" fill="{BLUE}">g(n) = 2,41</text>

  <rect x="330" y="150" width="150" height="36" rx="8" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.5"/>
  <text x="405" y="174" text-anchor="middle" font-size="16" font-weight="700" fill="{GREEN}">h(n) = 3,41</text>

  <rect x="195" y="196" width="136" height="32" rx="8" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.5"/>
  <text x="263" y="218" text-anchor="middle" font-size="15" font-weight="700" fill="{ORANGE}">f = 5,83</text>

  <!-- Legend bar -->
  <rect x="48" y="514" width="504" height="50" rx="10" fill="#F4F6F8"/>
  <line x1="72" y1="539" x2="104" y2="539" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>
  <text x="114" y="545" font-size="15" font-weight="600" fill="{GRAY}">g: cost đã đi</text>
  <line x1="234" y1="539" x2="266" y2="539" stroke="{GREEN}" stroke-width="4" stroke-dasharray="7,5" stroke-linecap="round"/>
  <text x="276" y="545" font-size="15" font-weight="600" fill="{GRAY}">h: ước lượng</text>
  <rect x="400" y="528" width="22" height="22" rx="4" fill="{OBS}"/>
  <text x="432" y="545" font-size="15" font-weight="600" fill="{GRAY}">obstacle</text>
</svg>'''
    _svg_to_png("theory_astar", svg, width=1500)


def make_theta_diagram() -> None:
    cs = 96
    ox, oy = 48, 86
    cols, rows = 5, 4
    obstacles = {(2, 0), (4, 2)}

    cells = []
    for r in range(rows):
        for c in range(cols):
            x, y = ox + c * cs, oy + r * cs
            fill = OBS if (c, r) in obstacles else CELL_BG
            cells.append(
                f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" '
                f'fill="{fill}" stroke="{BORDER}" stroke-width="2"/>'
            )

    def ctr(c, r):
        return ox + c * cs + cs / 2, oy + r * cs + cs / 2

    px, py = ctr(1, 2)
    sx, sy = ctr(2, 2)
    spx, spy = ctr(3, 1)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 576 560" font-family="Inter, DejaVu Sans, sans-serif">
  <rect width="576" height="560" fill="#FFFFFF" rx="12"/>
  <text x="288" y="40" text-anchor="middle" font-size="22" font-weight="700" fill="{GRAY}">PATH 1 (lưới) vs PATH 2 (LOS shortcut)</text>
  <text x="288" y="66" text-anchor="middle" font-size="15" fill="{GRAY_LIGHT}">So sánh trực tiếp chi phí khi parent(s) nhìn thấy s'</text>

  {''.join(cells)}

  <!-- PATH 1: p -> s -> s' -->
  <polyline points="{px},{py} {sx},{sy} {spx},{spy}"
            fill="none" stroke="{BLUE}" stroke-width="5.5" stroke-dasharray="10,7" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- PATH 2: direct p -> s' -->
  <line x1="{px}" y1="{py}" x2="{spx}" y2="{spy}"
        stroke="{GREEN}" stroke-width="6.5" stroke-linecap="round"/>

  <!-- Nodes -->
  <circle cx="{px}" cy="{py}" r="22" fill="{ORANGE}" />
  <text x="{px}" y="{py + 6}" text-anchor="middle" font-size="17" font-weight="700" fill="#FFFFFF">p</text>

  <circle cx="{sx}" cy="{sy}" r="22" fill="{BLUE}" />
  <text x="{sx}" y="{sy + 6}" text-anchor="middle" font-size="18" font-weight="700" fill="#FFFFFF">s</text>

  <circle cx="{spx}" cy="{spy}" r="22" fill="{GREEN}" />
  <text x="{spx}" y="{spy + 6}" text-anchor="middle" font-size="18" font-weight="700" fill="#FFFFFF">s'</text>

  <!-- Node subtitle tags -->
  <text x="{px}" y="{py + 42}" text-anchor="middle" font-size="14" font-weight="600" fill="{ORANGE}">parent(s)</text>

  <!-- Cost pills -->
  <rect x="48" y="486" width="230" height="54" rx="10" fill="{BLUE_BG}" stroke="{BLUE}" stroke-width="1.5"/>
  <text x="163" y="510" text-anchor="middle" font-size="15" font-weight="700" fill="{BLUE}">PATH 1: p → s → s'</text>
  <text x="163" y="530" text-anchor="middle" font-size="14" fill="{GRAY}">cost = 1 + √2 ≈ 2,41</text>

  <rect x="298" y="486" width="230" height="54" rx="10" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.5"/>
  <text x="413" y="510" text-anchor="middle" font-size="15" font-weight="700" fill="{GREEN}">PATH 2: p → s' (LOS ✓)</text>
  <text x="413" y="530" text-anchor="middle" font-size="14" fill="{GRAY}">cost = √5 ≈ 2,24 (ngắn hơn)</text>
</svg>'''
    _svg_to_png("theory_theta", svg, width=1500)


def make_jps_diagram() -> None:
    cs = 84
    y0 = 96

    def draw_grid(ox, title, subtitle, cells_spec, arrow_from, arrow_to):
        parts = [
            f'<text x="{ox + 1.5*cs}" y="52" text-anchor="middle" font-size="20" font-weight="700" fill="{GRAY}">{title}</text>',
            f'<text x="{ox + 1.5*cs}" y="76" text-anchor="middle" font-size="14" fill="{GRAY_LIGHT}">{subtitle}</text>',
        ]
        for r in range(3):
            for c in range(3):
                x, y = ox + c * cs, y0 + r * cs
                kind = cells_spec.get((c, r), "prune")
                if kind == "obs":
                    fill, label, fg = OBS, "", "#FFFFFF"
                elif kind == "p":
                    fill, label, fg = "#E8ECEF", "p", GRAY
                elif kind == "x":
                    fill, label, fg = GREEN_BG, "x", GREEN
                elif kind == "nat":
                    fill, label, fg = BLUE_BG, "N", BLUE
                elif kind == "for":
                    fill, label, fg = ORANGE_BG, "F", ORANGE
                else:
                    fill, label, fg = "#F5F6F7", "×", "#B0B7BC"
                parts.append(
                    f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" '
                    f'fill="{fill}" stroke="{BORDER}" stroke-width="2"/>'
                )
                if label:
                    parts.append(
                        f'<text x="{x + cs/2}" y="{y + cs/2 + 8}" text-anchor="middle" '
                        f'font-size="24" font-weight="700" fill="{fg}">{label}</text>'
                    )

        # Arrival arrow (start clear of 'p', end clear of 'x')
        fc, fr = arrow_from
        tc, tr = arrow_to
        fx, fy = ox + fc * cs + cs / 2 + (tc - fc) * 18, y0 + fr * cs + cs / 2 + (tr - fr) * 18
        tx, ty = ox + tc * cs + cs / 2 - (tc - fc) * 19, y0 + tr * cs + cs / 2 - (tr - fr) * 19
        parts.append(
            f'<line x1="{fx}" y1="{fy}" x2="{tx}" y2="{ty}" '
            f'stroke="{GREEN}" stroke-width="4.5" stroke-linecap="round" marker-end="url(#arr)"/>'
        )
        return "".join(parts)

    left = draw_grid(
        48,
        "Đi thẳng (→)",
        "1 natural · có forced khi có obstacle",
        {
            (0, 0): "obs", (1, 0): "for", (2, 0): "for",
            (0, 1): "p",   (1, 1): "x",   (2, 1): "nat",
            (0, 2): "prune", (1, 2): "prune", (2, 2): "prune",
        },
        (0, 1), (1, 1)
    )
    right = draw_grid(
        348,
        "Đi chéo (↗)",
        "3 natural · 0 forced (no corner cutting)",
        {
            (0, 0): "prune", (1, 0): "nat", (2, 0): "nat",
            (0, 1): "nat_side", (1, 1): "x", (2, 1): "nat",
            (0, 2): "p", (1, 2): "nat_side", (2, 2): "prune",
        },
        (0, 2), (1, 1)
    )
    # Mark required free side cells subtly in right grid
    right = right.replace("nat_side", "prune")
    # Actually let's replace with explicit free side text for clarity
    right_extra = (
        f'<rect x="{348}" y="{y0 + cs}" width="{cs}" height="{cs}" fill="{CELL_BG}" stroke="{BORDER}" stroke-width="2"/>'
        f'<text x="{348 + cs/2}" y="{y0 + 1.5*cs + 5}" text-anchor="middle" font-size="13" font-weight="600" fill="{GRAY_LIGHT}">free</text>'
        f'<rect x="{348 + cs}" y="{y0 + 2*cs}" width="{cs}" height="{cs}" fill="{CELL_BG}" stroke="{BORDER}" stroke-width="2"/>'
        f'<text x="{348 + 1.5*cs}" y="{y0 + 2.5*cs + 5}" text-anchor="middle" font-size="13" font-weight="600" fill="{GRAY_LIGHT}">free</text>'
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 648 450" font-family="Inter, DejaVu Sans, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{GREEN}"/>
    </marker>
  </defs>
  <rect width="648" height="450" fill="#FFFFFF" rx="12"/>
  {left}
  {right}
  {right_extra}

  <!-- Legend -->
  <rect x="48" y="382" width="552" height="46" rx="10" fill="#F4F6F8"/>
  <rect x="70" y="394" width="22" height="22" rx="4" fill="{BLUE_BG}" stroke="{BLUE}" stroke-width="1.2"/>
  <text x="100" y="410" font-size="14" font-weight="600" fill="{GRAY}">N: natural</text>
  <rect x="196" y="394" width="22" height="22" rx="4" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.2"/>
  <text x="226" y="410" font-size="14" font-weight="600" fill="{GRAY}">F: forced</text>
  <rect x="318" y="394" width="22" height="22" rx="4" fill="#F5F6F7" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="348" y="410" font-size="14" font-weight="600" fill="{GRAY}">×: bị prune</text>
  <rect x="454" y="394" width="22" height="22" rx="4" fill="{OBS}"/>
  <text x="484" y="410" font-size="14" font-weight="600" fill="{GRAY}">obstacle</text>
</svg>'''
    _svg_to_png("theory_jps", svg, width=1600)


def make_aco_diagram() -> None:
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 470" font-family="Inter, DejaVu Sans, sans-serif">
  <defs>
    <marker id="ab" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{PURPLE}"/>
    </marker>
    <marker id="ag" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{GREEN}"/>
    </marker>
    <marker id="ao" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{GRAY_LIGHT}"/>
    </marker>
  </defs>
  <rect width="640" height="470" fill="#FFFFFF" rx="12"/>
  <text x="320" y="36" text-anchor="middle" font-size="21" font-weight="700" fill="{GRAY}">Cơ chế chọn cạnh &amp; vòng lặp ACO</text>

  <!-- Decision graph box -->
  <rect x="34" y="54" width="572" height="248" rx="12" fill="#FAFBFD" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="320" y="84" text-anchor="middle" font-size="16" font-weight="700" fill="{PURPLE}" font-family="DejaVu Sans, Inter, sans-serif">p(u → v) ∝ τ(u,v)^α · η(u,v)^β</text>

  <!-- Edges from u to v1, v2, v3 -->
  <line x1="168" y1="176" x2="352" y2="120" stroke="{GRAY_LIGHT}" stroke-width="2.5" stroke-dasharray="6,5" marker-end="url(#ao)"/>
  <line x1="168" y1="184" x2="348" y2="184" stroke="{GREEN}" stroke-width="6" marker-end="url(#ag)"/>
  <line x1="168" y1="194" x2="352" y2="250" stroke="{PURPLE}" stroke-width="3.5" marker-end="url(#ab)"/>

  <!-- Edge probability labels in crisp white pills -->
  <rect x="200" y="108" width="118" height="22" rx="6" fill="#FFFFFF" stroke="{BORDER}" stroke-width="1"/>
  <text x="259" y="123" text-anchor="middle" font-size="12" font-weight="600" fill="{GRAY_LIGHT}">τ thấp · p ≈ 12%</text>
  <rect x="200" y="156" width="118" height="22" rx="6" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1"/>
  <text x="259" y="171" text-anchor="middle" font-size="12" font-weight="700" fill="{GREEN}">τ cao · p ≈ 68%</text>
  <rect x="200" y="236" width="118" height="22" rx="6" fill="{PURPLE_BG}" stroke="{PURPLE}" stroke-width="1"/>
  <text x="259" y="251" text-anchor="middle" font-size="12" font-weight="600" fill="{PURPLE}">τ vừa · p ≈ 20%</text>

  <!-- Node u -->
  <circle cx="140" cy="184" r="28" fill="{PURPLE_BG}" stroke="{PURPLE}" stroke-width="3"/>
  <text x="140" y="191" text-anchor="middle" font-size="22" font-weight="700" fill="{PURPLE}">u</text>
  <text x="140" y="232" text-anchor="middle" font-size="13" font-weight="600" fill="{GRAY}">ô hiện tại</text>

  <!-- Candidate nodes -->
  <circle cx="380" cy="122" r="20" fill="#FFFFFF" stroke="{GRAY_LIGHT}" stroke-width="2.5"/>
  <text x="380" y="128" text-anchor="middle" font-size="16" font-weight="700" fill="{GRAY_LIGHT}">v₁</text>
  <circle cx="380" cy="184" r="22" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="3"/>
  <text x="380" y="190" text-anchor="middle" font-size="16" font-weight="700" fill="{GREEN}">v₂</text>
  <circle cx="380" cy="248" r="20" fill="{PURPLE_BG}" stroke="{PURPLE}" stroke-width="2.5"/>
  <text x="380" y="254" text-anchor="middle" font-size="16" font-weight="700" fill="{PURPLE}">v₃</text>

  <!-- Hint label on right -->
  <rect x="430" y="138" width="154" height="92" rx="10" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.5"/>
  <text x="507" y="166" text-anchor="middle" font-size="13" font-weight="700" fill="{ORANGE}">τ: pheromone</text>
  <text x="507" y="188" text-anchor="middle" font-size="13" font-weight="700" fill="{ORANGE}">η: heuristic</text>
  <text x="507" y="212" text-anchor="middle" font-size="12" fill="{GRAY}">Chỉ xét ô chưa thăm</text>

  <!-- 4-step iteration cycle -->
  <rect x="34" y="330" width="128" height="92" rx="10" fill="{BLUE_BG}" stroke="{BLUE}" stroke-width="1.8"/>
  <text x="98" y="362" text-anchor="middle" font-size="14" font-weight="700" fill="{BLUE}">1. Xây path</text>
  <text x="98" y="386" text-anchor="middle" font-size="12" fill="{GRAY}">n_ants lấy mẫu</text>
  <text x="98" y="404" text-anchor="middle" font-size="12" fill="{GRAY}">cấm chu trình</text>

  <line x1="166" y1="376" x2="180" y2="376" stroke="{GRAY}" stroke-width="2.5" marker-end="url(#ao)"/>

  <rect x="184" y="330" width="128" height="92" rx="10" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.8"/>
  <text x="248" y="362" text-anchor="middle" font-size="14" font-weight="700" fill="{ORANGE}">2. Bay hơi</text>
  <text x="248" y="386" text-anchor="middle" font-size="12" fill="{GRAY}">τ ← (1 − ρ) τ</text>
  <text x="248" y="404" text-anchor="middle" font-size="12" fill="{GRAY}">cơ chế lazy</text>

  <line x1="316" y1="376" x2="330" y2="376" stroke="{GRAY}" stroke-width="2.5" marker-end="url(#ao)"/>

  <rect x="334" y="330" width="128" height="92" rx="10" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.8"/>
  <text x="398" y="362" text-anchor="middle" font-size="14" font-weight="700" fill="{GREEN}">3. Deposit</text>
  <text x="398" y="386" text-anchor="middle" font-size="12" fill="{GRAY}">+ Q / L(best)</text>
  <text x="398" y="404" text-anchor="middle" font-size="12" fill="{GRAY}">best-so-far path</text>

  <line x1="466" y1="376" x2="480" y2="376" stroke="{GRAY}" stroke-width="2.5" marker-end="url(#ao)"/>

  <rect x="484" y="330" width="122" height="92" rx="10" fill="{PURPLE_BG}" stroke="{PURPLE}" stroke-width="1.8"/>
  <text x="545" y="362" text-anchor="middle" font-size="14" font-weight="700" fill="{PURPLE}">4. Dừng</text>
  <text x="545" y="386" text-anchor="middle" font-size="12" fill="{GRAY}">hết T_max hoặc</text>
  <text x="545" y="404" text-anchor="middle" font-size="12" fill="{GRAY}">budget 500 ms</text>
</svg>'''
    _svg_to_png("theory_aco", svg, width=1600)


if __name__ == "__main__":
    make_astar_diagram()
    make_theta_diagram()
    make_jps_diagram()
    make_aco_diagram()
