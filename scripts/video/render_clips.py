#!/usr/bin/env python3
"""Render the Pathfinding demo clips from real algorithm traces.

The script uses only Python stdlib for the search and Pillow for drawing.  It
renders 1920x1080 frames at 30 fps and encodes H.264 MP4 using the ffmpeg
binary bundled with ``imageio-ffmpeg`` in the report-tools venv.

Run from ``Pathfinding/`` with the report-tools Python:

    ../.report-tools/venv/bin/python scripts/video/render_clips.py --preview
    ../.report-tools/venv/bin/python scripts/video/render_clips.py

The preview mode writes selected stills to ``video/preview/``.  The default
mode renders all four clips into ``video/clips/`` and final stills into
``video/stills/``.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Iterator, Sequence

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from pathfinding.grid import load_movingai_map  # noqa: E402

try:  # only needed for encoding, not for previewing
    import imageio_ffmpeg  # type: ignore
except Exception:  # pragma: no cover
    imageio_ffmpeg = None

W, H = 1920, 1080
FPS = 30

BG = (246, 243, 236)
PANEL = (252, 251, 247)
INK = (27, 39, 51)
MUTED = (102, 115, 130)
BORDER = (209, 202, 189)
FREE = (249, 247, 241)
OBSTACLE = (43, 53, 70)
CLOSED = (139, 196, 233)
FRONTIER = (245, 197, 67)
PATH = (213, 60, 39)
START = (38, 150, 139)
GOAL = (207, 59, 125)
JUMP = (238, 143, 47)
ACCENT = (28, 96, 150)
OPT = (48, 132, 103)
WHITE = (255, 255, 255)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


@lru_cache(maxsize=128)
def font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_MONO if mono else (FONT_BOLD if bold else FONT_REG)
    return ImageFont.truetype(path, size)


def text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    s: str,
    size: int,
    fill=INK,
    bold: bool = False,
    anchor: str = "la",
    mono: bool = False,
) -> None:
    draw.text(xy, s, font=font(size, bold=bold, mono=mono), fill=fill, anchor=anchor)


def fmt_int(n: int | None) -> str:
    if n is None:
        return "—"
    return f"{n:,}".replace(",", ".")


def fmt_cost(x: float | None) -> str:
    if x is None or not math.isfinite(float(x)):
        return "—"
    return f"{x:.2f}".replace(".", ",")


def fmt_float(x: float | None, nd: int = 2) -> str:
    if x is None or not math.isfinite(float(x)):
        return "—"
    return f"{x:.{nd}f}".replace(".", ",")


# ------------------------------------------------------------------ snapshots


@dataclass(frozen=True)
class Snap:
    closed: frozenset
    frontier: frozenset
    jumps: tuple
    expanded: int
    current: tuple | None
    current_g: float | None
    current_h: float | None
    current_f: float | None
    open_size: int | None
    finished: bool
    path: tuple
    final: dict


def collect_snapshots(events: Sequence[dict], targets: Iterable[int]) -> dict[int, Snap]:
    """Replay the event stream and keep a state after ``k`` expansions."""
    wanted = {int(t) for t in targets}
    snaps: dict[int, Snap] = {}
    closed: set[tuple[int, int]] = set()
    frontier: set[tuple[int, int]] = set()
    jumps: list[tuple[tuple[int, int], tuple[int, int], int]] = []
    expanded = 0
    current = None
    current_g = current_h = current_f = None
    open_size = None
    finished = False
    path: tuple = ()
    final: dict = {}

    def save() -> None:
        if expanded in wanted and expanded not in snaps:
            snaps[expanded] = Snap(
                closed=frozenset(closed),
                frontier=frozenset(frontier),
                jumps=tuple(jumps),
                expanded=expanded,
                current=current,
                current_g=current_g,
                current_h=current_h,
                current_f=current_f,
                open_size=open_size,
                finished=finished,
                path=path,
                final=dict(final),
            )

    for event in events:
        kind = event["kind"]
        if kind == "expand":
            # State after all events of the previous expansion, before the
            # next one starts.
            save()
            node = tuple(event["node"])
            closed.add(node)
            frontier.discard(node)
            expanded += 1
            current = node
            current_g = event.get("g")
            current_h = event.get("h")
            current_f = event.get("f", (current_h or 0.0) + (current_g or 0.0))
            open_size = event.get("open_size")
        elif kind == "push":
            node = tuple(event["node"])
            if node not in closed:
                frontier.add(node)
        elif kind == "jump":
            jumps.append((tuple(event["start"]), tuple(event["end"]), expanded))
        elif kind == "finish":
            finished = bool(event.get("success"))
            path = tuple(tuple(p) for p in event.get("path", ()))
            final = event

    save()
    return snaps


# ------------------------------------------------------------------ map view


class MapView:
    def __init__(
        self,
        grid,
        viewport: dict,
        cell: int,
        start: tuple[int, int],
        goal: tuple[int, int],
    ) -> None:
        self.grid = grid
        self.x0 = int(viewport["x0"])
        self.y0 = int(viewport["y0"])
        self.size = int(viewport["size"])
        self.cell = cell
        self.px = self.size * cell
        self.start = tuple(start)
        self.goal = tuple(goal)
        self.marker_r = max(6, round(cell * 1.05))
        self.base = Image.new("RGBA", (self.px, self.px), FREE)
        d = ImageDraw.Draw(self.base)
        for ry in range(self.size):
            gy = self.y0 + ry
            for rx in range(self.size):
                gx = self.x0 + rx
                if not grid.is_walkable(gx, gy):
                    d.rectangle(
                        [rx * cell, ry * cell, (rx + 1) * cell - 1, (ry + 1) * cell - 1],
                        fill=OBSTACLE,
                    )

    def visible(self, p: tuple[int, int]) -> bool:
        return (
            self.x0 <= p[0] < self.x0 + self.size
            and self.y0 <= p[1] < self.y0 + self.size
        )

    def center(self, p: tuple[int, int]) -> tuple[float, float]:
        return (
            (p[0] - self.x0) * self.cell + self.cell / 2.0,
            (p[1] - self.y0) * self.cell + self.cell / 2.0,
        )

    def cell_rect(self, p: tuple[int, int]):
        rx = p[0] - self.x0
        ry = p[1] - self.y0
        return [
            rx * self.cell,
            ry * self.cell,
            (rx + 1) * self.cell - 1,
            (ry + 1) * self.cell - 1,
        ]

    def _path_points(
        self, points: Sequence[tuple[int, int]], progress: float
    ) -> list[tuple[float, float]]:
        if not points or progress <= 0:
            return []
        if len(points) == 1:
            return [self.center(points[0])]
        total = len(points) - 1
        cut = max(0.0, min(1.0, progress)) * total
        whole = int(cut)
        frac = cut - whole
        out = [self.center(p) for p in points[: whole + 1]]
        if whole < total and frac > 1e-9:
            a = self.center(points[whole])
            b = self.center(points[whole + 1])
            out.append((a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac))
        return out

    def _draw_path(
        self,
        draw: ImageDraw.ImageDraw,
        points: Sequence[tuple[int, int]],
        progress: float,
        width: int,
    ) -> None:
        pts = self._path_points(points, progress)
        if len(pts) < 2:
            if len(pts) == 1:
                cx, cy = pts[0]
                r = max(2, width)
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PATH)
            return
        draw.line(pts, fill=WHITE, width=width + 2, joint="curve")
        draw.line(pts, fill=PATH, width=width, joint="curve")

    def _marker(
        self, draw: ImageDraw.ImageDraw, p: tuple[int, int], color, label: str
    ) -> None:
        if not self.visible(p):
            return
        cx, cy = self.center(p)
        r = self.marker_r
        draw.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=WHITE)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
        if r >= 7:
            text(draw, (cx, cy), label, max(8, r), WHITE, bold=True, anchor="mm")

    def render(
        self,
        *,
        closed: Iterable[tuple[int, int]] = (),
        frontier: Iterable[tuple[int, int]] = (),
        current: tuple[int, int] | None = None,
        jumps: Sequence[tuple] = (),
        jump_group: int | None = None,
        jump_path: Sequence[tuple[int, int]] = (),
        show_jump_path: bool = False,
        path: Sequence[tuple[int, int]] = (),
        path_progress: float = 1.0,
        path_width: int | None = None,
        show_markers: bool = True,
    ) -> Image.Image:
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        for p in closed:
            if self.visible(p):
                d.rectangle(self.cell_rect(p), fill=CLOSED)
        for p in frontier:
            if self.visible(p):
                d.rectangle(self.cell_rect(p), fill=FRONTIER)
        if current is not None and self.visible(current):
            r = self.cell_rect(current)
            d.rectangle(r, outline=WHITE, width=2)

        if jumps:
            overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(overlay)
            for a, b, group in jumps:
                if not (self.visible(a) and self.visible(b)):
                    continue
                alpha = 160 if (jump_group is not None and group == jump_group) else 45
                od.line(
                    [self.center(a), self.center(b)],
                    fill=JUMP + (alpha,),
                    width=max(2, self.cell // 3),
                )
            img.alpha_composite(overlay)
            d = ImageDraw.Draw(img)

        if path:
            self._draw_path(
                d,
                path,
                path_progress,
                path_width if path_width is not None else max(3, self.cell // 2),
            )

        if show_jump_path and jump_path:
            for p in jump_path:
                if not self.visible(p):
                    continue
                cx, cy = self.center(p)
                r = max(3, self.marker_r - 4)
                d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=WHITE)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=JUMP)

        if show_markers:
            self._marker(d, self.start, START, "S")
            self._marker(d, self.goal, GOAL, "G")
        return img


# ------------------------------------------------------------------ drawing helpers


def header(
    draw: ImageDraw.ImageDraw,
    title: str,
    subtitle: str,
    *,
    title_size: int = 44,
    subtitle_size: int = 24,
) -> None:
    text(draw, (64, 36), title, title_size, INK, bold=True)
    text(draw, (64, 96), subtitle, subtitle_size, MUTED)
    text(draw, (1856, 48), "Advanced Algorithms · CO5115", 20, MUTED, anchor="ra")


def footer(draw: ImageDraw.ImageDraw, s: str) -> None:
    text(draw, (64, 1050), s, 18, MUTED)


def place_map(
    canvas: Image.Image, map_img: Image.Image, x: int, y: int
) -> None:
    w, h = map_img.size
    d = ImageDraw.Draw(canvas)
    d.rectangle([x + 5, y + 5, x + w + 5, y + h + 5], fill=(228, 223, 213))
    canvas.alpha_composite(map_img, (x, y))
    d = ImageDraw.Draw(canvas)
    d.rectangle([x - 2, y - 2, x + w + 1, y + h + 1], outline=(182, 175, 162), width=2)


def legend_item(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    color,
    label: str,
    *,
    size: int = 20,
    circle: bool = False,
    label_color=INK,
) -> None:
    if circle:
        draw.ellipse([x, y + 3, x + 14, y + 17], fill=color)
    else:
        draw.rectangle([x, y + 3, x + 14, y + 17], fill=color)
    text(draw, (x + 22, y), label, size, label_color)


def divider(draw: ImageDraw.ImageDraw, x1: int, y: int, x2: int) -> None:
    draw.line([(x1, y), (x2, y)], fill=BORDER, width=1)


def format_percent_gap(cost: float, opt: float) -> str:
    if not opt:
        return "—"
    return f"{(cost - opt) / opt * 100:.2f}".replace(".", ",") + "%"


# ------------------------------------------------------------------ clip: A*


def build_search(
    events: Sequence[dict], n_search: int
) -> tuple[int, list[int], dict[int, Snap]]:
    expands = sum(1 for e in events if e["kind"] == "expand")
    if n_search <= 1:
        targets = [expands]
    else:
        targets = [
            min(expands, max(0, round(i * expands / (n_search - 1))))
            for i in range(n_search)
        ]
    snaps = collect_snapshots(events, set(targets) | {expands})
    return expands, targets, snaps


def render_astar_frame(
    view: MapView,
    state: Snap,
    *,
    show_final: bool,
    path: Sequence[tuple[int, int]] = (),
    path_progress: float = 1.0,
) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(canvas)
    header(
        d,
        "A* — tìm đường tối ưu",
        "f(n) = g(n) + h(n) · 8 hướng · chi phí 1 và √2 · không cắt góc",
    )
    map_img = view.render(
        closed=state.closed,
        frontier=state.frontier,
        current=None if show_final or state.finished else state.current,
        path=path,
        path_progress=path_progress,
        path_width=4,
    )
    place_map(canvas, map_img, 80, 160)

    footer(
        d,
        "16room_000 · scenario 0 · full-map 512×512; hiển thị 88×88 ô · minh họa từ code thật",
    )

    x = 1000
    text(d, (x, 150), "f(n) = g(n) + h(n)", 48, INK, bold=True)
    text(d, (x, 214), "g: chi phí từ start · h: octile distance", 22, MUTED)
    divider(d, x, 264, 1820)

    if show_final:
        text(d, (x, 292), "KẾT QUẢ", 22, MUTED, bold=True)
        text(d, (x, 330), "cost", 26, MUTED)
        text(d, (x + 100, 314), fmt_cost(state.final.get("cost")), 62, PATH, bold=True)
        text(d, (x, 410), "A* khớp MovingAI optimum trên 70/70 scenario", 23, OPT)
        text(d, (x, 448), "Trên scenario này: A* trả cost 92,01", 21, MUTED)
    else:
        text(d, (x, 292), "NODE ĐANG XÉT", 22, MUTED, bold=True)
        if state.current is None:
            text(d, (x, 335), "—", 34, INK, bold=True)
            text(d, (x, 388), "g = —   h = —   f = —", 28, INK)
        else:
            text(d, (x, 335), f"({state.current[0]}, {state.current[1]})", 34, INK, bold=True)
            text(
                d,
                (x, 388),
                f"g = {fmt_float(state.current_g)}   h = {fmt_float(state.current_h)}   f = {fmt_float(state.current_f)}",
                28,
                INK,
            )
    divider(d, x, 500, 1820)

    text(d, (x, 526), "expanded", 22, MUTED, bold=True)
    text(d, (x, 556), fmt_int(state.expanded), 74, INK, bold=True)
    text(d, (x + 400, 526), "frontier", 22, MUTED, bold=True)
    text(d, (x + 400, 566), fmt_int(len(state.frontier)), 58, INK, bold=True)

    divider(d, x, 688, 1820)
    text(d, (x, 714), "octile heuristic", 22, MUTED, bold=True)
    text(d, (x, 748), "h = max(dx, dy) + (√2 − 1) · min(dx, dy)", 26, INK)

    # legend
    ly = 822
    legend_item(d, x, ly, CLOSED, "đã mở rộng")
    legend_item(d, x + 290, ly, FRONTIER, "frontier")
    legend_item(d, x + 520, ly, PATH, "đường đi")
    legend_item(d, x, ly + 38, START, "start", circle=True)
    legend_item(d, x + 290, ly + 38, GOAL, "goal", circle=True)
    legend_item(d, x + 520, ly + 38, OBSTACLE, "vật cản")
    return canvas.convert("RGB")


def astar_frames(ctx: dict) -> Iterator[Image.Image]:
    trace = ctx["traces"]["astar"]
    n_search = 225  # 7.5 s
    expands, targets, snaps = build_search(trace, n_search)
    view = ctx["views"]["single"]
    for i in range(n_search):
        st = snaps[targets[i]]
        yield render_astar_frame(view, st, show_final=False)
    final = snaps[expands]
    for j in range(36):  # 1.2 s
        p = (j + 1) / 36
        yield render_astar_frame(view, final, show_final=True, path=final.path, path_progress=p)
    for _ in range(39):  # 1.3 s
        yield render_astar_frame(view, final, show_final=True, path=final.path, path_progress=1.0)


# ------------------------------------------------------------------ pair frames (Theta*, JPS)


def compact_header(
    draw: ImageDraw.ImageDraw,
    title: str,
    subtitle: str,
) -> None:
    text(draw, (64, 30), title, 42, INK, bold=True)
    text(draw, (64, 84), subtitle, 22, MUTED)
    text(draw, (1856, 48), "Advanced Algorithms · CO5115", 20, MUTED, anchor="ra")


def _pair_stats(
    draw: ImageDraw.ImageDraw,
    x: int,
    state: Snap,
    *,
    right_kind: str | None,
    show_final: bool,
) -> None:
    text(draw, (x, 956), "expanded", 18, MUTED, bold=True)
    text(draw, (x + 105, 948), fmt_int(state.expanded), 32, INK, bold=True)
    if show_final:
        cost = fmt_cost(state.final.get("cost"))
        if right_kind == "jps":
            extra = (
                f" · jump points {fmt_int(state.final.get('jump_points'))}"
                f" · cells scanned {fmt_int(state.final.get('cells_scanned'))}"
            )
        elif right_kind == "theta":
            extra = f" · LOS calls {fmt_int(state.final.get('los_calls'))}"
        else:
            extra = ""
        text(draw, (x, 992), f"cost {cost}{extra}", 19, INK)
    else:
        text(draw, (x, 992), "cost —", 19, MUTED)


def render_pair_frame(
    ctx: dict,
    left: Snap,
    right: Snap,
    *,
    right_kind: str,
    right_label: str,
    title: str,
    subtitle: str,
    show_final: bool,
    path_progress: float,
) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(canvas)
    compact_header(d, title, subtitle)
    view = ctx["views"]["side"]

    left_path = left.path if show_final else ()
    right_path = right.path if show_final else ()
    left_img = view.render(
        closed=left.closed,
        frontier=left.frontier,
        current=None if show_final or left.finished else left.current,
        path=left_path,
        path_progress=path_progress,
        path_width=3,
    )
    if right_kind == "jps":
        right_img = view.render(
            closed=right.closed,
            frontier=right.frontier,
            current=None if show_final or right.finished else right.current,
            jumps=right.jumps,
            jump_group=None if show_final else right.expanded,
            jump_path=right.final.get("jump_path", ()) if show_final else (),
            show_jump_path=show_final,
            path=right_path,
            path_progress=path_progress,
            path_width=3,
        )
    else:
        right_img = view.render(
            closed=right.closed,
            frontier=right.frontier,
            current=None if show_final or right.finished else right.current,
            path=right_path,
            path_progress=path_progress,
            path_width=3,
        )

    place_map(canvas, left_img, 70, 150)
    place_map(canvas, right_img, 1058, 150)
    text(d, (70, 110), "A*", 34, INK, bold=True)
    text(d, (1058, 110), right_label, 34, INK, bold=True)

    _pair_stats(d, 70, left, right_kind=None, show_final=show_final)
    _pair_stats(d, 1058, right, right_kind=right_kind, show_final=show_final)

    legend_item(d, 70, 1020, CLOSED, "đã mở rộng", size=17)
    legend_item(d, 252, 1020, FRONTIER, "frontier", size=17)
    legend_item(d, 420, 1020, PATH, "đường đi", size=17)
    if right_kind == "jps":
        legend_item(d, 596, 1020, JUMP, "jump point", size=17)
    text(d, (70, 1048), "16room_000[0] · full-map 512×512 · hiển thị 88×88 ô · minh họa từ code thật", 17, MUTED)
    return canvas.convert("RGB")


def theta_frames(ctx: dict) -> Iterator[Image.Image]:
    left_trace = ctx["traces"]["astar"]
    right_trace = ctx["traces"]["thetastar"]
    n_search = 210  # 7.0 s
    n_left, left_targets, left_snaps = build_search(left_trace, n_search)
    n_right, right_targets, right_snaps = build_search(right_trace, n_search)
    title = "Theta* vs A* — any-angle path"
    subtitle = "Cùng bản đồ, cùng start/goal · Theta* nối các waypoint bằng đoạn thẳng"

    for i in range(n_search):
        yield render_pair_frame(
            ctx,
            left_snaps[left_targets[i]],
            right_snaps[right_targets[i]],
            right_kind="theta",
            right_label="Theta*",
            title=title,
            subtitle=subtitle,
            show_final=False,
            path_progress=0.0,
        )
    left_final = left_snaps[n_left]
    right_final = right_snaps[n_right]
    for j in range(36):  # 1.2 s
        p = (j + 1) / 36
        yield render_pair_frame(
            ctx,
            left_final,
            right_final,
            right_kind="theta",
            right_label="Theta*",
            title=title,
            subtitle=subtitle,
            show_final=True,
            path_progress=p,
        )
    for _ in range(24):  # 0.8 s
        yield render_pair_frame(
            ctx,
            left_final,
            right_final,
            right_kind="theta",
            right_label="Theta*",
            title=title,
            subtitle=subtitle,
            show_final=True,
            path_progress=1.0,
        )
    for t in range(150):  # 5.0 s
        yield render_los_counterexample(t)


def jps_frames(ctx: dict) -> Iterator[Image.Image]:
    left_trace = ctx["traces"]["astar"]
    right_trace = ctx["traces"]["jps"]
    n_search = 240  # 8.0 s
    n_left, left_targets, left_snaps = build_search(left_trace, n_search)
    n_right, right_targets, right_snaps = build_search(right_trace, n_search)
    title = "A* vs JPS — pruning các bước đối xứng"
    subtitle = "Cùng bản đồ, cùng start/goal · JPS chỉ mở rộng jump point"

    for i in range(n_search):
        yield render_pair_frame(
            ctx,
            left_snaps[left_targets[i]],
            right_snaps[right_targets[i]],
            right_kind="jps",
            right_label="JPS",
            title=title,
            subtitle=subtitle,
            show_final=False,
            path_progress=0.0,
        )
    left_final = left_snaps[n_left]
    right_final = right_snaps[n_right]
    for j in range(36):  # 1.2 s
        p = (j + 1) / 36
        yield render_pair_frame(
            ctx,
            left_final,
            right_final,
            right_kind="jps",
            right_label="JPS",
            title=title,
            subtitle=subtitle,
            show_final=True,
            path_progress=p,
        )
    for _ in range(84):  # 2.8 s
        yield render_pair_frame(
            ctx,
            left_final,
            right_final,
            right_kind="jps",
            right_label="JPS",
            title=title,
            subtitle=subtitle,
            show_final=True,
            path_progress=1.0,
        )


# ------------------------------------------------------------------ 3x3 LOS counterexample


def dashed_line(
    draw: ImageDraw.ImageDraw,
    a: tuple[float, float],
    b: tuple[float, float],
    fill,
    width: int,
    dash: float = 22.0,
    gap: float = 14.0,
) -> None:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    if length <= 0:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        end = min(length, pos + dash)
        draw.line(
            [(ax + ux * pos, ay + uy * pos), (ax + ux * end, ay + uy * end)],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def render_los_counterexample(t: int) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(canvas)
    compact_header(
        d,
        "Supercover LOS — phản ví dụ 3×3",
        "start (1,0) → goal (0,1) · obstacle (0,0) · đường chéo √2 bị từ chối",
    )
    # Board
    x0, y0, cell = 200, 240, 190
    board = 3 * cell
    fills = {
        (0, 0): OBSTACLE,
        (1, 0): (216, 240, 232),
        (0, 1): (251, 222, 235),
    }
    for gy in range(3):
        for gx in range(3):
            x = x0 + gx * cell
            y = y0 + gy * cell
            d.rectangle([x, y, x + cell, y + cell], fill=fills.get((gx, gy), FREE))
    d.rectangle([x0, y0, x0 + board, y0 + board], outline=(182, 175, 162), width=4)
    for i in (1, 2):
        d.line([(x0 + i * cell, y0), (x0 + i * cell, y0 + board)], fill=(205, 198, 185), width=2)
        d.line([(x0, y0 + i * cell), (x0 + board, y0 + i * cell)], fill=(205, 198, 185), width=2)

    sx, sy = x0 + 1.5 * cell, y0 + 0.5 * cell
    gx, gy = x0 + 0.5 * cell, y0 + 1.5 * cell
    cx, cy = x0 + 1.5 * cell, y0 + 1.5 * cell
    # red candidate
    dashed_line(d, (sx, sy), (gx, gy), PATH, 7)
    corner = (x0 + cell, y0 + cell)
    if t >= 30:
        d.ellipse(
            [corner[0] - 18, corner[1] - 18, corner[0] + 18, corner[1] + 18],
            outline=PATH,
            width=5,
        )
    if t >= 60:
        d.line([(sx, sy), (cx, cy)], fill=WHITE, width=11, joint="curve")
        d.line([(cx, cy), (gx, gy)], fill=WHITE, width=11, joint="curve")
        d.line([(sx, sy), (cx, cy)], fill=ACCENT, width=7, joint="curve")
        d.line([(cx, cy), (gx, gy)], fill=ACCENT, width=7, joint="curve")

    # markers
    for (mx, my), label, color in (
        ((sx, sy), "S", START),
        ((gx, gy), "G", GOAL),
    ):
        d.ellipse([mx - 31, my - 31, mx + 31, my + 31], fill=WHITE)
        d.ellipse([mx - 26, my - 26, mx + 26, my + 26], fill=color)
        text(d, (mx, my), label, 34, WHITE, bold=True, anchor="mm")
    text(d, (x0 + 0.5 * cell, y0 + 0.5 * cell), "X", 42, WHITE, bold=True, anchor="mm")

    # Right-hand explanation
    tx = 850
    text(d, (tx, 236), "Vì sao Theta* không đi thẳng?", 36, INK, bold=True)
    text(d, (tx, 310), "Đoạn chéo (1,0) → (0,1)", 30, PATH, bold=True)
    text(d, (tx, 356), "cost = √2 ≈ 1,414", 30, PATH)
    if t >= 30:
        text(d, (tx, 430), "Chạm góc obstacle (0,0)", 30, INK)
        text(d, (tx, 480), "→ supercover LOS = false", 36, PATH, bold=True)
    if t >= 60:
        text(d, (tx, 560), "Đường hợp lệ: (1,0) → (1,1) → (0,1)", 28, ACCENT, bold=True)
        text(d, (tx, 610), "cost = 2,0", 38, ACCENT, bold=True)
    text(
        d,
        (tx, 740),
        "Supercover LOS từ chối corner shortcut;",
        24,
        MUTED,
    )
    text(
        d,
        (tx, 778),
        "đây là quy tắc bảo thủ, không phải bug.",
        24,
        MUTED,
    )
    text(
        d,
        (tx, 846),
        "Theo no-corner-cutting, đường xanh là optimum đúng.",
        23,
        OPT,
    )
    footer(
        d,
        "Theta* + supercover LOS · start (1,0), goal (0,1), obstacle (0,0) · minh họa từ code thật",
    )
    return canvas.convert("RGB")


# ------------------------------------------------------------------ ACO


def draw_aco_chart(
    draw: ImageDraw.ImageDraw,
    history: Sequence[float],
    current_iter: int,
    optimal: float,
    *,
    x0: int = 1090,
    y0: int = 470,
    w: int = 690,
    h: int = 330,
) -> None:
    ymin, ymax = 90.0, 116.0
    left = x0
    right = x0 + w
    bottom = y0 + h
    top = y0

    def y_of(value: float) -> float:
        return bottom - (value - ymin) / (ymax - ymin) * h

    def x_of(iteration: int) -> float:
        # The clip displays 1-based iteration numbers (1..13).
        return left + (iteration - 1) / 12.0 * w

    # grid + y labels
    for tick in range(92, 117, 4):
        yy = y_of(float(tick))
        draw.line([(left, yy), (right, yy)], fill=(222, 216, 204), width=1)
        text(draw, (left - 14, yy), str(tick), 18, MUTED, anchor="ra")
    draw.line([(left, top), (left, bottom)], fill=BORDER, width=2)
    draw.line([(left, bottom), (right, bottom)], fill=BORDER, width=2)
    for tick in (1, 4, 7, 10, 13):
        xx = x_of(tick)
        text(draw, (xx, bottom + 10), str(tick), 18, MUTED, anchor="ma")
    text(draw, (left + w / 2, bottom + 42), "iteration", 18, MUTED, anchor="ma")

    # A* optimum reference
    opt_y = y_of(optimal)
    dashed_line(draw, (left, opt_y), (right, opt_y), OPT, 2, dash=14, gap=9)
    text(draw, (right - 6, opt_y - 10), "A* 92,01", 18, OPT, bold=True, anchor="ra")

    if current_iter >= 0:
        vals = history[: current_iter + 1]
        pts = [(x_of(i + 1), y_of(v)) for i, v in enumerate(vals)]
        if len(pts) >= 2:
            draw.line(pts, fill=ACCENT, width=5, joint="curve")
        for i, (px, py) in enumerate(pts):
            r = 6 if i < len(pts) - 1 else 9
            draw.ellipse([px - r, py - r, px + r, py + r], fill=ACCENT)
            if i == len(pts) - 1:
                draw.ellipse([px - r - 4, py - r - 4, px + r + 4, py + r + 4], outline=ACCENT, width=3)


def aco_frames(ctx: dict) -> Iterator[Image.Image]:
    events = ctx["traces"]["aco_informed"]
    iterations = [e for e in events if e["kind"] == "iteration"]
    finish = next(e for e in events if e["kind"] == "finish")
    history = [float(e["best_cost"]) for e in iterations]
    optimal = float(ctx["optimal"])
    view = ctx["views"]["single"]
    n_init, n_iter_frames, n_hold = 18, 18, 108  # 0.6s, 13*0.6s, 3.6s

    def render_frame(it: int) -> Image.Image:
        canvas = Image.new("RGBA", (W, H), BG)
        d = ImageDraw.Draw(canvas)
        header(
            d,
            "Informed ACO — đường đi tốt dần theo vòng",
            "16room_000 · scenario 0 · β=2,5 · seed 0 · 13 vòng · minh họa một seed",
            title_size=42,
            subtitle_size=22,
        )
        if it < 0:
            path = ()
            cost = None
            evals = None
        else:
            ev = iterations[it]
            path = tuple(tuple(p) for p in ev["best_path"])
            cost = float(ev["best_cost"])
            evals = ev["evaluations"]
        map_img = view.render(
            path=path,
            path_progress=1.0,
            path_width=4,
        )
        place_map(canvas, map_img, 80, 160)
        footer(
            d,
            "16room_000 · scenario 0 · full-map 512×512; hiển thị 88×88 ô · minh họa từ code thật",
        )

        x = 1000
        text(d, (x, 150), "Informed ACO", 32, INK, bold=True)
        text(d, (x, 190), "Dijkstra potential · hybrid A*–ACO", 22, MUTED)
        divider(d, x, 232, 1810)
        text(d, (x, 258), "vòng", 20, MUTED, bold=True)
        text(d, (x, 286), str(it + 1 if it >= 0 else 0), 58, INK, bold=True)
        text(d, (x + 220, 258), "best cost", 20, MUTED, bold=True)
        text(d, (x + 220, 290), fmt_cost(cost), 48, ACCENT, bold=True)
        text(d, (x + 520, 258), "evaluations", 20, MUTED, bold=True)
        text(d, (x + 520, 290), fmt_int(evals), 48, INK, bold=True)
        divider(d, x, 370, 1810)
        text(d, (x, 396), "best-so-far cost theo vòng", 22, MUTED, bold=True)
        draw_aco_chart(d, history, it, optimal)

        text(
            d,
            (x, 862),
            "Naive ACO (β=2,5) trên scenario này: 0/10 run thành công (theo báo cáo)",
            19,
            (178, 72, 55),
        )
        text(
            d,
            (x, 892),
            "Informed = hybrid A*–ACO, không phải ACO thuần.",
            19,
            MUTED,
        )
        if it == len(iterations) - 1:
            gap = format_percent_gap(float(finish["cost"]), optimal)
            text(d, (x, 926), f"Gap cuối so với A*: {gap}  (cost {fmt_cost(finish['cost'])} vs {fmt_cost(optimal)})", 21, OPT, bold=True)
        return canvas.convert("RGB")

    for _ in range(n_init):
        yield render_frame(-1)
    for it in range(len(iterations)):
        for _ in range(n_iter_frames):
            yield render_frame(it)
    for _ in range(n_hold):
        yield render_frame(len(iterations) - 1)


# ------------------------------------------------------------------ context / encoding


def load_context() -> dict:
    manifest = json.loads((ROOT / "video" / "manifest.json").read_text(encoding="utf-8"))
    grid = load_movingai_map(ROOT / "Data" / manifest["map"])
    viewport = manifest["viewport"]
    start = tuple(manifest["start"])
    goal = tuple(manifest["goal"])
    views = {
        "single": MapView(grid, viewport, 9, start, goal),
        "side": MapView(grid, viewport, 9, start, goal),
    }
    traces = {}
    for name in ("astar", "thetastar", "jps", "aco_informed"):
        traces[name] = json.loads(
            (ROOT / "video" / "traces" / f"{name}.json").read_text(encoding="utf-8")
        )
    return {
        "manifest": manifest,
        "grid": grid,
        "views": views,
        "traces": traces,
        "start": start,
        "goal": goal,
        "optimal": manifest["optimal_distance"],
    }


def encode_frames(frames_dir: Path, out_path: Path) -> None:
    if imageio_ffmpeg is None:
        raise RuntimeError("imageio-ffmpeg is not installed in this Python environment")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-framerate",
        str(FPS),
        "-i",
        str(frames_dir / "%05d.png"),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_path),
    ]
    import subprocess

    subprocess.run(cmd, check=True)


def write_frames(
    frames: Iterable[Image.Image],
    frames_dir: Path,
    *,
    out_path: Path,
    still_indices: Sequence[int] = (),
    still_dir: Path,
    still_prefix: str,
) -> int:
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old in frames_dir.glob("*.png"):
        old.unlink()
    saved: dict[int, Path] = {}
    n = 0
    for frame in frames:
        frame.save(frames_dir / f"{n:05d}.png")
        if n in still_indices:
            still_dir.mkdir(parents=True, exist_ok=True)
            p = still_dir / f"{still_prefix}_{n:05d}.png"
            frame.save(p)
            saved[n] = p
        n += 1
    encode_frames(frames_dir, out_path)
    return n


def save_final_still(
    frames_dir: Path, frame_index: int, still_dir: Path, filename: str
) -> None:
    still_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        frames_dir / f"{frame_index:05d}.png",
        still_dir / filename,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--clips", nargs="*", default=None)
    args = parser.parse_args()
    ctx = load_context()
    video_dir = ROOT / "video"
    preview_dir = video_dir / "preview"
    stills_dir = video_dir / "stills"
    clips_dir = video_dir / "clips"
    clip_funcs = {
        "astar": astar_frames,
        "theta": theta_frames,
        "jps": jps_frames,
        "aco": aco_frames,
    }
    wanted = args.clips or list(clip_funcs)
    if args.preview:
        preview_dir.mkdir(parents=True, exist_ok=True)
        for name in wanted:
            frames = list(clip_funcs[name](ctx))
            picks = sorted({0, len(frames) // 2, len(frames) - 1})
            for idx in picks:
                frames[idx].save(preview_dir / f"{name}_{idx:05d}.png")
            print(f"preview {name}: {len(frames)} frames, picks {picks}")
        return 0
    for name in wanted:
        frames = list(clip_funcs[name](ctx))
        n = write_frames(
            frames,
            video_dir / "frames" / name,
            out_path=clips_dir / f"{name}.mp4",
            still_indices=(len(frames) - 1,),
            still_dir=stills_dir,
            still_prefix=name,
        )
        print(f"rendered {name}: {n} frames, {n / FPS:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
