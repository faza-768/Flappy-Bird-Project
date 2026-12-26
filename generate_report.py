"""
generate_report.py
Generates the professional university project report:
    Flappy_Bird_Project_Report.pdf

Includes:
- Cover Page with university placeholders
- Table of Contents
- All required academic sections (Abstract, Introduction, Objectives, Tools,
  System Requirements, Software Architecture diagram, Game Flow diagram,
  Game Design, Implementation Details, All 12 Python Concepts, NumPy Usage,
  File Handling, Testing & Actual Results, Actual Game Screenshots,
  Conclusion, Future Scope, References)
- Running headers, footers, and page numbers
"""

from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PDF = BASE_DIR / "Flappy_Bird_Project_Report.pdf"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"

# Cohesive palette matching the game
NAVY = colors.HexColor("#162A4A")
SKY = colors.HexColor("#2E98F0")
SKY_SOFT = colors.HexColor("#EAF4FE")
GOLD = colors.HexColor("#E8AD1E")
GREEN = colors.HexColor("#3BA84C")
CORAL = colors.HexColor("#E05656")
SLATE = colors.HexColor("#455873")
LIGHT_GRAY = colors.HexColor("#F4F7FA")
BORDER_GRAY = colors.HexColor("#CFD9E6")


def _header_footer(canvas, doc) -> None:
    """Draw clean running header & footer with page numbers (skipped on cover)."""
    if doc.page == 1:
        return
    canvas.saveState()
    w, h = A4
    # Header line
    canvas.setStrokeColor(SKY)
    canvas.setLineWidth(1.2)
    canvas.line(1.8 * cm, h - 1.55 * cm, w - 1.8 * cm, h - 1.55 * cm)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.setFillColor(NAVY)
    canvas.drawString(1.8 * cm, h - 1.38 * cm, "FLAPPY BIRD – SKY ADVENTURE")
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(SLATE)
    canvas.drawRightString(w - 1.8 * cm, h - 1.38 * cm, "University Python Project Report")

    # Footer line
    canvas.setStrokeColor(BORDER_GRAY)
    canvas.setLineWidth(0.75)
    canvas.line(1.8 * cm, 1.45 * cm, w - 1.8 * cm, 1.45 * cm)
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(SLATE)
    canvas.drawString(1.8 * cm, 1.0 * cm, "Department of Computer Science  |  Python & Pygame")
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.setFillColor(NAVY)
    canvas.drawRightString(w - 1.8 * cm, 1.0 * cm, f"Page {doc.page}")
    canvas.restoreState()


def _arrow(d: Drawing, x1: float, y1: float, x2: float, y2: float, color=NAVY) -> None:
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.5))
    if abs(y2 - y1) > abs(x2 - x1):
        # vertical arrow
        s = -5 if y2 > y1 else 5
        d.add(Polygon([x2, y2, x2 - 4, y2 + s, x2 + 4, y2 + s], fillColor=color, strokeColor=color))
    else:
        s = -5 if x2 > x1 else 5
        d.add(Polygon([x2, y2, x2 + s, y2 - 4, x2 + s, y2 + 4], fillColor=color, strokeColor=color))


def _box(d: Drawing, x: float, y: float, w: float, h: float, title: str, sub: str = "", fill=SKY_SOFT, stroke=SKY) -> None:
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1.4))
    if sub:
        d.add(String(x + w / 2, y + h / 2 + 4, title, textAnchor="middle", fontName="Helvetica-Bold", fontSize=8.5, fillColor=NAVY))
        d.add(String(x + w / 2, y + h / 2 - 8, sub, textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=SLATE))
    else:
        d.add(String(x + w / 2, y + h / 2 - 3, title, textAnchor="middle", fontName="Helvetica-Bold", fontSize=8.5, fillColor=NAVY))


def build_architecture_diagram() -> Drawing:
    """Create a crisp vector Software Architecture diagram."""
    d = Drawing(470, 220)
    d.add(Rect(2, 2, 466, 216, rx=8, ry=8, fillColor=colors.HexColor("#F9FBFD"), strokeColor=BORDER_GRAY, strokeWidth=1))
    d.add(String(235, 200, "Modular Software Architecture", textAnchor="middle", fontName="Helvetica-Bold", fontSize=10.5, fillColor=NAVY))

    _box(d, 175, 152, 120, 34, "main.py", "Entry Point & CLI", fill=colors.HexColor("#FFF6D8"), stroke=GOLD)
    _box(d, 160, 96, 150, 36, "game.py", "State Machine & 60 FPS Loop", fill=colors.HexColor("#DCEEFF"), stroke=SKY)
    _arrow(d, 235, 152, 235, 132)

    # Bottom row subsystems
    _box(d, 14, 24, 82, 46, "bird.py", "Physics & Sprite", fill=colors.HexColor("#E8F8EC"), stroke=GREEN)
    _box(d, 104, 24, 82, 46, "pipes.py", "Obstacles & Stars", fill=colors.HexColor("#E8F8EC"), stroke=GREEN)
    _box(d, 194, 24, 82, 46, "background / ui", "Parallax & HUD", fill=colors.HexColor("#E8F8EC"), stroke=GREEN)
    _box(d, 284, 24, 82, 46, "score & stats", "Sets, Rec., NumPy", fill=colors.HexColor("#F3ECFF"), stroke=colors.HexColor("#7A5AF8"))
    _box(d, 374, 24, 82, 46, "storage / audio", "JSON & WAV I/O", fill=colors.HexColor("#FDECEC"), stroke=CORAL)

    for cx in (55, 145, 235, 325, 415):
        _arrow(d, 235, 96, cx, 70)

    d.add(String(235, 9, "Shared Configuration: settings.py (Constants, Palettes, Presets, Paths)", textAnchor="middle", fontName="Helvetica-Oblique", fontSize=7.5, fillColor=SLATE))
    return d


def build_game_flow_diagram() -> Drawing:
    """Create a crisp vector Game State Flow diagram."""
    d = Drawing(470, 150)
    d.add(Rect(2, 2, 466, 146, rx=8, ry=8, fillColor=colors.HexColor("#F9FBFD"), strokeColor=BORDER_GRAY, strokeWidth=1))
    d.add(String(235, 130, "Game State Flow Diagram", textAnchor="middle", fontName="Helvetica-Bold", fontSize=10.5, fillColor=NAVY))

    _box(d, 16, 62, 74, 38, "MENU", "Title & Bird", fill=colors.HexColor("#FFF6D8"), stroke=GOLD)
    _box(d, 114, 62, 74, 38, "READY", "Hover Prompt", fill=colors.HexColor("#DCEEFF"), stroke=SKY)
    _box(d, 212, 62, 78, 38, "PLAYING", "Active Flight", fill=colors.HexColor("#E8F8EC"), stroke=GREEN)
    _box(d, 314, 62, 62, 38, "DYING", "Hit & Fall", fill=colors.HexColor("#FDECEC"), stroke=CORAL)
    _box(d, 396, 62, 60, 38, "OVER", "Medal/Stats", fill=colors.HexColor("#FDECEC"), stroke=CORAL)

    _arrow(d, 90, 81, 114, 81)
    _arrow(d, 188, 81, 212, 81)
    _arrow(d, 290, 81, 314, 81)
    _arrow(d, 376, 81, 396, 81)

    _box(d, 16, 14, 92, 30, "INSTRUCTIONS", "", fill=SKY_SOFT, stroke=SKY)
    _box(d, 118, 14, 84, 30, "SETTINGS", "", fill=SKY_SOFT, stroke=SKY)
    _box(d, 212, 14, 78, 30, "PAUSED", "", fill=colors.HexColor("#FFF2DE"), stroke=GOLD)

    _arrow(d, 53, 62, 53, 44)
    _arrow(d, 74, 62, 144, 44)
    _arrow(d, 251, 62, 251, 44)

    d.add(String(368, 28, "Play Again -> READY   |   Main Menu -> MENU", textAnchor="middle", fontName="Helvetica-Oblique", fontSize=7.2, fillColor=SLATE))
    return d


def build_report(output_path: Path = OUTPUT_PDF) -> Path:
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=2.1 * cm,
        bottomMargin=1.9 * cm,
        title="Flappy Bird - Sky Adventure Project Report",
        author="University Python Project",
    )

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("TitleCustom", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=28, leading=34, textColor=WHITE_OR_NAVY(True), alignment=TA_CENTER)
    s_h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=15, leading=20, textColor=NAVY, spaceBefore=14, spaceAfter=6)
    s_h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=SKY, spaceBefore=10, spaceAfter=4)
    s_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.6, leading=14.2, textColor=colors.HexColor("#223044"), alignment=TA_JUSTIFY, spaceAfter=6)
    s_bullet = ParagraphStyle("Bullet", fontName="Helvetica", fontSize=9.4, leading=13.6, textColor=colors.HexColor("#223044"), leftIndent=14, bulletIndent=4, spaceAfter=3)
    s_caption = ParagraphStyle("Caption", fontName="Helvetica-Oblique", fontSize=8.5, leading=11, textColor=SLATE, alignment=TA_CENTER, spaceAfter=8)
    s_code = ParagraphStyle("Code", fontName="Courier", fontSize=7.8, leading=10.5, textColor=NAVY, backColor=LIGHT_GRAY, borderPadding=6, spaceAfter=8)

    story = []

    # ===================== COVER PAGE =====================
    cover_banner = Table(
        [
            [Paragraph("<font color='#FFFFFF' size='11'><b>UNIVERSITY PROGRAMMING PROJECT REPORT</b></font>", ParagraphStyle("cb", alignment=TA_CENTER))],
            [Spacer(1, 0.25 * cm)],
            [Paragraph("<font color='#FFE87C' size='27'><b>FLAPPY BIRD</b></font>", ParagraphStyle("ct", alignment=TA_CENTER, leading=32))],
            [Paragraph("<font color='#FFFFFF' size='16'><b>SKY ADVENTURE</b></font>", ParagraphStyle("cs", alignment=TA_CENTER, leading=20))],
            [Spacer(1, 0.2 * cm)],
            [Paragraph("<font color='#DCEEFF' size='10.5'>A Polished 2D Desktop Arcade Game Developed in Python, Pygame &amp; NumPy</font>", ParagraphStyle("cd", alignment=TA_CENTER, leading=14))],
        ],
        colWidths=[16.8 * cm],
    )
    cover_banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("TOPPADDING", (0, 0), (-1, 0), 22),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 22),
                ("LEFTPADDING", (0, 0), (-1, -1), 16),
                ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                ("BOX", (0, 0), (-1, -1), 2.5, GOLD),
            ]
        )
    )
    story.append(Spacer(1, 1.0 * cm))
    story.append(cover_banner)
    story.append(Spacer(1, 0.9 * cm))

    # Optional hero screenshot on cover page
    menu_shot = SCREENSHOTS_DIR / "01_main_menu.png"
    if menu_shot.exists():
        img = Image(str(menu_shot), width=13.2 * cm, height=8.8 * cm)
        img.hAlign = "CENTER"
        story.append(img)
        story.append(Paragraph("Figure 1: Actual Main Menu screenshot captured from the running Pygame application.", s_caption))

    story.append(Spacer(1, 0.7 * cm))

    meta_rows = [
        ["Student Name", "[Student Name Placeholder]"],
        ["Registration Number", "[Registration Number Placeholder]"],
        ["University Name", "[University Name Placeholder]"],
        ["Department", "[Department Name Placeholder]"],
        ["Course Name", "[Course Name / Code Placeholder]"],
        ["Submitted To", "[Instructor / Supervisor Name Placeholder]"],
        ["Submission Date", "December 2026"],
        ["Technology Stack", "Python 3.12  |  Pygame 2.6.1  |  NumPy"],
    ]
    meta_table = Table(meta_rows, colWidths=[5.6 * cm, 10.6 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), SKY_SOFT),
                ("BACKGROUND", (1, 0), (1, -1), colors.white),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
                ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#223044")),
                ("GRID", (0, 0), (-1, -1), 0.7, BORDER_GRAY),
                ("TOPPADDING", (0, 0), (-1, -1), 6.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    meta_table.hAlign = "CENTER"
    story.append(meta_table)
    story.append(PageBreak())

    # ===================== TABLE OF CONTENTS =====================
    story.append(Paragraph("Table of Contents", s_h1))
    toc_rows = [
        ["Section", "Title"],
        ["1", "Abstract"],
        ["2", "Introduction"],
        ["3", "Project Objectives"],
        ["4", "Tools, Technologies & System Requirements"],
        ["5", "Software Architecture & Game Flow"],
        ["6", "Game Design & User Interface"],
        ["7", "Implementation Details"],
        ["8", "University Python Syllabus Concepts (All 12 Topics)"],
        ["9", "NumPy Implementation"],
        ["10", "File Handling & Data Persistence"],
        ["11", "Testing Methodology & Actual Results"],
        ["12", "Actual Game Screenshots"],
        ["13", "Conclusion & Future Scope"],
        ["14", "References"],
    ]
    toc_table = Table(toc_rows, colWidths=[2.2 * cm, 14.4 * cm])
    toc_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("TOPPADDING", (0, 0), (-1, -1), 5.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
                ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ]
        )
    )
    story.append(toc_table)
    story.append(Spacer(1, 0.5 * cm))

    # ===================== 1. ABSTRACT =====================
    story.append(Paragraph("1. Abstract", s_h1))
    story.append(Paragraph(
        "<b>FLAPPY BIRD – SKY ADVENTURE</b> is a polished, modular 2D desktop arcade game developed exclusively in Python 3 using "
        "<b>Pygame</b> for real-time rendering, input, and audio playback, and <b>NumPy</b> for statistical score analysis and digital "
        "sound synthesis. The project elevates a classic side-scrolling arcade mechanic into a commercial-style student showcase featuring "
        "multi-layer parallax skies, four dynamic time-of-day themes, procedurally rendered cartoon sprites and obstacles, original "
        "synthesized audio, customizable bird skins, medals, achievements, and resilient JSON persistence. All twelve required university "
        "Python syllabus topics—including bounded recursion, sets, dictionaries, NumPy arrays, and atomic file handling—are integrated "
        "meaningfully across clean, readable modules backed by automated pytest verification.",
        s_body,
    ))

    # ===================== 2. INTRODUCTION =====================
    story.append(Paragraph("2. Introduction", s_h1))
    story.append(Paragraph(
        "Educational programming assignments often stop at bare-bones terminal scripts or single-file prototypes. This project bridges "
        "the gap between academic clarity and real-world software quality by demonstrating how fundamental Python concepts come together "
        "inside a responsive 60 FPS desktop game. Players guide a cheerful animated bird through scrolling obstacle pipes across an "
        "evolving sky landscape while collecting bonus golden stars, unlocking achievements, and tracking long-term statistical progress.",
        s_body,
    ))

    # ===================== 3. OBJECTIVES =====================
    story.append(Paragraph("3. Project Objectives", s_h1))
    for obj in [
        "Design and build a visually polished 900 × 600 desktop arcade game purely in Python 3.",
        "Implement responsive physics (gravity, flap impulse, pitch rotation, and forgiving circle-vs-rectangle collisions).",
        "Provide all six required screens: Main Menu, Gameplay (with Ready prompt), Pause, Game Over, Instructions, and Settings.",
        "Meaningfully demonstrate all 12 university Python syllabus topics without artificial workarounds.",
        "Integrate NumPy for real score-history analytics (mean, median, moving average, trend regression) and WAV audio synthesis.",
        "Ensure crash-free persistence with automatic creation and corruption recovery for JSON data files.",
        "Validate testable logic with automated unit and integration tests using pytest.",
    ]:
        story.append(Paragraph(obj, s_bullet, bulletText="•"))

    s_tbl = ParagraphStyle("TblCell", fontName="Helvetica", fontSize=8.4, leading=11.0, textColor=colors.HexColor("#223044"))
    s_tbl_hdr = ParagraphStyle("TblHdr", fontName="Helvetica-Bold", fontSize=8.6, leading=11.0, textColor=colors.white)
    s_tbl_ok = ParagraphStyle("TblOk", fontName="Helvetica-Bold", fontSize=8.2, leading=11.0, textColor=GREEN, alignment=TA_CENTER)

    def _wrap_table(rows, header_bg, col_widths, ok_col=None):
        wrapped = []
        for r_idx, row in enumerate(rows):
            new_row = []
            for c_idx, cell in enumerate(row):
                if r_idx == 0:
                    style = s_tbl_hdr
                elif ok_col is not None and c_idx == ok_col:
                    style = s_tbl_ok
                else:
                    style = s_tbl
                safe_text = str(cell).replace("&amp;", "&").replace("&", "&amp;")
                new_row.append(Paragraph(safe_text, style))
            wrapped.append(new_row)
        t = Table(wrapped, colWidths=col_widths, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), header_bg),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        return t

    # ===================== 4. TOOLS & REQUIREMENTS =====================
    story.append(Paragraph("4. Tools, Technologies & System Requirements", s_h1))
    tech_table = _wrap_table(
        [
            ["Component", "Choice", "Purpose"],
            ["Language", "Python 3.10+ (tested on 3.12)", "Primary and sole programming language"],
            ["Game Engine", "Pygame >= 2.6.0", "Window, rendering, input, sprites, audio"],
            ["Numerical Library", "NumPy >= 1.26.0", "Score statistics, regression &amp; WAV audio synthesis"],
            ["Standard Library", "json, pathlib, math, random, wave, datetime", "I/O, validation, timestamps, math"],
            ["Testing", "pytest >= 8.0.0", "Automated unit &amp; integration verification"],
            ["PDF Reporting", "ReportLab + Pillow", "Generating this formatted project report"],
        ],
        NAVY,
        [3.4 * cm, 6.2 * cm, 7.0 * cm],
    )
    story.append(tech_table)
    story.append(Spacer(1, 0.25 * cm))
    story.append(Paragraph(
        "<b>System Requirements:</b> Windows 10/11 (or Linux/macOS), dual-core CPU, 2 GB RAM, 50 MB free disk space, "
        "minimum 1024 × 768 display, optional audio output device.",
        s_body,
    ))

    # ===================== 5. ARCHITECTURE & FLOW =====================
    story.append(Paragraph("5. Software Architecture & Game Flow", s_h1))
    story.append(Paragraph(
        "The codebase follows a clean modular separation of responsibilities. Configuration lives in <i>settings.py</i>, persistent "
        "storage in <i>storage.py</i>, numerical analytics in <i>stats.py</i>, scoring and recursion in <i>score.py</i>, entities in "
        "<i>bird.py</i> and <i>pipes.py</i>, visuals in <i>background.py</i>, <i>effects.py</i>, and <i>ui.py</i>, audio in "
        "<i>audio.py</i> and <i>assets_generator.py</i>, and orchestration inside <i>game.py</i>.",
        s_body,
    ))
    story.append(build_architecture_diagram())
    story.append(Paragraph("Figure 2: Modular software architecture connecting entry point, controller, and subsystems.", s_caption))
    story.append(build_game_flow_diagram())
    story.append(Paragraph("Figure 3: Finite state machine governing all game screens and transitions.", s_caption))

    # ===================== 6. GAME DESIGN =====================
    story.append(Paragraph("6. Game Design & User Interface", s_h1))
    story.append(Paragraph(
        "To achieve a cohesive commercial arcade look without relying on fragile external assets, all visuals are crafted using layered "
        "Pygame primitives: smooth vertical sky gradients, twinkling starfields, rolling parallax mountains and tree-lined hills, "
        "textured soil and grass tiles, glossy cylindrical obstacle pipes with drop shadows, and a supersampled cartoon bird with "
        "blinking eyes, crest feathers, animated wings, and velocity-based tilt.",
        s_body,
    ))
    diff_table = Table(
        [
            ["Difficulty", "Gravity", "Jump Impulse", "Start Speed", "Start Gap", "Speed Step/Lvl", "Spawn Interval"],
            ["Easy", "1020 px/s²", "-375 px/s", "185 px/s", "182 px", "+9 px/s", "1.85 s"],
            ["Normal", "1180 px/s²", "-410 px/s", "225 px/s", "160 px", "+12 px/s", "1.58 s"],
            ["Hard", "1340 px/s²", "-438 px/s", "268 px/s", "142 px", "+15 px/s", "1.36 s"],
        ],
        colWidths=[2.2 * cm, 2.4 * cm, 2.5 * cm, 2.4 * cm, 2.2 * cm, 2.5 * cm, 2.4 * cm],
    )
    diff_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), SKY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SKY_SOFT]),
                ("FONTSIZE", (0, 0), (-1, -1), 8.6),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    story.append(diff_table)
    story.append(Spacer(1, 0.25 * cm))

    # ===================== 7. IMPLEMENTATION DETAILS =====================
    story.append(Paragraph("7. Implementation Details", s_h1))
    story.append(Paragraph(
        "The central loop in <i>game.py</i> uses a <b>capped variable delta-time (dt) loop</b> (<i>dt = min(MAX_DT, clock.tick(FPS) / 1000.0)</i> "
        "with <b>MAX_DT = 0.05 s</b>) so physics remain stable even if the OS pauses briefly. Pipe collisions use exact circle-vs-axis-aligned-rectangle "
        "distance checks (<i>circle_intersects_rect</i> in <i>pipes.py</i>) paired with a slightly forgiving bird hitbox (80% of drawn radius) for fair "
        "arcade feel. A short <i>READY</i> hover phase prevents instant deaths on frame 1, and a brief <i>DYING</i> tumble with "
        "white impact flash and camera shake polishes the transition into the Game Over card.",
        s_body,
    ))

    # ===================== 8. PYTHON CONCEPTS =====================
    story.append(Paragraph("8. University Python Syllabus Concepts (All 12 Topics)", s_h1))
    concept_rows = [
        ["#", "Topic", "Module(s)", "Meaningful Usage in Game"],
        ["1", "Variables & I/O", "settings.py, main.py, ui.py", "Constants, CLI startup messages, TextInputBox, Pygame I/O"],
        ["2", "Strings", "storage.py, score.py, game.py", "Player name sanitization, f-string HUD, ISO timestamps"],
        ["3", "Lists", "pipes.py, effects.py, background.py", "Active pipes, particles, clouds, score history, leaderboard"],
        ["4", "Tuples", "settings.py, bird.py, score.py", "Immutable RGB colors, window size, hitbox, medal tiers"],
        ["5", "Sets", "score.py, game.py, settings.py", "scored_pipe_ids prevents duplicate scoring; achievements diff/union"],
        ["6", "Dictionaries", "settings.py, storage.py, audio.py", "Difficulty presets, bird skins, JSON schemas, sound registry"],
        ["7", "Conditionals", "bird.py, pipes.py, game.py", "Collisions, state machine branching, JSON validation"],
        ["8", "Loops", "game.py, pipes.py, background.py", "Main 60 FPS while loop, event/entity/tile for loops"],
        ["9", "Functions", "All modules", "Modular helpers: lerp, collision check, outlined text, I/O"],
        ["10", "Recursion", "score.py", "calculate_level_recursive() & recursive_merge_sort()"],
        ["11", "NumPy", "stats.py, assets_generator.py", "Score analytics (mean/median/std/max/min/sum) & WAV synthesis"],
        ["12", "File Handling", "storage.py, audio.py", "Atomic JSON save/load, corruption recovery, asset I/O"],
    ]
    c_table = _wrap_table(concept_rows, NAVY, [0.9 * cm, 2.9 * cm, 4.8 * cm, 8.0 * cm])
    story.append(c_table)
    story.append(Paragraph(
        "Complete line-by-line explanations and viva talking points for every topic are provided in <i>docs/PYTHON_CONCEPTS.md</i>.",
        s_body,
    ))

    # ===================== 9. NUMPY USAGE =====================
    story.append(Paragraph("9. NumPy Implementation", s_h1))
    story.append(Paragraph(
        "NumPy is used in two simple, practical places. In <b>stats.py</b>, the player's score history is converted into a "
        "<i>np.array</i> to compute mean, median, standard deviation, min, max, percentile rank (<i>np.sum</i>), and an "
        "average-based trend label (showing <i>Warming Up</i> for fewer than 3 games, and otherwise comparing the earlier-half "
        "average against the later-half average without any empty slices). In <b>assets_generator.py</b>, NumPy waveform "
        "arrays (<i>np.linspace</i>, <i>np.sin</i>, <i>np.arcsin</i>, <i>np.cumsum</i>, <i>np.exp</i>, and <i>np.clip</i>) "
        "synthesize seven sound effects and an 8-second loopable sky marimba melody.",
        s_body,
    ))

    # ===================== 10. FILE HANDLING =====================
    story.append(Paragraph("10. File Handling & Data Persistence", s_h1))
    story.append(Paragraph(
        "Persistent data is stored cleanly in <b>data/highscore.json</b> (best score, best player, score history, sorted top-10 "
        "leaderboard, total games/pipes/stars, unlocked achievements, last played timestamp) and <b>data/settings.json</b> (sound, "
        "music, volume, difficulty, bird skin, particle toggle, player name). Writes use an atomic temp-file swap (write to "
        "<i>.tmp</i> then <i>replace</i>) to prevent partial writes, and missing or corrupted JSON files are caught safely and "
        "regenerated with validated defaults.",
        s_body,
    ))

    # ===================== 11. TESTING & RESULTS =====================
    story.append(Paragraph("11. Testing Methodology & Actual Results", s_h1))
    story.append(Paragraph(
        "Automated testing was performed with <b>pytest</b> covering scoring logic, duplicate-pipe prevention, bounded recursion, "
        "NumPy analytics, corrupted JSON recovery, bird gravity/ground collisions, pipe spawning/stars/difficulty scaling, missing "
        "audio fallback, and full headless rendering of every game screen. Detailed logs are recorded in <i>docs/TESTING_REPORT.md</i>.",
        s_body,
    ))
    test_summary = _wrap_table(
        [
            ["Test Suite", "Test Cases Covered", "Status"],
            ["tests/test_score.py", "8 tests: recursion, merge sort, medals, sets, persistence, corrupt JSON, settings, NumPy", "PASSED (8/8)"],
            ["tests/test_game_logic.py", "13 tests: physics, collisions, pipes/stars, audio fallback, states, plus all 5 bug regression tests", "PASSED (13/13)"],
            ["Asset Generation", "7 .wav SFX + sky_theme.wav + app_icon.png verified present", "PASSED"],
            ["Screenshot Capture", "7 genuine PNG screens rendered from FlappyBirdGame engine", "PASSED (7/7)"],
        ],
        NAVY,
        [4.2 * cm, 9.6 * cm, 2.8 * cm],
        ok_col=2,
    )
    story.append(test_summary)

    # ===================== 12. ACTUAL SCREENSHOTS =====================
    story.append(PageBreak())
    story.append(Paragraph("12. Actual Game Screenshots", s_h1))
    story.append(Paragraph(
        "All screenshots below were captured directly from the running <b>FlappyBirdGame</b> Pygame engine using "
        "<i>capture_screenshots.py</i> (no mockups or external images).",
        s_body,
    ))

    shot_pairs = [
        ("02_gameplay.png", "Active Gameplay (Morning Breeze sky, pipes, golden star, live HUD)",
         "03_gameplay_sunset.png", "Active Gameplay (Golden Horizon level theme transition)"),
        ("04_pause_menu.png", "Pause Menu overlay with live stats & quick navigation",
         "05_game_over.png", "Game Over card with Medal, New Best & NumPy analytics"),
        ("06_settings.png", "Settings screen with toggles, volume slider & live bird preview",
         "07_instructions.png", "Instructions (How to Play) screen with controls & medals"),
    ]
    for f1, c1, f2, c2 in shot_pairs:
        p1 = SCREENSHOTS_DIR / f1
        p2 = SCREENSHOTS_DIR / f2
        row_imgs = []
        row_caps = []
        for path, cap in ((p1, c1), (p2, c2)):
            if path.exists():
                im = Image(str(path), width=8.0 * cm, height=5.33 * cm)
                row_imgs.append(im)
            else:
                row_imgs.append(Paragraph(f"<i>[Pending: {path.name}]</i>", s_caption))
            row_caps.append(Paragraph(cap, s_caption))
        grid = Table([row_imgs, row_caps], colWidths=[8.4 * cm, 8.4 * cm])
        grid.setStyle(
            TableStyle(
                [
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]
            )
        )
        story.append(KeepTogether([grid, Spacer(1, 0.25 * cm)]))

    # ===================== 13. CONCLUSION & FUTURE SCOPE =====================
    story.append(Paragraph("13. Conclusion & Future Scope", s_h1))
    story.append(Paragraph(
        "<b>FLAPPY BIRD – SKY ADVENTURE</b> successfully meets every functional, visual, and academic requirement. It delivers "
        "smooth, engaging arcade gameplay wrapped in a polished cartoon presentation while keeping its source code readable, "
        "modular, well-tested, and straightforward to present during a university viva.",
        s_body,
    ))
    story.append(Paragraph("Future Improvements:", s_h2))
    for item in [
        "Interactive in-game Top-10 Leaderboard screen displaying the recursively sorted rankings.",
        "Additional power-ups such as temporary shield bubbles and slow-motion breezes.",
        "Day-to-night weather effects (gentle rain streaks or drifting fireflies during Starlight Dusk).",
        "Gamepad / controller support and optional online leaderboard synchronization.",
        "Packaging as a standalone signed Windows installer.",
    ]:
        story.append(Paragraph(item, s_bullet, bulletText="•"))

    # ===================== 14. REFERENCES =====================
    story.append(Paragraph("14. References", s_h1))
    for ref in [
        "Python Software Foundation. Python 3.12 Documentation. https://docs.python.org/3/",
        "Pygame Community. Pygame 2.6 Documentation. https://www.pygame.org/docs/",
        "NumPy Developers. NumPy Reference Manual. https://numpy.org/doc/",
        "pytest Development Team. pytest Documentation. https://docs.pytest.org/",
        "ReportLab Inc. ReportLab PDF Library User Guide. https://docs.reportlab.com/",
    ]:
        story.append(Paragraph(ref, s_bullet, bulletText="•"))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return output_path


def WHITE_OR_NAVY(navy: bool):
    return NAVY if navy else colors.white


if __name__ == "__main__":
    out = build_report()
    print(f"Generated project report PDF: {out}")
