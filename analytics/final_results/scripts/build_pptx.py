#!/usr/bin/env python3
"""
Build the master's thesis defense presentation in Armenian.

Style notes (mirroring bachelor's diploma deck):
- 10" x 5.625" widescreen
- Dark navy background (#0F1F3D) with subtle teal accent (#24CBE5)
- Light gray body text (#F3F3F3), white for titles
- Trebuchet MS for headings, Sylfaen for Armenian body
- Heavy use of figures from analytics/final_results

Output: presentation_hy.pptx + speech_hy.md (per-slide speech text)
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

ROOT = Path("/Users/vahagnmargaryan/gromacs/thesis")
ANALYTICS = ROOT / "analytics" / "final_results"
OUT_PPTX = ROOT / "presentation_hy.pptx"
OUT_SPEECH = ROOT / "presentation_hy_speech.md"

# Brand palette mirroring the bachelor's diploma deck
BG = RGBColor(0x0F, 0x1F, 0x3D)        # deep navy
BG_DARKER = RGBColor(0x09, 0x14, 0x2A)  # darker navy for footers/sidebars
TEXT = RGBColor(0xF3, 0xF3, 0xF3)       # near-white body
TITLE = RGBColor(0xFF, 0xFF, 0xFF)       # crisp white
ACCENT = RGBColor(0x24, 0xCB, 0xE5)     # bright teal accent
ACCENT_DIM = RGBColor(0x16, 0x86, 0x99)  # dimmer teal
MUTED = RGBColor(0xB8, 0xC2, 0xCC)      # muted blue-gray
GREEN = RGBColor(0x2E, 0xCC, 0x71)
ORANGE = RGBColor(0xFD, 0xAE, 0x61)

ARM_FONT = "Sylfaen"  # for Armenian body text
HEAD_FONT = "Trebuchet MS"  # for English/Latin headers

SLIDE_W = Inches(10)
SLIDE_H = Inches(5.625)


def set_solid_bg(slide, color: RGBColor) -> None:
    """Set slide background fill to a solid color."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, color: RGBColor, line_color: RGBColor | None = None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
    return shape


def add_text(
    slide,
    x, y, w, h,
    text: str,
    *,
    font: str = ARM_FONT,
    size: int = 14,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = TEXT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_multitext(
    slide,
    x, y, w, h,
    runs: list[tuple[str, dict]],  # list of (text, font kwargs)
    *,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    for i, (txt, kw) in enumerate(runs):
        if "\n" in txt:
            parts = txt.split("\n")
            for j, part in enumerate(parts):
                if j > 0:
                    p = tf.add_paragraph()
                    p.alignment = align
                if part:
                    r = p.add_run()
                    r.text = part
                    apply_font(r, kw)
        else:
            r = p.add_run()
            r.text = txt
            apply_font(r, kw)
    return tb


def apply_font(run, kw: dict) -> None:
    run.font.name = kw.get("font", ARM_FONT)
    run.font.size = Pt(kw.get("size", 14))
    run.font.bold = kw.get("bold", False)
    run.font.italic = kw.get("italic", False)
    run.font.color.rgb = kw.get("color", TEXT)


def add_bullet_list(
    slide,
    x, y, w, h,
    items: list[str],
    *,
    font: str = ARM_FONT,
    size: int = 14,
    color: RGBColor = TEXT,
    bullet_color: RGBColor = ACCENT,
):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        # bullet glyph
        b = p.add_run()
        b.text = "▸  "
        b.font.name = font
        b.font.size = Pt(size)
        b.font.bold = True
        b.font.color.rgb = bullet_color
        # item text
        r = p.add_run()
        r.text = item
        r.font.name = font
        r.font.size = Pt(size)
        r.font.color.rgb = color
        if i > 0:
            p.space_before = Pt(6)
    return tb


def add_picture_centered(slide, image_path: Path, *, max_w: float = 8.5,
                         max_h: float = 4.0, top: float = 1.2) -> None:
    """Insert image centered horizontally with a max width/height bound."""
    from PIL import Image as PILImage
    with PILImage.open(image_path) as img:
        iw, ih = img.size
    aspect = iw / ih
    w = max_w
    h = w / aspect
    if h > max_h:
        h = max_h
        w = h * aspect
    left = (10.0 - w) / 2
    slide.shapes.add_picture(str(image_path), Inches(left), Inches(top),
                              width=Inches(w), height=Inches(h))


def slide_title_bar(slide, title: str) -> None:
    """Add the standard title bar at the top of a content slide."""
    # Accent vertical bar
    add_rect(slide, Inches(0.4), Inches(0.35), Inches(0.08),
             Inches(0.55), ACCENT)
    # Title text
    add_text(slide, Inches(0.6), Inches(0.32), Inches(9), Inches(0.65),
             title, font=ARM_FONT, size=26, bold=True, color=TITLE)
    # Footer accent
    add_rect(slide, Inches(0), Inches(5.45), Inches(10), Inches(0.18),
             BG_DARKER)
    add_rect(slide, Inches(0), Inches(5.45), Inches(0.5), Inches(0.18),
             ACCENT)


# ============================ Slide builders ============================== #

def make_title_slide(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    set_solid_bg(s, BG)

    # Decorative diagonal stripes (using lines)
    for i, y_off in enumerate([0.6, 1.1, 1.6, 2.1]):
        add_rect(s, Inches(7.5 + 0.3 * i), Inches(0.3 + y_off),
                 Inches(0.04), Inches(2.5), ACCENT_DIM)

    # University header
    add_text(s, Inches(0.6), Inches(0.4), Inches(9), Inches(0.4),
             "ԵՐԵՎԱՆԻ ՊԵՏԱԿԱՆ ՀԱՄԱԼՍԱՐԱՆ",
             font=ARM_FONT, size=14, bold=True, color=ACCENT,
             align=PP_ALIGN.LEFT)
    add_text(s, Inches(0.6), Inches(0.75), Inches(9), Inches(0.3),
             "Ֆիզիկայի ինստիտուտ • Մոլեկուլային ֆիզիկայի ամբիոն",
             font=ARM_FONT, size=11, color=MUTED, align=PP_ALIGN.LEFT)

    # Main title
    add_text(s, Inches(0.6), Inches(1.55), Inches(8.8), Inches(0.5),
             "ՄԱԳԻՍՏՐՈՍԱԿԱՆ ԹԵԶ",
             font=HEAD_FONT, size=18, bold=True, color=ACCENT,
             align=PP_ALIGN.LEFT)
    # Title (multi-line)
    title = ("Մարդու թելոմերային ԴՆԹ-ի GC-ով հարուստ տեղամասերի կառուցվածքի "
             "համակարգչային մոդելավորումը մոլեկուլային դինամիկայի մեթոդներով")
    add_text(s, Inches(0.6), Inches(2.1), Inches(8.8), Inches(1.6),
             title, font=ARM_FONT, size=20, bold=True, color=TITLE,
             align=PP_ALIGN.LEFT)

    # Author / supervisor block
    add_text(s, Inches(0.6), Inches(4.0), Inches(4.4), Inches(0.3),
             "Ուսանող` Մարգարյան Վահագն",
             font=ARM_FONT, size=14, bold=True, color=TEXT)
    add_text(s, Inches(0.6), Inches(4.35), Inches(4.4), Inches(0.3),
             "Գիտական ղեկավար` ֆիզ.մաթ.գիտ. դոկտոր,",
             font=ARM_FONT, size=12, color=TEXT)
    add_text(s, Inches(0.6), Inches(4.6), Inches(4.4), Inches(0.3),
             "պրոֆեսոր Եվա Դալյան",
             font=ARM_FONT, size=12, color=TEXT)

    # Year + accent
    add_rect(s, Inches(0), Inches(5.35), Inches(10), Inches(0.28), BG_DARKER)
    add_text(s, Inches(0.6), Inches(5.34), Inches(4), Inches(0.3),
             "ԵՊՀ 2026",
             font=HEAD_FONT, size=14, bold=True, color=ACCENT)
    add_text(s, Inches(5.6), Inches(5.34), Inches(4), Inches(0.3),
             "Computer modeling of telomeric G-quadruplex DNA",
             font=HEAD_FONT, size=10, italic=True, color=MUTED,
             align=PP_ALIGN.RIGHT)


def make_research_goal(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Հետազոտության նպատակը")

    # Left column: bachelor's foundation
    add_rect(s, Inches(0.4), Inches(1.2), Inches(4.5), Inches(3.9),
             BG_DARKER)
    add_text(s, Inches(0.6), Inches(1.3), Inches(4.2), Inches(0.4),
             "Բակալավրի հիմքը (2024)",
             font=HEAD_FONT, size=14, bold=True, color=ACCENT)
    add_bullet_list(
        s, Inches(0.6), Inches(1.75), Inches(4.2), Inches(3.3),
        [
            "Հաջորդականություն`",
            "d[A(GGGTTA)₃GGG] — TelG, 22-մեր",
            "Հալման ջերմաստիճան *T*ₘ ≈ 60–75 °C",
            "Փորձարարական մատրից` 3 pH × 4 [NaCl]",
            "ՇԴ + ՈՒՄ սպեկտրոֆոտոմետրիա",
            "Արդյունք` ՇԴ-ն չի փոխվում, *T*ₘ ↑ log[Na⁺]-ի հետ",
        ],
        size=12,
    )

    # Right column: master's extension
    add_rect(s, Inches(5.1), Inches(1.2), Inches(4.5), Inches(3.9),
             BG_DARKER)
    add_text(s, Inches(5.3), Inches(1.3), Inches(4.2), Inches(0.4),
             "Մագիստրոսական ընդլայնումը",
             font=HEAD_FONT, size=14, bold=True, color=ACCENT)
    add_bullet_list(
        s, Inches(5.3), Inches(1.75), Inches(4.2), Inches(3.3),
        [
            "Ատոմիստիկ ՄԴ զուգահեռ` 1 նս × 36 պայման",
            "Մատրից` 3 *T* × 3 pH × 4 [NaCl]",
            "*T* = 290, 300, 330 Կ (հալման ստորոտը)",
            "Ուղղակի կառուցվածքային դիտարկելիներ",
            "Հանգույցների ճկունություն, Հուգստինային",
            "ցանց, RMSD, *R*_g — ատոմ-ատոմ",
        ],
        size=12,
    )


def make_telomere_intro(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Թելոմերային G-քառյակը")

    # Left — text
    add_text(s, Inches(0.6), Inches(1.2), Inches(5.0), Inches(0.4),
             "Կենսաբանական պատկերը",
             font=HEAD_FONT, size=15, bold=True, color=ACCENT)

    add_bullet_list(
        s, Inches(0.6), Inches(1.7), Inches(5.0), Inches(3.5),
        [
            "Թելոմերները քրոմոսոմների ծայրերի պաշտպանն են",
            "3′ ելուստը` միաթել, GGGTTA-ի կրկնություններ",
            "Կարող է ծալվել` G-quadruplex (G4)",
            "G-քառյակը` 4 գուանին + Հուգստինի 8 H-կապ",
            "Կենտրոնական ալիքում` Na⁺ կամ K⁺",
            "Ռեպրեսում է թելոմերազը → հակաքաղցկեղային թիրախ",
        ],
        size=12,
    )

    # Right — schematic via shapes
    cx, cy = Inches(7.7), Inches(2.7)
    # Draw 3 stacked tetrads (rectangles)
    for i, y in enumerate([1.3, 2.4, 3.5]):
        add_rect(s, Inches(6.4), Inches(y), Inches(2.6), Inches(0.7),
                 ACCENT_DIM if i % 2 == 0 else BG_DARKER, ACCENT)
        add_text(s, Inches(6.4), Inches(y + 0.15), Inches(2.6), Inches(0.4),
                 f"G-tetrad {i+1}",
                 font=HEAD_FONT, size=12, bold=True, color=TITLE,
                 align=PP_ALIGN.CENTER)
    # Central Na+ ions
    for y in [1.95, 3.05]:
        circle = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(7.55),
                                     Inches(y), Inches(0.35), Inches(0.35))
        circle.fill.solid()
        circle.fill.fore_color.rgb = ACCENT
        circle.line.fill.background()
        add_text(s, Inches(7.55), Inches(y + 0.04), Inches(0.35),
                 Inches(0.3), "Na⁺",
                 font=HEAD_FONT, size=10, bold=True, color=BG,
                 align=PP_ALIGN.CENTER)
    # Caption
    add_text(s, Inches(6.0), Inches(4.45), Inches(3.5), Inches(0.3),
             "Հակազուգահեռ «զամբյուղ» (PDB 143D)",
             font=ARM_FONT, size=10, italic=True, color=MUTED,
             align=PP_ALIGN.CENTER)


def make_why_md(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Ինչու՞ մոլեկուլային դինամիկա")

    # Three column layout
    cols = [
        ("Ի՞նչ չի լուծում", [
            "ՈՒՄ. չի տալիս ատոմ-ատոմ ինֆորմացիա",
            "ՇԴ. տոպոլոգիա, սակայն ոչ տեղային նվազումներ",
            "Հալման կորը. ոչ մեխանիզմ",
        ], MUTED),
        ("Ի՞նչ ավելացնում է ՄԴ-ն", [
            "Յուրաքանչյուր ատոմի դիրք` 10 պս կտրվածքով",
            "Հուգստինային ցանցի ակնթարթային քանակ",
            "Հանգույցների ճկունության RMSF",
            "Իոնների մթնոլորտի դետալներ",
        ], ACCENT),
        ("Որտե՞ղ է սահմանը", [
            "1 նս արտադրողական — փորձնական է",
            "Ֆիքսված պրոտոնացում — pH-ը կազմակ.",
            "Չի տալիս լրիվ *T*ₘ-ը (REMD-ի կարիք)",
        ], ORANGE),
    ]

    for i, (heading, items, hcolor) in enumerate(cols):
        x = 0.4 + i * 3.2
        add_rect(s, Inches(x), Inches(1.25), Inches(3.0), Inches(3.85),
                 BG_DARKER)
        add_rect(s, Inches(x), Inches(1.25), Inches(3.0), Inches(0.05),
                 hcolor)
        add_text(s, Inches(x + 0.15), Inches(1.4), Inches(2.7), Inches(0.4),
                 heading, font=HEAD_FONT, size=12, bold=True, color=hcolor)
        add_bullet_list(s, Inches(x + 0.15), Inches(1.85), Inches(2.75),
                        Inches(3.15), items, size=11,
                        bullet_color=hcolor)


def make_force_field(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Ուժային դաշտ, ջուր, իոններ")

    rows = [
        ("Ուժային դաշտ", "AMBER99SB-ILDN",
         "Բարելավում` parmbsc1 / OL15 (ապագա)"),
        ("Ջրի մոդել", "TIP3P (3-կետ, կոշտ)",
         "Բարելավում` OPC / OPC3"),
        ("Իոնային մոդել", "Լռելյայն Na⁺ / Cl⁻",
         "Բարելավում` Joung–Cheatham (բարձր [Na⁺])"),
        ("Տուփ", "դոդեկահեդրոն, 1.2 նմ կլիար.",
         "≈12 000 ատոմ լրիվ համակարգում"),
        ("Էլեկտրաստատիկա", "PME, *r*_C = 1.2 նմ",
         "Անհրաժեշտ բարձր լիցքավոր ԴՆԹ-ի համար"),
        ("Կապեր", "LINCS, h-bonds",
         "Թույլ է տալիս 2 ֆս ինտեգրման քայլ"),
    ]
    y0 = 1.25
    row_h = 0.55
    for i, (label, val, note) in enumerate(rows):
        y = y0 + i * row_h
        if i % 2 == 0:
            add_rect(s, Inches(0.4), Inches(y), Inches(9.2),
                     Inches(row_h - 0.05), BG_DARKER)
        add_text(s, Inches(0.6), Inches(y + 0.07), Inches(2.4),
                 Inches(row_h - 0.1), label,
                 font=HEAD_FONT, size=12, bold=True, color=ACCENT)
        add_text(s, Inches(3.1), Inches(y + 0.07), Inches(3.0),
                 Inches(row_h - 0.1), val,
                 font=HEAD_FONT, size=12, color=TITLE)
        add_text(s, Inches(6.2), Inches(y + 0.07), Inches(3.4),
                 Inches(row_h - 0.1), note,
                 font=ARM_FONT, size=10, italic=True, color=MUTED)


def make_36_matrix(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "36-պայմանանոց մատրիցը")

    # Left: explanation
    add_text(s, Inches(0.4), Inches(1.2), Inches(4.0), Inches(0.4),
             "Երեք առանցքների խաչահատում",
             font=HEAD_FONT, size=14, bold=True, color=ACCENT)
    add_bullet_list(
        s, Inches(0.4), Inches(1.7), Inches(4.0), Inches(3.5),
        [
            "*T* = 290, 300, 330 Կ — 3 կտրվածք",
            "pH = 5.5, 6.5, 7.0 — 3 կտրվածք",
            "[NaCl] = 50, 100, 200, 400 մՄ — 4",
            "3 × 3 × 4 = 36 անկախ պայման",
            "1 նս արտադրողական × 36 = 36 նս",
            "Մոտ 14 ժամ` մեկ աշխատանքային կայանում",
        ],
        size=12,
    )

    # Right: a compact 3 (T-blocks stacked) × (4 NaCl × 3 pH cells) matrix viz
    # Container area: x=5.0..9.6" (4.6" wide), y=1.2..4.5"
    Ts = [290, 300, 330]
    Nas = [50, 100, 200, 400]
    pHs = ["5.5", "6.5", "7.0"]
    cell = 0.32   # cell side (inches)
    label_pH_w = 0.32  # left column for pH labels
    block_w = label_pH_w + 4 * cell  # 0.32 + 1.28 = 1.6
    gap_x = 0.1
    total_w = 3 * block_w + 2 * gap_x  # 4.8 + 0.2 = 5.0
    bx0 = 5.0  # starting x
    by_title = 1.25
    by_header = 1.55
    by_cells = 1.83

    for ti, T in enumerate(Ts):
        bx = bx0 + ti * (block_w + gap_x)
        # T-block title
        add_text(s, Inches(bx), Inches(by_title), Inches(block_w),
                 Inches(0.25), f"T = {T} Կ",
                 font=HEAD_FONT, size=11, bold=True, color=ACCENT,
                 align=PP_ALIGN.CENTER)
        # Header row: [NaCl] on top
        for ni, Na in enumerate(Nas):
            add_text(s, Inches(bx + label_pH_w + ni * cell),
                     Inches(by_header),
                     Inches(cell), Inches(0.22), str(Na),
                     font=HEAD_FONT, size=7, color=MUTED,
                     align=PP_ALIGN.CENTER)
        # Header col: pH on left
        for pi, pH in enumerate(pHs):
            add_text(s, Inches(bx), Inches(by_cells + pi * cell),
                     Inches(label_pH_w), Inches(cell), pH,
                     font=HEAD_FONT, size=8, color=MUTED,
                     anchor=MSO_ANCHOR.MIDDLE,
                     align=PP_ALIGN.CENTER)
        # Cells (3 rows pH × 4 cols NaCl)
        for pi in range(3):
            for ni in range(4):
                cell_shape = s.shapes.add_shape(
                    MSO_SHAPE.RECTANGLE,
                    Inches(bx + label_pH_w + ni * cell),
                    Inches(by_cells + pi * cell),
                    Inches(cell - 0.02), Inches(cell - 0.02),
                )
                cell_shape.fill.solid()
                cell_shape.fill.fore_color.rgb = ACCENT_DIM if T == 300 else \
                    RGBColor(0x16, 0x4A, 0x6E) if T == 290 else \
                    RGBColor(0x8B, 0x2E, 0x2E)
                cell_shape.line.color.rgb = TITLE
                cell_shape.line.width = Pt(0.5)

    # Captions / notes underneath
    add_text(s, Inches(5.0), Inches(3.6), Inches(4.6), Inches(0.4),
             "Յուր. ցել = 1 ՄԴ պայման; տողեր = pH, սյուներ = [NaCl]",
             font=ARM_FONT, size=11, italic=True, color=MUTED,
             align=PP_ALIGN.LEFT)
    add_text(s, Inches(5.0), Inches(3.95), Inches(4.6), Inches(0.4),
             "Գույնը` ջերմ. (կապ. 290 / տեալ 300 / կարմ. 330)",
             font=ARM_FONT, size=11, italic=True, color=MUTED,
             align=PP_ALIGN.LEFT)
    add_text(s, Inches(5.0), Inches(4.3), Inches(4.6), Inches(0.4),
             "Ստուգում` ⟨T⟩ = 290.07 / 299.91 / 330.21 Կ ✓",
             font=ARM_FONT, size=11, color=ACCENT,
             align=PP_ALIGN.LEFT)


def make_pipeline(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "GROMACS պայպլայնը մեկ պայմանի համար")

    steps = [
        ("EM", "Էներգիայի մինիմիզացիա", "հանում է վատ կոնտակտները"),
        ("NVT", "50 պս հավասարակշռում", "ջեռուցում, դիրքի սահմ.\n300 Կ-ի համար V-rescale"),
        ("NPT_eq", "50 պս հավասարակշռում", "Berendsen բարոստատ\nծավալը հանգստացնում է"),
        ("NPT prod", "1 նս արտադրողական", "Parrinello–Rahman\n+ PME + LINCS"),
    ]
    n = len(steps)
    box_w = 2.05
    gap = 0.12
    total = n * box_w + (n - 1) * gap
    start_x = (10 - total) / 2
    y = 2.2

    for i, (tag, title, desc) in enumerate(steps):
        x = start_x + i * (box_w + gap)
        add_rect(s, Inches(x), Inches(y), Inches(box_w), Inches(2.5),
                 BG_DARKER)
        # Top tag
        add_rect(s, Inches(x), Inches(y), Inches(box_w), Inches(0.5),
                 ACCENT)
        add_text(s, Inches(x), Inches(y + 0.05), Inches(box_w), Inches(0.45),
                 tag, font=HEAD_FONT, size=18, bold=True, color=BG,
                 align=PP_ALIGN.CENTER)
        # Title
        add_text(s, Inches(x + 0.1), Inches(y + 0.65), Inches(box_w - 0.2),
                 Inches(0.7), title,
                 font=ARM_FONT, size=12, bold=True, color=TITLE,
                 align=PP_ALIGN.CENTER)
        # Description
        add_text(s, Inches(x + 0.1), Inches(y + 1.4), Inches(box_w - 0.2),
                 Inches(1.0), desc,
                 font=ARM_FONT, size=10, color=MUTED,
                 align=PP_ALIGN.CENTER)
        # Arrow between boxes
        if i < n - 1:
            ax = x + box_w
            arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                        Inches(ax + 0.005),
                                        Inches(y + 1.0),
                                        Inches(gap - 0.01),
                                        Inches(0.5))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = ACCENT
            arrow.line.fill.background()

    # Bottom note
    add_text(s, Inches(0.4), Inches(5.0), Inches(9.2), Inches(0.35),
             "36 պայման × (EM + NVT + NPT_eq + NPT_prod) = 144 mdrun-ի անցում",
             font=ARM_FONT, size=11, italic=True, color=MUTED,
             align=PP_ALIGN.CENTER)


def make_analyses(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Վերլուծության դիտարկելիները")

    items = [
        ("RMSD", "Կառուցվածքի շեղումը սկզբից", "gmx rms (DNA)", ACCENT),
        ("R_g", "Գիրացիայի շառավիղ` կոմպակտ.", "gmx gyrate", ACCENT),
        ("Լրիվ H-կապեր", "Բոլոր ներմոլեկ. ջր. կապեր", "gmx hbond-legacy", ACCENT),
        ("G–G Հուգստինային", "Միայն տետրադին պատկ. կապեր", "gmx hbond-legacy + ndx", GREEN),
        ("RMSF", "Յուր. նուկլեոտիդի ճկունություն", "gmx rmsf -res", GREEN),
        ("E_pot, T, P", "Թերմոդինամ. ստուգումներ", "gmx energy", ACCENT_DIM),
    ]

    # 2 columns × 3 rows
    cols = 2
    for i, (name, desc, cmd, color) in enumerate(items):
        col = i % cols
        row = i // cols
        x = 0.4 + col * 4.7
        y = 1.25 + row * 1.2
        add_rect(s, Inches(x), Inches(y), Inches(4.5), Inches(1.05),
                 BG_DARKER)
        add_rect(s, Inches(x), Inches(y), Inches(0.1), Inches(1.05), color)
        add_text(s, Inches(x + 0.2), Inches(y + 0.07), Inches(4.0),
                 Inches(0.4), name,
                 font=HEAD_FONT, size=14, bold=True, color=color)
        add_text(s, Inches(x + 0.2), Inches(y + 0.42), Inches(4.0),
                 Inches(0.35), desc,
                 font=ARM_FONT, size=11, color=TITLE)
        add_text(s, Inches(x + 0.2), Inches(y + 0.72), Inches(4.0),
                 Inches(0.3), cmd,
                 font="Consolas", size=9, italic=True, color=MUTED)


def make_results_intro(prs: Presentation) -> None:
    """Headline numerics — three highlight cards."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Արդյունքները՝ ընդհանուր ակնարկ")

    # 3 highlight cards
    cards = [
        ("36 / 36",
         "Բոլոր պայմանները լրիվ ավարտված",
         "Ոչ մի թվային անկայուն.\nT-ի և P-ի stat. ստուգում OK", ACCENT, 32),
        ("≤ 0.29 nm",
         "RMSD — բասկեթ տոպոլ. պահպ.",
         "բոլոր 290–330 Կ սահմ.\nR_g ≈ 1.04–1.09 nm", GREEN, 32),
        ("−5%",
         "Հուգստ. կապեր 330 Կ-ում",
         "G–G կապեր` 20.5 → 19.6\nապակայ. սկզբնական մեխ.", ORANGE, 36),
    ]

    for i, (big, mid, sub, color, size_big) in enumerate(cards):
        x = 0.4 + i * 3.2
        # Card frame
        add_rect(s, Inches(x), Inches(1.3), Inches(3.0), Inches(3.7),
                 BG_DARKER)
        # Color top stripe
        add_rect(s, Inches(x), Inches(1.3), Inches(3.0), Inches(0.08), color)
        # Big number
        add_text(s, Inches(x), Inches(1.55), Inches(3.0), Inches(1.2),
                 big, font=HEAD_FONT, size=size_big, bold=True, color=color,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # Middle line
        add_text(s, Inches(x + 0.15), Inches(2.85), Inches(2.7), Inches(0.6),
                 mid, font=ARM_FONT, size=13, bold=True, color=TITLE,
                 align=PP_ALIGN.CENTER)
        # Sub
        add_text(s, Inches(x + 0.15), Inches(3.6), Inches(2.7), Inches(1.3),
                 sub, font=ARM_FONT, size=11, color=MUTED,
                 align=PP_ALIGN.CENTER)


def make_figure_slide(prs: Presentation, title: str, image_rel: str,
                      caption: str, sub_bullet: list[str] | None = None) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, title)

    # Picture on left/center
    img_path = ROOT / image_rel
    if not img_path.exists():
        add_text(s, Inches(0.4), Inches(2.0), Inches(9.2), Inches(0.5),
                 f"Missing image: {image_rel}",
                 font=HEAD_FONT, size=14, italic=True, color=ORANGE)
        return

    if sub_bullet:
        # Image left, bullets right
        from PIL import Image as PILImage
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        aspect = iw / ih
        max_w, max_h = 5.8, 3.8
        w = max_w
        h = w / aspect
        if h > max_h:
            h = max_h
            w = h * aspect
        s.shapes.add_picture(str(img_path), Inches(0.3),
                              Inches(1.2 + (3.8 - h) / 2),
                              width=Inches(w), height=Inches(h))
        # Bullets
        add_text(s, Inches(6.4), Inches(1.25), Inches(3.4), Inches(0.4),
                 "Հիմնական դիտարկում",
                 font=HEAD_FONT, size=13, bold=True, color=ACCENT)
        add_bullet_list(s, Inches(6.4), Inches(1.7), Inches(3.4),
                        Inches(3.0), sub_bullet, size=11)
        # Caption (allow wrapping to 2 lines)
        add_text(s, Inches(0.4), Inches(4.95), Inches(9.2), Inches(0.55),
                 caption, font=ARM_FONT, size=10, italic=True, color=MUTED,
                 align=PP_ALIGN.CENTER)
    else:
        # Centered image, caption below
        from PIL import Image as PILImage
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        aspect = iw / ih
        max_w, max_h = 8.4, 3.5
        w = max_w
        h = w / aspect
        if h > max_h:
            h = max_h
            w = h * aspect
        left = (10 - w) / 2
        s.shapes.add_picture(str(img_path), Inches(left),
                              Inches(1.2 + (3.6 - h) / 2),
                              width=Inches(w), height=Inches(h))
        add_text(s, Inches(0.4), Inches(4.95), Inches(9.2), Inches(0.45),
                 caption, font=ARM_FONT, size=11, italic=True, color=MUTED,
                 align=PP_ALIGN.CENTER)


def make_compare_with_experiment(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Համեմատությունը բակալավրի փորձի հետ")

    # Two-column comparison
    cols = [
        ("Փորձ (Diplomayin 2024)", [
            "ՇԴ-ի մաքսիմումը 295 նմ-ում` անփոփ.",
            "*T*ₘ ≈ 60–75 °C ընդգրկույթ",
            "*T*ₘ ↑ log[Na⁺]-ի հետ",
            "ΔH_VH ↑ [Na⁺]-ի հետ",
        ], ACCENT),
        ("ՄԴ (այս աշխատանք, 36 պայման)", [
            "RMSD ≤ 0.29 նմ → տոպոլ. պահպ.",
            "330 Կ ≈ *T*ₘ-ի ստորոտ → 5% Հուգստ. ↓",
            "Ուղղություն ճիշտ, քանակորեն ոչ",
            "ΔH-ն պահանջում է MM-PBSA / REMD",
        ], GREEN),
    ]
    for i, (heading, items, color) in enumerate(cols):
        x = 0.4 + i * 4.8
        add_rect(s, Inches(x), Inches(1.25), Inches(4.6), Inches(3.85),
                 BG_DARKER)
        add_rect(s, Inches(x), Inches(1.25), Inches(4.6), Inches(0.06),
                 color)
        add_text(s, Inches(x + 0.15), Inches(1.4), Inches(4.3), Inches(0.4),
                 heading, font=HEAD_FONT, size=14, bold=True, color=color)
        add_bullet_list(s, Inches(x + 0.15), Inches(1.95), Inches(4.3),
                        Inches(3.1), items, size=12, bullet_color=color)

    # Bottom verdict
    add_text(s, Inches(0.4), Inches(5.05), Inches(9.2), Inches(0.35),
             "Փորձ ↔ ՄԴ. որակական համահունչություն: քանակական լրիվ համեմատությունը պահանջում է REMD",
             font=ARM_FONT, size=11, italic=True, color=ACCENT,
             align=PP_ALIGN.CENTER)


def make_limitations(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Սահմանափակումներ և հաջորդ քայլեր")

    items = [
        ("Տևողություն",
         "1 նս × 36 — փորձնական",
         "Ընդլայնել մինչև 50–100 նս, հատկ. 330 Կ-ի համար"),
        ("Ուժային դաշտ",
         "AMBER99SB-ILDN + TIP3P + լռելյայն իոններ",
         "parmbsc1 / OL15 + OPC + Joung–Cheatham"),
        ("pH",
         "Ֆիքսված պրոտոնացում 3 պիտակների համար",
         "PROPKA նախորոշում կամ CpHMD (phbuilder)"),
        ("Հալման կոր",
         "3 դիսկրետ ջերմաստիճան",
         "Replica-Exchange ՄԴ + WHAM կորի համար"),
        ("Իոնային մթնոլորտ",
         "Կարճ ընտրանք բարձր [NaCl]-ի համար",
         "Joung–Cheatham պարամետրեր ≥ 50 նս հետագծերում"),
    ]

    y0 = 1.2
    row_h = 0.75
    for i, (label, now, future) in enumerate(items):
        y = y0 + i * row_h
        if i % 2 == 0:
            add_rect(s, Inches(0.4), Inches(y), Inches(9.2),
                     Inches(row_h - 0.05), BG_DARKER)
        # Number circle
        circle = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.55),
                                     Inches(y + 0.15), Inches(0.4),
                                     Inches(0.4))
        circle.fill.solid()
        circle.fill.fore_color.rgb = ACCENT
        circle.line.fill.background()
        add_text(s, Inches(0.55), Inches(y + 0.18), Inches(0.4),
                 Inches(0.34), str(i + 1),
                 font=HEAD_FONT, size=14, bold=True, color=BG,
                 align=PP_ALIGN.CENTER)
        # Label
        add_text(s, Inches(1.1), Inches(y + 0.05), Inches(2.0),
                 Inches(row_h - 0.1), label,
                 font=HEAD_FONT, size=12, bold=True, color=TITLE)
        # Current
        add_text(s, Inches(3.1), Inches(y + 0.05), Inches(3.0),
                 Inches(row_h - 0.1), "Ներկա` " + now,
                 font=ARM_FONT, size=10, color=MUTED)
        # Future
        add_text(s, Inches(6.2), Inches(y + 0.05), Inches(3.4),
                 Inches(row_h - 0.1), "Հաջորդ` " + future,
                 font=ARM_FONT, size=10, color=ACCENT)


def make_conclusions(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    slide_title_bar(s, "Եզրակացություններ")

    items = [
        "Կառուցվել է 36-պայմանանոց վերարտադրելի ՄԴ մատրից (3 *T* × 3 pH × 4 [NaCl])",
        "Հակազուգահեռ «զամբյուղ» ծալվածքը (PDB 143D) պահպանվում է բոլոր 36 պայմաններում",
        "330 Կ-ում դիտվում է G–G Հուգստինային ցանցի 5%-անոց թուլացում` հալման սկզբնական մեխ.",
        "RMSF` G-տետրադ կորիզը (G2-G22) կոշտ է, TTA հանգույցներն (T5, T11, T17) ճկուն",
        "Որակական համահունչություն բակալավրի փորձին; քանակական լրիվ համեմ. պահ. REMD",
        "Մատուցված է ենթակառուցվածք` ապագա REMD/CpHMD-ի համար",
    ]
    add_bullet_list(s, Inches(0.6), Inches(1.4), Inches(8.8), Inches(3.7),
                    items, size=14)
    add_text(s, Inches(0.6), Inches(5.0), Inches(8.8), Inches(0.35),
             "Մագիստրոսի աշխատանքի կենտրոնական ներդրումը` ատոմ-ատոմ կարող է լրացնել, որտեղ ՈՒՄ/ՇԴ չեն հասնում",
             font=ARM_FONT, size=11, italic=True, color=ACCENT,
             align=PP_ALIGN.CENTER)


def make_thanks(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)
    # Decorative diagonal stripes
    for i in range(6):
        add_rect(s, Inches(7.5 + 0.3 * i), Inches(0.5),
                 Inches(0.04), Inches(4.5),
                 ACCENT_DIM if i % 2 == 0 else ACCENT)

    add_text(s, Inches(0.6), Inches(1.6), Inches(7), Inches(1.5),
             "Շնորհակալություն",
             font=HEAD_FONT, size=54, bold=True, color=TITLE)
    add_rect(s, Inches(0.6), Inches(2.85), Inches(2), Inches(0.05), ACCENT)
    add_text(s, Inches(0.6), Inches(3.0), Inches(7), Inches(0.5),
             "Ուշադրության համար",
             font=ARM_FONT, size=20, color=ACCENT)
    add_text(s, Inches(0.6), Inches(4.7), Inches(7), Inches(0.4),
             "Մարգարյան Վահագն Հարությունի • ԵՊՀ 2026",
             font=ARM_FONT, size=12, color=MUTED)


def make_qa(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_solid_bg(s, BG)

    add_text(s, Inches(0.6), Inches(1.5), Inches(8.8), Inches(1.2),
             "Հարցեր և պատասխաններ",
             font=HEAD_FONT, size=54, bold=True, color=TITLE,
             align=PP_ALIGN.CENTER)
    add_rect(s, Inches(4.5), Inches(2.7), Inches(1), Inches(0.05), ACCENT)
    add_text(s, Inches(0.6), Inches(3.0), Inches(8.8), Inches(0.5),
             "?",
             font=HEAD_FONT, size=72, bold=True, color=ACCENT,
             align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.6), Inches(4.4), Inches(8.8), Inches(0.4),
             "presentation_hy.pptx — 36-condition MD on PDB 143D",
             font=ARM_FONT, size=11, italic=True, color=MUTED,
             align=PP_ALIGN.CENTER)


# ============================ Main =========================================== #


def main() -> int:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # Slide 1: Title
    make_title_slide(prs)
    # Slide 2: Research goal
    make_research_goal(prs)
    # Slide 3: Telomere/G-quadruplex intro
    make_telomere_intro(prs)
    # Slide 4: Why MD
    make_why_md(prs)
    # Slide 5: Force field
    make_force_field(prs)
    # Slide 6: 36 condition matrix
    make_36_matrix(prs)
    # Slide 7: Pipeline
    make_pipeline(prs)
    # Slide 8: Analyses
    make_analyses(prs)
    # Slide 9: Headline results
    make_results_intro(prs)
    # Slide 10: Stability map
    make_figure_slide(
        prs, "Ջերմային կայունության քարտեզը",
        "analytics/final_results/figures/stability_map.png",
        "Նկ. 1. ⟨RMSD⟩, ⟨H-կապեր⟩, ⟨R_g⟩ ընդդեմ T-ի pH=7.0-ում; "
        "D-վահանակ` գրանդ-միջինը (pH × NaCl)։",
    )
    # Slide 11: Tetrad H-bonds
    make_figure_slide(
        prs, "G-քառյակին հատուկ Հուգստինային կապերը",
        "analytics/final_results/figures/tetrad_hbonds_vs_T.png",
        "Նկ. 2. G–G Հուգստինային կապերն ընդդեմ T-ի, յուր. pH-ի համար: "
        "Հորիզ. գիծ` 24 (3 տետրադ × 8): 330 Կ-ում նվազում 20.5 → 19.6 (~5%)։",
        sub_bullet=[
            "Հուգստինային ցանցն է G4-ի «սոսինձը»",
            "5% թուլացում 330 Կ-ում = ապակայ.\nսկզբնական ստորագ.",
            "Ընդհանուր RMSD-ն մնում է հարթ`",
            "ուղին տեղային է, ոչ թե սկելետի",
        ],
    )
    # Slide 12: RMSF
    make_figure_slide(
        prs, "Յուրաքանչյուր նուկլեոտիդի ճկունություն (RMSF)",
        "analytics/final_results/figures/rmsf_per_residue.png",
        "Նկ. 3. RMSF յուր. մնացորդի համար (միջ. pH × NaCl), 3 ջերմաստիճան: "
        "Կանաչ` G-տետրադ կորիզ; Նարնջ.` TTA հանգույց; Մանուշ.` 5′ A1/A.",
    )
    # Slide 13: Loop vs core
    make_figure_slide(
        prs, "Հանգույցները 2-3x ավելի ճկուն են քան G-կորիզը",
        "analytics/final_results/figures/loop_vs_core_rmsf.png",
        "Նկ. 4. RMSF-ի միջինը G-կորիզի (12 գուանին) ու հանգույց/5′ (10 մն.) "
        "խմբերի համար ընդդեմ T-ի։ Ճկունության հարաբեր. դիֆերենցիալը պահպանվում է:",
        sub_bullet=[
            "G-տետրադները բոլոր T-ում` ~0.09 նմ",
            "Հանգույցները` ~0.13 նմ (1.5x)",
            "Աճը T-ի հետ ~0.001 նմ/Կ (նորմ.)",
            "Կորիզի դիֆերենց. → տոպոլ. ապահով",
        ],
    )
    # Slide 14: Comparison with experiment
    make_compare_with_experiment(prs)
    # Slide 15: Limitations + next steps
    make_limitations(prs)
    # Slide 16: Conclusions
    make_conclusions(prs)
    # Slide 17: Thanks
    make_thanks(prs)
    # Slide 18: Q&A
    make_qa(prs)

    prs.save(str(OUT_PPTX))
    print("Saved", OUT_PPTX, f"({len(prs.slides)} slides)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
