#!/usr/bin/env python3
"""Shared ReportLab styles for interview revision PDFs."""

from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph, Preformatted, Table, TableStyle, HRFlowable, Spacer,
)

PAGE_W, PAGE_H = A4
MARGIN = 0.65 * inch

NAVY = HexColor("#0F2744")
TEAL = HexColor("#1F6F8B")
ACCENT = HexColor("#E8F1F5")
CODE_BG = HexColor("#F4F7FA")
ROW_ALT = HexColor("#F7FAFC")
BORDER = HexColor("#D0D7DE")
MUTED = HexColor("#4A5568")
SOFT_RED = HexColor("#9B2C2C")


def make_styles():
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "cover_title", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=24, leading=30, textColor=NAVY, alignment=TA_CENTER, spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, leading=15, textColor=TEAL, alignment=TA_CENTER, spaceAfter=5,
        ),
        "cover_body": ParagraphStyle(
            "cover_body", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, leading=13, textColor=MUTED, alignment=TA_CENTER, spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=13.5, leading=17, textColor=NAVY, spaceBefore=11, spaceAfter=7,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=11, leading=14, textColor=TEAL, spaceBefore=8, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.2, leading=12.5, textColor=black, alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "intuition": ParagraphStyle(
            "intuition", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.1, leading=12.3, textColor=SOFT_RED, backColor=HexColor("#FFF7F7"),
            borderPadding=5, spaceBefore=3, spaceAfter=6,
        ),
        "recite": ParagraphStyle(
            "recite", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.1, leading=12.3, textColor=NAVY, backColor=ACCENT,
            borderPadding=5, spaceBefore=3, spaceAfter=6,
        ),
        "code": ParagraphStyle(
            "code", parent=base["Code"], fontName="Courier",
            fontSize=7.3, leading=9.4, textColor=HexColor("#1A202C"), backColor=CODE_BG,
            leftIndent=3, rightIndent=3, spaceBefore=2, spaceAfter=5,
        ),
        "diagram": ParagraphStyle(
            "diagram", parent=base["Code"], fontName="Courier",
            fontSize=6.9, leading=9.0, textColor=NAVY, backColor=ACCENT,
            leftIndent=3, rightIndent=3, spaceBefore=2, spaceAfter=5,
        ),
        "toc": ParagraphStyle(
            "toc", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, leading=15, textColor=NAVY, leftIndent=6, spaceAfter=1,
        ),
        "table_cell": ParagraphStyle(
            "table_cell", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.8, leading=10.5, textColor=black,
        ),
        "table_header": ParagraphStyle(
            "table_header", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.0, leading=10.5, textColor=white,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.8, leading=11.5, textColor=TEAL, spaceBefore=5, spaceAfter=2,
        ),
    }


def P(text, style):
    return Paragraph(text, style)


def code_block(text, styles):
    return Preformatted(text.rstrip() + "\n", styles["code"])


def diagram_block(text, styles):
    return Preformatted(text.rstrip() + "\n", styles["diagram"])


def intuition(text, styles):
    return P(f"<b>Intuition:</b> {text}", styles["intuition"])


def recite(text, styles):
    return P(f"<b>Recite:</b> {text}", styles["recite"])


def make_table(headers, rows, styles, col_widths=None):
    data = [[Paragraph(h, styles["table_header"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), styles["table_cell"]) for c in row])
    table = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    table.setStyle(TableStyle(cmds))
    return table


def cover(story, styles, title_html, subtitle, topics_line, blurb):
    story.append(Spacer(1, 1.0 * inch))
    story.append(P(title_html, styles["cover_title"]))
    story.append(Spacer(1, 0.1 * inch))
    story.append(HRFlowable(width="80%", thickness=2, color=TEAL, spaceBefore=4, spaceAfter=10, hAlign="CENTER"))
    story.append(P(subtitle, styles["cover_sub"]))
    story.append(P(topics_line, styles["cover_sub"]))
    story.append(Spacer(1, 0.18 * inch))
    story.append(P(blurb, styles["cover_body"]))


def make_header_footer(title_left, footer_center):
    def add_header_footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(TEAL)
        canvas.setLineWidth(0.55)
        canvas.line(MARGIN, PAGE_H - 0.42 * inch, PAGE_W - MARGIN, PAGE_H - 0.42 * inch)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN, PAGE_H - 0.35 * inch, title_left)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 0.35 * inch, f"Page {doc.page}")
        canvas.line(MARGIN, 0.42 * inch, PAGE_W - MARGIN, 0.42 * inch)
        canvas.drawCentredString(PAGE_W / 2, 0.28 * inch, footer_center)
        canvas.restoreState()
    return add_header_footer
