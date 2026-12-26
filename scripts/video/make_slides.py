#!/usr/bin/env python3
"""Build the Pathfinding presentation deck using the DE261 design language.

The reference deck (``DE261 - Group 6 - Assignment.pptx``) is not modified.
This script recreates its visual system: white slides, hairline header, gray
typography, pastel label bars, bordered cards, green callout strips, section
numbers/tags, and a wireframe closing slide.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
VIDEO = ROOT / "video"
ASSETS = VIDEO / "slide_assets"
STILLS = VIDEO / "stills"
CLIPS = VIDEO / "clips"
OUT = VIDEO / "Pathfinding_Slides.pptx"

# ---------------------------------------------------------------- design tokens
GRAY = RGBColor(0x54, 0x54, 0x54)
GRAY_LIGHT = RGBColor(0x7F, 0x7F, 0x7F)
GREEN_DARK = RGBColor(0x2E, 0x64, 0x17)
BLUE_DARK = RGBColor(0x00, 0x81, 0xCC)
ORANGE_DARK = RGBColor(0xCC, 0x7A, 0x00)
RED_DARK = RGBColor(0xCC, 0x00, 0x00)
PURPLE_DARK = RGBColor(0x6B, 0x3F, 0xA0)
TEAL_DARK = RGBColor(0x00, 0x7A, 0x6E)
LIGHT_GREEN = RGBColor(0xD9, 0xF4, 0xCD)
LIGHT_BLUE = RGBColor(0xCA, 0xF5, 0xF7)
LIGHT_YELLOW = RGBColor(0xFF, 0xF3, 0xC2)
LIGHT_RED = RGBColor(0xFF, 0xD6, 0xD6)
LIGHT_PURPLE = RGBColor(0xE9, 0xE0, 0xF7)
LIGHT_TEAL = RGBColor(0xD9, 0xF2, 0xEE)
CALLOUT = RGBColor(0xEE, 0xF9, 0xE3)
BORDER = RGBColor(0xD1, 0xD3, 0xD4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
CURRENT_THEME = (LIGHT_GREEN, GREEN_DARK)

FONT = "Inter"
FONT_BOLD = "Inter"
FONT_SECTION = "Inter"
FONT_SECTION_BOLD = "Inter"
FONT_FINAL = "Inter"
FONT_CODE = "Inter"

SPEAKERS = {
    "son": "Trương Minh Sơn — A*",
    "minh": "Lê Quang Minh — Theta* & LOS",
    "triet": "Trần Minh Triết — JPS",
    "tuan": "Nguyễn Hoàng Quốc Tuấn — ACO",
    "minh_final": "Lê Quang Minh — Kết luận tổng quát",
    "son_intro": "Trương Minh Sơn — Mở đầu & A*",
}


def _rgb(shape_fill, color: RGBColor) -> None:
    shape_fill.solid()
    shape_fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.shadow.inherit = False
    # Remove the theme style so no implicit shadow/effect is rendered.
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)
    if fill is None:
        shape.fill.background()
    else:
        _rgb(shape.fill, fill)
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    return shape


def add_text(
    slide,
    x,
    y,
    w,
    h,
    value,
    *,
    size=20,
    color=GRAY,
    bold=False,
    font=None,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    margin=0.02,
    line_spacing=1.0,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = value
    r.font.name = font or (FONT_BOLD if bold else FONT)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_runs(paragraph, value: str, *, size, color=GRAY, font=FONT, bold=False):
    """Add text, interpreting **...** as bold segments."""
    parts = value.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = paragraph.add_run()
        r.text = part
        r.font.name = font if not (i % 2) else FONT_BOLD
        r.font.size = Pt(size)
        r.font.bold = bold or (i % 2 == 1)
        r.font.color.rgb = color


def add_bullets(
    slide,
    x,
    y,
    w,
    h,
    items,
    *,
    size=19.5,
    color=GRAY,
    space_after=7,
    line_spacing=1.0,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(0.28))))
        pPr.set("indent", str(-int(Inches(0.28))))
        r = p.add_run()
        r.text = "•  "
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.color.rgb = color
        add_runs(p, item, size=size, color=color)
    return tb


def add_card(
    slide,
    x,
    y,
    w,
    h,
    *,
    label=None,
    label_bg=LIGHT_BLUE,
    label_fg=BLUE_DARK,
    bullets=(),
    body_size=19.5,
    label_w=None,
    body_top=None,
    body_bottom_pad=0.2,
    image=None,
    image_fit=None,
    caption=None,
    caption_size=15,
    fill=WHITE,
    line=BORDER,
):
    card = add_rect(slide, x, y, w, h, fill=fill, line=line)
    if label:
        lw = label_w if label_w is not None else min(3.75, w - 0.5)
        label_shape = add_rect(slide, x + 0.26, y + 0.22, lw, 0.58, fill=label_bg, line=None)
        tf = label_shape.text_frame
        tf.clear()
        tf.margin_left = tf.margin_right = Inches(0.03)
        tf.margin_top = tf.margin_bottom = Inches(0.0)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label
        r.font.name = FONT_BOLD
        r.font.size = Pt(19.5)
        r.font.bold = True
        r.font.color.rgb = label_fg
    if image is not None:
        iw, ih = image_fit if image_fit else (w - 0.7, h - 1.15)
        add_picture_fit(slide, image, x + (w - iw) / 2, y + 1.05, iw, ih)
        if caption:
            add_text(
                slide, x + 0.3, y + h - 0.55, w - 0.6, 0.38,
                caption, size=caption_size, color=GRAY_LIGHT, align=PP_ALIGN.CENTER
            )
    if bullets:
        top = y + (body_top if body_top is not None else 0.98)
        add_bullets(
            slide, x + 0.34, top, w - 0.68, h - (top - y) - body_bottom_pad,
            bullets, size=body_size
        )
    return card


def add_picture_fit(slide, path, x, y, w, h):
    im = Image.open(path)
    iw, ih = im.size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    left = x + (w - nw) / 2
    top = y + (h - nh) / 2
    return slide.shapes.add_picture(str(path), Inches(left), Inches(top), Inches(nw), Inches(nh))


def add_header(slide, page: int, title: str | None, *, title_size=45):
    add_text(slide, 1.12, 0.91, 1.29, 0.39, "CO5115", size=21, color=GRAY)
    add_text(
        slide, 17.38, 0.91, 1.49, 0.39, f"Page {page:02d}", size=21, color=GRAY,
        align=PP_ALIGN.RIGHT
    )
    add_rect(slide, 2.42, 1.10, 14.92, 0.03, fill=BLACK, line=None)
    if title:
        add_text(
            slide, 1.12, 1.47, 17.75, 0.84, title,
            size=title_size, color=GRAY, bold=True, font=FONT_BOLD,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
        )


def add_callout(slide, text, *, y=9.06, h=1.04, size=19.5):
    bg, fg = CURRENT_THEME
    add_rect(slide, 1.12, y, 17.75, h, fill=bg, line=None)
    add_text(
        slide, 1.45, y + 0.12, 17.09, h - 0.24, text,
        size=size, color=fg, bold=True, font=FONT_BOLD,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )


def add_lower_third(slide, speaker: str):
    add_text(
        slide, 1.12, 10.62, 12.0, 0.36,
        f"Trình bày: {speaker}", size=14.5, color=GRAY_LIGHT,
        anchor=MSO_ANCHOR.MIDDLE
    )


def add_section_tag(slide, text):
    tag = add_rect(slide, 1.12, 2.36, 3.25, 0.45, fill=LIGHT_GREEN, line=None)
    tf = tag.text_frame
    tf.clear()
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_BOLD
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = GREEN_DARK


def add_stat_card(slide, x, y, w, h, label, value, note, *, label_bg, label_fg, value_color=GRAY):
    add_card(slide, x, y, w, h, label=label, label_bg=label_bg, label_fg=label_fg)
    add_text(
        slide, x + 0.2, y + 1.15, w - 0.4, 0.95, value,
        size=46, color=value_color, bold=True, font=FONT_BOLD,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, x + 0.28, y + 2.25, w - 0.56, 0.8, note,
        size=17, color=GRAY, align=PP_ALIGN.CENTER
    )


def add_code_card(slide, x, y, w, h, label, code_lines, *, code_size=16):
    add_card(slide, x, y, w, h, label=label, label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK)
    tb = slide.shapes.add_textbox(Inches(x + 0.35), Inches(y + 0.98), Inches(w - 0.7), Inches(h - 1.15))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(code_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(1)
        p.line_spacing = 1.0
        r = p.add_run()
        r.text = line
        r.font.name = FONT_CODE
        r.font.size = Pt(code_size)
        r.font.color.rgb = GRAY


def new_slide(prs, title=None, *, speaker=None, section=None, header=True, title_size=45, page=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    if page is None:
        page = len(prs.slides)
    if header:
        add_header(slide, page, title, title_size=title_size)
    if section:
        add_section_tag(slide, section)
    if speaker:
        add_lower_third(slide, speaker)
    return slide


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_source(slide, text):
    add_text(slide, 10.7, 10.30, 8.1, 0.24, text, size=12, color=GRAY_LIGHT, align=PP_ALIGN.RIGHT)


def add_animation_slide(prs, clip, poster, speaker, note, *, page=None):
    slide = new_slide(prs, None, speaker=speaker, header=True, page=page)
    add_rect(slide, 2.20, 1.50, 15.60, 8.82, fill=None, line=BORDER, line_w=1.2)
    slide.shapes.add_movie(
        str(clip), Inches(2.25), Inches(1.55), Inches(15.50), Inches(8.72),
        poster_frame_image=str(poster), mime_type="video/mp4"
    )
    add_notes(slide, note)
    return slide


# ---------------------------------------------------------------- title / final


def build_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # top rule with a gap in the middle
    add_rect(slide, 0.0, 1.12, 8.6, 0.03, fill=BLACK, line=None)
    add_rect(slide, 11.52, 1.12, 8.48, 0.03, fill=BLACK, line=None)
    add_text(slide, 8.56, 0.91, 2.88, 0.39, "CO5115", size=21, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(
        slide, 1.15, 2.30, 17.71, 1.25, "Tìm đường trên lưới ở quy mô lớn",
        size=56, color=GRAY, bold=True, font=FONT_BOLD,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, 1.15, 3.45, 17.71, 0.85, "So sánh A*, Theta*, JPS và ACO",
        size=38, color=GRAY, bold=True, font=FONT_BOLD,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, 0.0, 4.95, 20.0, 0.54,
        "CO5115 · Giải thuật Nâng cao · Học kỳ 1, năm học 2026–2027",
        size=29, color=GRAY, align=PP_ALIGN.CENTER
    )
    names = "Trương Minh Sơn\nLê Quang Minh\nTrần Minh Triết\nNguyễn Hoàng Quốc Tuấn"
    ids = "2370273\n2670328\n2670384\n2670388"
    add_text(
        slide, 5.75, 6.10, 4.55, 2.35, names,
        size=20, color=GRAY, align=PP_ALIGN.RIGHT, line_spacing=1.15
    )
    add_text(
        slide, 10.55, 6.10, 1.75, 2.35, ids,
        size=20, color=GRAY, align=PP_ALIGN.LEFT, line_spacing=1.15
    )
    add_text(
        slide, 1.15, 9.08, 17.71, 0.63,
        "Giảng viên hướng dẫn: Lê Hồng Trang",
        size=30, color=GRAY, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER
    )
    add_notes(slide, "Trương Minh Sơn · 0:00–0:15 · Title slide. Giới thiệu nhóm và đề tài.")
    return slide


AGENDA = [
    ("01", "Đặt vấn đề", "Bài toán, benchmark và bốn thuật toán so sánh.", LIGHT_GREEN, GREEN_DARK),
    ("02", "A*", "Tìm đường tối ưu bằng f = g + h và heuristic admissible.", LIGHT_BLUE, BLUE_DARK),
    ("03", "Theta* & LOS", "Any-angle path, supercover LOS và phản ví dụ 3×3.", LIGHT_YELLOW, ORANGE_DARK),
    ("04", "JPS", "Pruning đối xứng, jump point và tối ưu trên lưới.", LIGHT_RED, RED_DARK),
    ("05", "ACO", "Ant Colony Optimization và biến thể informed ACO.", LIGHT_PURPLE, PURPLE_DARK),
    ("06", "Kết luận", "So sánh bốn thuật toán, giới hạn và hướng phát triển.", LIGHT_TEAL, TEAL_DARK),
]


def build_agenda(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, len(prs.slides), None)
    add_text(
        slide, 1.12, 1.58, 10.42, 1.19, "Mục Lục",
        size=54, color=GRAY, bold=True, font=FONT_BOLD, align=PP_ALIGN.LEFT
    )
    for i, (num, title, desc, bg, fg) in enumerate(AGENDA):
        y = 3.12 + i * 1.19
        add_rect(slide, 1.12, y, 17.75, 1.04, fill=bg, line=None)
        add_text(
            slide, 1.54, y + 0.12, 1.35, 0.78, num,
            size=46, color=fg, bold=True, font=FONT_BOLD,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE
        )
        add_text(
            slide, 3.12, y + 0.06, 2.75, 0.90, title,
            size=21, color=GRAY, bold=True, font=FONT_BOLD,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE
        )
        add_text(
            slide, 6.08, y + 0.06, 12.45, 0.90, desc,
            size=21, color=GRAY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE
        )
    add_notes(slide, "Mục lục: 6 phần — Đặt vấn đề, A*, Theta* & LOS, JPS, ACO, Kết luận.")
    return slide


SECTION_SPEAKERS = {
    1: "Trương Minh Sơn",
    2: "Trương Minh Sơn",
    3: "Lê Quang Minh",
    4: "Trần Minh Triết",
    5: "Nguyễn Hoàng Quốc Tuấn",
    6: "Lê Quang Minh",
}


def build_section(prs, number, title, subtitle, active):
    global CURRENT_THEME
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    page = len(prs.slides)
    bg, fg = AGENDA[number - 1][3], AGENDA[number - 1][4]
    CURRENT_THEME = (bg, fg)
    add_rect(slide, -0.40, -0.62, 7.73, 12.48, fill=bg, line=None)
    add_header(slide, page, None)
    add_text(
        slide, 1.12, 3.08, 5.62, 3.95, f"{number:02d}",
        size=200, color=fg, bold=True, font=FONT_BOLD,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, 8.11, 3.91, 9.90, 0.45, f"Phần {number:02d}",
        size=24, color=fg, bold=True, font=FONT_BOLD, align=PP_ALIGN.LEFT
    )
    add_text(
        slide, 8.11, 4.36, 11.38, 0.95, title,
        size=48, color=GRAY, bold=True, font=FONT_BOLD, align=PP_ALIGN.LEFT
    )
    add_text(
        slide, 8.11, 5.58, 10.42, 0.95, subtitle,
        size=22.5, color=GRAY, align=PP_ALIGN.LEFT
    )
    if number in SECTION_SPEAKERS:
        add_text(
            slide, 8.11, 6.72, 10.42, 0.50,
            f"Trình bày: {SECTION_SPEAKERS[number]}",
            size=20, color=fg, bold=True, font=FONT_BOLD, align=PP_ALIGN.LEFT
        )
    for i in range(6):
        color = fg if i + 1 == active else RGBColor(0xE5, 0xE5, 0xE5)
        add_rect(slide, 8.12 + i * 1.15, 9.52, 1.00, 0.15, fill=color, line=None)
    add_notes(slide, f"Section {number:02d} — {title}.")
    return slide


def build_final(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_picture_fit(slide, ASSETS / "wire_duo_green_blue.png", 9.02, -1.61, 5.44, 5.12)
    add_picture_fit(slide, ASSETS / "wire_duo_yellow_red.png", 16.98, 4.04, 5.44, 5.12)
    add_text(
        slide, 2.6, 4.45, 14.8, 1.55, "Cảm ơn!",
        size=92, color=GRAY, bold=True, font=FONT_FINAL,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, 2.6, 6.05, 14.8, 0.7, "Thầy/cô và các bạn đã theo dõi",
        size=32, color=GRAY, align=PP_ALIGN.CENTER
    )
    add_notes(slide, "Lê Quang Minh · 23:15–23:25 · Lời cảm ơn cuối video.")
    return slide


def main():
    prs = Presentation()
    prs.slide_width = Inches(20)
    prs.slide_height = Inches(11.25)
    prs.core_properties.title = "Tìm đường trên lưới — A*, Theta*, JPS và ACO"
    prs.core_properties.author = "Nhóm Pathfinding — CO5115"
    build_title(prs)
    build_agenda(prs)
    build_section(prs, 1, "Đặt vấn đề", "Bài toán, benchmark và bốn thuật toán so sánh.", 1)

    # 02 — Hook
    s = new_slide(prs, "Cùng một bản đồ, bốn cách tìm đường", speaker="Trương Minh Sơn — Đặt vấn đề")
    for i, (label, img_name, bg, fg) in enumerate([
        ("A*", "map_astar.png", LIGHT_GREEN, GREEN_DARK),
        ("Theta*", "map_theta_theta.png", LIGHT_BLUE, BLUE_DARK),
        ("JPS", "map_jps_jps.png", LIGHT_YELLOW, ORANGE_DARK),
        ("ACO", "map_aco.png", LIGHT_RED, RED_DARK),
    ]):
        x = 1.12 + i * 4.5
        add_card(s, x, 2.55, 4.25, 4.35, label=label, label_bg=bg, label_fg=fg, image=ASSETS / img_name, image_fit=(3.2, 3.2))
    add_callout(s, "Phương pháp nào tối ưu? Phương pháp nào nhanh? Phương pháp nào thực sự khả thi?", y=7.35, h=1.15, size=22)
    add_notes(s, "Trương Minh Sơn · 0:15–0:40 · Hook: cùng bản đồ, 4 thuật toán, 3 câu hỏi.")

    # 03 — Problem
    s = new_slide(prs, "Bài toán tìm đường trên lưới", speaker="Trương Minh Sơn — Đặt vấn đề")
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Phát biểu", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             bullets=[
                 "Lưới **8-connected**: free/obstacle, start, goal.",
                 "Ngang/dọc cost **1**; chéo cost **√2**; **không cắt góc**.",
                 "Tìm path hợp lệ có tổng cost nhỏ nhất.",
                 "Theta*: any-angle; ACO: stochastic.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="No-corner-cutting", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             image=ASSETS / "los_board.png", image_fit=(4.2, 4.2),
             caption="Chạm góc obstacle: bước chéo √2 bị cấm.")
    add_callout(s, "No-corner-cutting là một phần của benchmark, không phải lựa chọn implementation.")
    add_notes(s, "Trương Minh Sơn · 0:40–1:25 · Bài toán, movement model và ràng buộc no-corner-cutting.")

    # 04 — Benchmark
    s = new_slide(prs, "Benchmark & metric", speaker="Trương Minh Sơn — Đặt vấn đề")
    cards = [
        ("Dữ liệu", ["MovingAI: **7 map** 512×512.", "4 room + 3 maze.", "**70 scenario** (10/map)."], LIGHT_BLUE, BLUE_DARK),
        ("Protocol", ["A*/Theta*/JPS: 1 run/scenario.", "ACO: **30 seed**, budget 500 ms.", "Median + IQR; kiểm định paired."], LIGHT_YELLOW, ORANGE_DARK),
        ("Metric", ["Cost, gap so với A*.", "Runtime, expanded/evaluations.", "Success rate, peak memory."], LIGHT_GREEN, GREEN_DARK),
        ("Độ tin cậy", ["**145 unit test**.", "A*/JPS khớp optimum **70/70**.", "Chung legal-path contract."], LIGHT_RED, RED_DARK),
    ]
    for i, (label, bullets, bg, fg) in enumerate(cards):
        add_card(s, 1.12 + i * 4.5, 2.92, 4.25, 3.95, label=label, label_bg=bg, label_fg=fg, bullets=bullets, body_size=17.5)
    add_callout(s, "Mọi thuật toán dùng chung movement model và legal-path contract.", y=7.30, h=1.10, size=20)
    add_notes(s, "Trương Minh Sơn · 1:25–2:15 · Benchmark, protocol, metric.")

    build_section(prs, 2, "A*", "Tìm đường tối ưu bằng f = g + h và heuristic admissible.", 2)
    # 05 — A* idea
    s = new_slide(prs, "A* — tối ưu bằng ước lượng", speaker=SPEAKERS["son"])
    add_card(s, 1.12, 2.95, 8.33, 5.90, label="Ý tưởng", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             bullets=[
                 "**f(n) = g(n) + h(n)**.",
                 "g: cost từ start; h: ước lượng tới goal.",
                 "Open list (min-heap), closed set và lazy deletion.",
                 "Tie-break: ưu tiên h nhỏ hơn khi f bằng nhau.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.95, 8.69, 5.90, label="Minh họa f = g + h", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             image=ASSETS / "theory_astar.png", image_fit=(7.6, 4.45),
             caption="f(n) = g(n) + h(n) · S(0,3) → n(2,2) → G(5,1)")
    add_callout(s, "A* là baseline để tính optimality gap.")
    add_notes(s, "Trương Minh Sơn · 2:15–2:50 · A*: f = g + h, open/closed, lazy deletion; minh họa theory_astar.png.")

    # 06 — A* octile
    s = new_slide(prs, "Octile heuristic & tie-break", speaker=SPEAKERS["son"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Octile & ràng buộc", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             bullets=[
                 "**h = max(dx,dy) + (√2−1)·min(dx,dy)**.",
                 "Là cost rẻ nhất trên lưới không obstacle.",
                 "Tie-break theo h: giảm expanded, không đổi optimality.",
                 "8 hướng, không cắt góc.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Heuristic", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK)
    add_text(
        s, 10.55, 4.15, 7.95, 2.10,
        "h(n) = max(dx, dy)\n      + (√2 − 1) · min(dx, dy)",
        size=34, color=BLUE_DARK, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER
    )
    add_text(s, 10.90, 7.20, 7.25, 0.85, "Tie-break theo h\nkhông làm đổi optimality", size=20, color=GRAY, align=PP_ALIGN.CENTER)
    add_callout(s, "Cùng movement model; tie-break h nhỏ hơn giảm expanded.")
    add_notes(s, "Trương Minh Sơn · 2:50–3:15 · Octile heuristic và tie-break; chuẩn bị bật animation.")

    # 07 — animation A*
    add_animation_slide(
        prs, CLIPS / "astar.mp4", STILLS / "astar_final.png", SPEAKERS["son"],
        "Trương Minh Sơn · 3:15–3:25 · Bật astar.mp4 (10s); giữ frame cuối."
    )

    # 08 — A* proof
    s = new_slide(prs, "Vì sao A* tối ưu?", speaker=SPEAKERS["son"])
    add_card(s, 1.12, 2.82, 10.20, 6.02, label="Admissible + consistent", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "Admissible: **h_octile(n) ≤ h*(n)**.",
                 "Consistent: **|h(u) − h(v)| ≤ c(u, v)**.",
                 "Node được pop có g cuối; expanded **≤ 1 lần**.",
                 "Lần đầu pop goal → thu được optimal path.",
             ], body_size=21)
    add_card(s, 11.87, 2.82, 7.01, 6.02, label="Độ phức tạp", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK)
    add_text(s, 12.25, 3.75, 6.25, 1.15, "O(|E| log |V|)", size=40, color=BLUE_DARK, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER)
    add_text(s, 12.25, 5.05, 6.25, 0.9, "thời gian", size=22, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(s, 12.25, 6.20, 6.25, 1.0, "O(|V|)", size=40, color=GREEN_DARK, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER)
    add_text(s, 12.25, 7.25, 6.25, 0.8, "bộ nhớ", size=22, color=GRAY, align=PP_ALIGN.CENTER)
    add_callout(s, "Consistency là lý do closed set an toàn.")
    add_notes(s, "Trương Minh Sơn · 3:25–4:40 · Chứng minh admissible/consistent; complexity.")

    # 09 — A* results
    s = new_slide(prs, "A* — baseline tối ưu", speaker=SPEAKERS["son"])
    stats = [
        ("Reference", "70/70", "khớp optimal_distance", LIGHT_GREEN, GREEN_DARK),
        ("Median exp.", "51.902,5", "trên 70 scenario TEST", LIGHT_BLUE, BLUE_DARK),
        ("Median time", "576,4 ms", "main benchmark (Python)", LIGHT_YELLOW, ORANGE_DARK),
        ("Optimality gap", "0", "trên cả 70/70 scenario", LIGHT_RED, RED_DARK),
    ]
    for i, (label, value, note, bg, fg) in enumerate(stats):
        add_stat_card(s, 1.12 + i * 4.5, 2.92, 4.25, 3.75, label, value, note, label_bg=bg, label_fg=fg)
    add_callout(s, "A* là baseline chuẩn để tính optimality gap (16room_000[0]: 1.093 expanded, cost 92,01).")
    add_notes(s, "Trương Minh Sơn · 4:40–5:35 · Kết quả A*: 70/70, scenario 0: 1.093 expanded / 92,01.")

    # 10 — A* conclusion
    s = new_slide(prs, "Kết luận phần A*", speaker=SPEAKERS["son"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Kết luận A*", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "Tối ưu, dễ cài đặt, làm **chuẩn tính optimality gap**.",
                 "Tổng quát và dễ kiểm chứng, nhưng mở rộng nhiều node hơn JPS.",
                 "Phù hợp khi cần đảm bảo tối ưu tuyệt đối.",
                 "Chi phí chính: duyệt nhiều node trên vùng mở rộng.",
             ], body_size=20)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Bản đồ minh họa", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             image=ASSETS / "map_astar.png", image_fit=(4.9, 4.9))
    add_callout(s, "A* vẫn là lựa chọn tự nhiên khi cần tối ưu chắc chắn.")
    add_notes(s, "Trương Minh Sơn · 5:35–6:40 · Kết luận phần A*; chuyển sang Theta*.")

    build_section(prs, 3, "Theta* & LOS", "Any-angle path, supercover LOS và phản ví dụ 3×3.", 3)
    # 11 — Theta* idea
    s = new_slide(prs, "Theta* — any-angle path", speaker=SPEAKERS["minh"])
    add_card(s, 1.12, 2.95, 8.33, 5.90, label="Any-angle", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             bullets=[
                 "Waypoint nối bằng đoạn thẳng nếu có LOS.",
                 "**PATH 1:** bước lưới s → s'.",
                 "**PATH 2:** shortcut parent(s) → s' nếu LOS.",
                 "Heuristic Euclidean; không nhận octile override.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.95, 8.69, 5.90, label="PATH 1 vs PATH 2", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             image=ASSETS / "theory_theta.png", image_fit=(7.8, 4.45),
             caption="Shortcut p → s' ngắn hơn khi supercover LOS hợp lệ.")
    add_callout(s, "Cùng bản đồ: A* cost 92,01 · Theta* cost 87,97.")
    add_notes(s, "Lê Quang Minh · 6:40–7:30 · Theta*: PATH1/PATH2, Euclidean; minh họa theory_theta.png.")

    # 12 — Supercover LOS
    s = new_slide(prs, "Supercover LOS — 4 quy tắc", speaker=SPEAKERS["minh"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="4 quy tắc", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             bullets=[
                 "Hai endpoint free; mọi ô đi qua/chạm phải free.",
                 "Chạm góc obstacle → **LOS false**.",
                 "Giao điểm 4 ô free → hợp lệ.",
                 "3×3: s=(1,0), g=(0,1), obs=(0,0) → **√2 bị loại**, cost 2,0 hợp lệ.",
             ], body_size=19.0)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Phản ví dụ 3×3", label_bg=LIGHT_RED, label_fg=RED_DARK,
             image=ASSETS / "los_board.png", image_fit=(4.4, 4.4),
             caption="Cùng no-corner-cutting: đường √2 không hợp lệ.")
    add_callout(s, "Nếu từ chối mọi góc, mọi bước chéo bị loại.")
    add_notes(s, "Lê Quang Minh · 7:30–8:45 · Supercover LOS 4 quy tắc; phản ví dụ 3×3.")

    # 13 — animation Theta
    add_animation_slide(
        prs, CLIPS / "theta.mp4", STILLS / "theta_vs_astar_final.png", SPEAKERS["minh"],
        "Lê Quang Minh · 8:45–8:59 · Bật theta.mp4 (14s); giữ frame cuối."
    )

    # 14 — Theta results
    s = new_slide(prs, "Theta* — lợi ích và cái giá", speaker=SPEAKERS["minh"])
    stats = [
        ("Path ngắn hơn", "60/70", "10 hòa · 0 dài hơn", LIGHT_GREEN, GREEN_DARK),
        ("Median gap", "−4,53%", "so với A*", LIGHT_BLUE, BLUE_DARK),
        ("Runtime vs A*", "4,4–5,5×", "chậm hơn", LIGHT_YELLOW, ORANGE_DARK),
        ("LOS calls", "4.608", "16room_000[0]", LIGHT_RED, RED_DARK),
    ]
    for i, (label, value, note, bg, fg) in enumerate(stats):
        add_stat_card(s, 1.12 + i * 4.5, 2.92, 4.25, 3.75, label, value, note, label_bg=bg, label_fg=fg)
    add_callout(s, "Gap âm = path any-angle ngắn hơn, không phải tối ưu trên cùng search space.", size=18.5)
    add_notes(s, "Lê Quang Minh · 8:59–9:45 · Kết quả Theta*: 60/70, −4,53%, runtime, LOS.")

    # 15 — Theta complexity
    s = new_slide(prs, "Độ phức tạp & validation", speaker=SPEAKERS["minh"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Complexity & validation", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "**O(|V| log |V| + |V|·L)** time; **O(|V|)** memory.",
                 "LOS check chi phối runtime.",
                 "Validator kiểm tra từng segment.",
                 "Test: xuyên obstacle, chạm góc, 4 ô free.",
                 "Euclidean admissible; không dùng octile.",
             ], body_size=18.0)
    add_code_card(s, 10.19, 2.82, 8.69, 6.02, "update_vertex", [
        "# PATH 2 (any-angle shortcut)",
        "if LOS(parent[s], s'):",
        "    c = g[parent[s]] + dist(parent[s], s')",
        "    if c < g[s']:",
        "        g[s'], parent[s'] = c, parent[s]",
        "",
        "# PATH 1 (grid step)",
        "c = g[s] + dist(s, s')",
        "if c < g[s']:",
        "    g[s'], parent[s'] = c, s",
    ], code_size=16)
    add_callout(s, "Euclidean admissible; octile có thể overestimate any-angle.", size=19)
    add_notes(s, "Lê Quang Minh · 9:45–10:35 · Complexity, LOS cost, validation.")

    # 16 — Theta conclusion
    s = new_slide(prs, "Kết luận phần Theta*", speaker=SPEAKERS["minh"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Kết luận Theta*", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             bullets=[
                 "Any-angle path ngắn hơn ~**4,5%** (median).",
                 "Đánh đổi bằng **LOS cost**; không đảm bảo global optimality.",
                 "Supercover LOS quyết định tính hợp lệ của path.",
                 "Phù hợp khi cần path mượt; không tối ưu lưới chặt.",
             ], body_size=20)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Theta* map", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             image=ASSETS / "map_theta_theta.png", image_fit=(4.9, 4.9))
    add_callout(s, "Theta* đánh đổi tốc độ và đảm bảo tối ưu để đổi lấy quỹ đạo any-angle mượt hơn.", size=19)
    add_notes(s, "Lê Quang Minh · 10:35–11:53 · Kết luận Theta*; chuyển sang JPS.")

    build_section(prs, 4, "JPS", "Pruning đối xứng, jump point và tối ưu trên lưới.", 4)
    # 17 — JPS idea
    s = new_slide(prs, "JPS — pruning đối xứng", speaker=SPEAKERS["triet"])
    add_card(s, 1.12, 2.95, 8.33, 5.90, label="Symmetry pruning", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             bullets=[
                 "Nhiều thứ tự bước cho cùng một optimal cost.",
                 "Chỉ giữ **natural / forced** neighbor; prune phần còn lại.",
                 "Chỉ mở rộng **jump point** và goal.",
                 "Bước chéo no-corner-cutting: 0 forced neighbor.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.95, 8.69, 5.90, label="Quy tắc pruning (no corner cutting)", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             image=ASSETS / "theory_jps.png", image_fit=(7.9, 4.45),
             caption="Đi thẳng có forced neighbor · đi chéo có 0 forced neighbor.",
             label_w=5.1)
    add_callout(s, "JPS = A* trên một jump-point graph đã nén.")
    add_notes(s, "Trần Minh Triết · 11:53–12:35 · JPS: symmetry, natural/forced, jump point; minh họa theory_jps.png.")

    # 18 — JPS jump point/proof
    s = new_slide(prs, "Jump point, proof & complexity", speaker=SPEAKERS["triet"])
    add_card(s, 1.12, 2.82, 10.20, 6.02, label="Jump point & optimality", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             bullets=[
                 "Jump: goal, forced neighbor, hoặc diagonal sub-jump.",
                 "Canonical optimal path → mọi turn là jump point.",
                 "Thiếu forced diagonal → có thể mất tối ưu.",
                 "Test 3×3 cho trường hợp forced diagonal.",
             ], body_size=20)
    add_card(s, 11.87, 2.82, 7.01, 6.02, label="Độ phức tạp", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK)
    add_text(s, 12.25, 3.65, 6.25, 1.15, "O(|V_J| log |V_J| + C_scan)", size=28, color=ORANGE_DARK, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER)
    add_text(s, 12.25, 5.05, 6.25, 0.9, "thời gian; O(|V_J|) bộ nhớ", size=20, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(s, 12.25, 6.30, 6.25, 1.0, "Worst case = A*", size=30, color=GRAY, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER)
    add_callout(s, "Pruning đúng + heuristic admissible → bảo toàn optimality.", size=18.5)
    add_notes(s, "Trần Minh Triết · 12:35–13:10 · Jump point, proof sketch, complexity; chuẩn bị animation.")

    # 19 — animation JPS
    add_animation_slide(
        prs, CLIPS / "jps.mp4", STILLS / "jps_final.png", SPEAKERS["triet"],
        "Trần Minh Triết · 13:10–13:22 · Bật jps.mp4 (12s); giữ frame cuối."
    )

    # 20 — JPS results
    s = new_slide(prs, "JPS — ít node hơn, nhanh hơn", speaker=SPEAKERS["triet"])
    add_picture_fit(s, ASSETS / "fig_jps_scaling.png", 3.0, 2.35, 14.0, 6.88)
    add_callout(s, "Median expanded: 514,5 vs 51.902,5 (109,4×) · Speedup: 16,63× · p = 3,64×10⁻¹³", y=9.35, h=0.95, size=18.5)
    add_source(s, "Nguồn: results/final/jps_vs_astar.csv · 70 scenario")
    add_notes(s, "Trần Minh Triết · 13:22–14:20 · Median expanded 514,5 vs 51.902,5; speedup 16,63×.")

    # 21 — JPS ablation
    s = new_slide(prs, "Ablation: cache & density", speaker=SPEAKERS["triet"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Ablation", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             bullets=[
                 "Jump cache: giảm **9,8%** scanned cell (room) nhưng chạy chậm hơn (p = 1,55×10⁻⁹) → tắt mặc định.",
                 "Density 5–30%: mật độ tăng → mở rộng nhiều hơn.",
                 "Density 40%: **percolation** làm path ngắn lại (41,4 → 19,0).",
                 "Luôn đọc runtime kèm path length.",
             ], body_size=18.5)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Density scaling", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             image=ASSETS / "fig_density_scaling.png", image_fit=(7.8, 3.9),
             caption="A*/Theta*/JPS theo obstacle density.")
    add_callout(s, "Bài học: đo trên implementation cụ thể.", size=19)
    add_source(s, "Nguồn: results/final/jps_vs_astar.csv · density_scaling.csv")
    add_notes(s, "Trần Minh Triết · 14:20–15:40 · Cache và density; 40% là percolation effect.")

    # 22 — JPS conclusion
    s = new_slide(prs, "Kết luận phần JPS", speaker=SPEAKERS["triet"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Kết luận JPS", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "Nhanh nhất: **35 vs 1.093** trên scenario 0.",
                 "70 scenario: lợi thế vẫn rất lớn.",
                 "Phụ thuộc cấu trúc map; worst case vẫn A*.",
                 "Cache không giúp Python; đo theo map family.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="JPS map", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             image=ASSETS / "map_jps_jps.png", image_fit=(4.9, 4.9))
    add_callout(s, "JPS chứng minh tối ưu hóa đúng cấu trúc đồ thị mang lại speedup lớn mà không hy sinh optimality.", size=18.5)
    add_notes(s, "Trần Minh Triết · 15:40–17:03 · Kết luận JPS; chuyển sang ACO.")

    build_section(prs, 5, "ACO", "Ant Colony Optimization và biến thể informed ACO.", 5)
    # 23 — ACO idea
    s = new_slide(prs, "ACO — học đường đi từ pheromone", speaker=SPEAKERS["tuan"])
    add_card(s, 1.12, 2.95, 8.33, 5.90, label="Ant colony", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             bullets=[
                 "Ant chọn neighbor theo xác suất ∝ **τ^α · η^β**.",
                 "Chống chu trình (cycle); gặp ngõ cụt → fail.",
                 "Bay hơi và deposit theo best-so-far path.",
                 "Bảng pheromone thưa + lazy evaporation.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.95, 8.69, 5.90, label="Chọn cạnh & vòng lặp ACO", label_bg=LIGHT_RED, label_fg=RED_DARK,
             image=ASSETS / "theory_aco.png", image_fit=(7.9, 4.45),
             caption="Xác suất chọn cạnh và 4 bước trong mỗi vòng lặp.",
             label_w=4.3)
    add_callout(s, "ACO không có expanded node; dùng evaluations.")
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 17:03–17:50 · ACO: τ^α η^β, cycle, pheromone; minh họa theory_aco.png.")

    # 24 — ACO naive
    s = new_slide(prs, "ACO naive & ý nghĩa hội tụ", speaker=SPEAKERS["tuan"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Naive & complexity", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             bullets=[
                 "**η = 1/(1+d)**: d hàng trăm → trọng số gần phẳng.",
                 "**O(n_ants · L)** mỗi vòng.",
                 "Hội tụ = best-so-far cost giảm qua các vòng.",
                 "Median/IQR nhiều seed; **không chứng minh optimum**.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Naive heuristic", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK)
    add_text(s, 10.75, 4.05, 7.55, 1.45, "η = 1 / (1 + d)", size=46, color=BLUE_DARK, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER)
    add_text(s, 10.90, 5.65, 7.25, 1.15, "d = octile distance tới goal", size=27, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(s, 10.90, 7.10, 7.25, 0.85, "Trước path đầu tiên: gần random walk", size=20, color=GRAY, align=PP_ALIGN.CENTER)
    add_callout(s, "Thông tin hướng dẫn quá yếu ở quy mô lớn: 500 ms chỉ đủ kiểm chứng bản chất heuristic.", size=18.5)
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 17:50–18:30 · ACO naive: scale-dependence, complexity, convergence.")

    # 25 — informed ACO
    s = new_slide(prs, "Informed ACO — hybrid A*–ACO", speaker=SPEAKERS["tuan"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Informed", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "**η = 1/(1 + c + h(v) − h(u))**.",
                 "Potential: octile hoặc Dijkstra cost-to-go.",
                 "Dijkstra preprocessing ngoài timer; ~**2 MiB**.",
                 "Informed ≠ ACO thuần; là **hybrid**.",
             ], body_size=19.5)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="Excess-cost potential", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK)
    add_text(s, 10.70, 4.25, 7.65, 1.25, "η = 1 / (1 + c + h(v) − h(u))", size=32, color=ORANGE_DARK, bold=True, font=FONT_BOLD, align=PP_ALIGN.CENTER)
    add_text(s, 10.90, 5.80, 7.25, 0.9, "h = octile hoặc exact Dijkstra", size=24, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(s, 10.90, 7.10, 7.25, 0.85, "Move trên optimal path: delta = 0", size=20, color=GRAY, align=PP_ALIGN.CENTER)
    add_callout(s, "Clip tiếp theo (seed 0, β=2,5, 13 vòng) minh họa quá trình cải thiện best-so-far cost.", size=18.5)
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 18:30–19:10 · Informed ACO; Dijkstra potential; hybrid.")

    # 26 — animation ACO
    add_animation_slide(
        prs, CLIPS / "aco.mp4", STILLS / "aco_final.png", SPEAKERS["tuan"],
        "Nguyễn Hoàng Quốc Tuấn · 19:10–19:22 · Bật aco.mp4 (12s); giữ frame cuối."
    )

    # 27 — ACO results
    s = new_slide(prs, "ACO naive vs informed", speaker=SPEAKERS["tuan"])
    add_picture_fit(s, ASSETS / "fig_aco_quality.png", 1.12, 2.78, 11.20, 5.50)
    add_card(s, 12.72, 2.78, 6.15, 5.50, label="Key numbers", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             bullets=[
                 "Naive: **1,4%** success (0% maze).",
                 "Octile β=8: **19,7%** success.",
                 "Dijkstra β=8: **98,6%** (gap **0,24%**).",
                 "Room 100%, maze 96,7%.",
                 "Fail duy nhất: **maze512-1-0[9]** (opt 4.288 > step_limit 4.160).",
             ], body_size=17.0)
    add_callout(s, "Informed là hybrid; kết quả chính thức dùng β=8, 30 seed, 500 ms.")
    add_source(s, "Nguồn: main.csv + aco_informed_*; informed β=8")
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 19:22–20:10 · Naive 1,4% vs informed 98,6%; gap 0,24%.")

    # 28 — ACO tuning
    s = new_slide(prs, "Tuning β — tham số chi phối", speaker=SPEAKERS["tuan"])
    add_picture_fit(s, ASSETS / "fig_aco_beta_sweep.png", 3.0, 2.35, 14.0, 6.88)
    add_callout(s, "β=1: 31,7% / gap 0,847 · β=8: 100% / 0,0005 (TUNE) · α, ρ, n_ants đều giữ 78,3%.", y=9.35, h=0.95, size=18.0)
    add_source(s, "Nguồn: results/final/aco_sweep_beta.csv · TUNE")
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 20:10–20:45 · β là tham số chi phối; α/ρ/n_ants ít hơn.")

    # 29 — convergence and memory
    s = new_slide(prs, "Hội tụ & peak memory", speaker=SPEAKERS["tuan"])
    add_card(s, 1.12, 2.82, 8.30, 5.75, label="Convergence", label_bg=LIGHT_BLUE, label_fg=BLUE_DARK,
             image=ASSETS / "fig_aco_convergence.png", image_fit=(7.2, 4.0),
             caption="Median best-so-far ± IQR; naive 0/10.")
    add_card(s, 10.57, 2.82, 8.30, 5.75, label="Peak memory", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             image=ASSETS / "fig_peak_memory.png", image_fit=(7.2, 3.6),
             caption="Informed Dijkstra thêm khoảng 2 MiB.")
    add_callout(s, "Một seed tốt không chứng minh optimum; đo cả memory.", size=19)
    add_source(s, "Nguồn: aco_curves_16room_000_0.csv · memory_probe.csv")
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 20:45–21:30 · Hội tụ 10 seed; baseline ~19 MiB; +2 MiB potential.")

    # 30 — ACO conclusion
    s = new_slide(prs, "Kết luận phần ACO", speaker=SPEAKERS["tuan"])
    add_card(s, 1.12, 2.82, 8.33, 6.02, label="Kết luận ACO", label_bg=LIGHT_RED, label_fg=RED_DARK,
             bullets=[
                 "Pure ACO thất bại (1,4%); bản informed cần exact potential.",
                 "Heuristic scale và budget quyết định chất lượng.",
                 "No Free Lunch: kết luận theo map family / metric.",
                 "Informed là **hybrid A*–ACO**, không phải pure ACO.",
             ], body_size=19.0)
    add_card(s, 10.19, 2.82, 8.69, 6.02, label="ACO map", label_bg=LIGHT_YELLOW, label_fg=ORANGE_DARK,
             image=ASSETS / "map_aco.png", image_fit=(4.9, 4.9))
    add_callout(s, "Chất lượng ACO trên lưới lớn phụ thuộc vào thông tin dẫn hướng nhiều hơn số lượng ant.", size=19)
    add_notes(s, "Nguyễn Hoàng Quốc Tuấn · 21:30–22:31 · Kết luận ACO; chuyển sang Minh.")

    build_section(prs, 6, "Kết luận", "So sánh bốn thuật toán, giới hạn và hướng phát triển.", 6)
    # 31 — final comparison
    s = new_slide(prs, "Kết luận tổng quát", speaker=SPEAKERS["minh_final"])
    add_picture_fit(s, ASSETS / "fig_main_runtime_expanded.png", 1.12, 2.68, 11.25, 5.55)
    add_card(s, 12.80, 2.68, 6.07, 5.55, label="Điểm chính", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "A*/JPS tối ưu 70/70; JPS nhanh hơn (**16,63×**) nhưng phụ thuộc map geometry.",
                 "Theta* ngắn hơn ~4,5%, đánh đổi chi phí LOS.",
                 "Pure ACO yếu (1,4%); informed β=8 đạt **98,6%**, gap **0,24%**.",
                 "Cần đo đủ: cost, gap, runtime, expanded/evals, success, memory.",
             ], body_size=17.0)
    add_callout(s, "Không có thuật toán nào tối ưu trong mọi trường hợp.", size=20)
    add_source(s, "Hình: main.csv (không gồm ACO) · ACO: aco_informed_dijkstra_beta8.csv")
    add_notes(s, "Lê Quang Minh · 22:31–22:55 · Tổng hợp 4 thuật toán; hình chính không gồm ACO.")

    # 32 — limitations
    s = new_slide(prs, "Giới hạn & hướng phát triển", speaker=SPEAKERS["minh_final"])
    add_card(s, 1.12, 2.82, 8.68, 5.90, label="Giới hạn", label_bg=LIGHT_RED, label_fg=RED_DARK,
             bullets=[
                 "10 scenario/map; một máy; Python thuần.",
                 "ACO budget 500 ms; step_limit 4.160 < opt maze512-1-0[9] (4.288).",
                 "Theta* chưa có exact any-angle reference.",
                 "Chưa triển khai phần mở rộng 3D SPSO.",
             ], body_size=18.5)
    add_card(s, 10.18, 2.82, 8.69, 5.90, label="Hướng phát triển", label_bg=LIGHT_GREEN, label_fg=GREEN_DARK,
             bullets=[
                 "Thêm GA/PSO; benchmark lớn hơn.",
                 "Implementation biên dịch; tối ưu constant factor.",
                 "Exact any-angle reference; visibility graph.",
                 "Potential tốt hơn cho informed ACO.",
             ], body_size=19.5)
    add_callout(s, "Kết luận luôn đặt trong map family và metric cụ thể.", size=19)
    add_notes(s, "Lê Quang Minh · 22:55–23:15 · Giới hạn và hướng phát triển.")

    # 33 — closing
    build_final(prs)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
