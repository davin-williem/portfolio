"""
Render handbook.md into a real, multi-page PDF.

The chatbot must work on an actual PDF (extracted with PyMuPDF, like the
original local RAG app), so the demo document is generated rather than
hand-written as JSON. `---pagebreak---` lines become page breaks, so the page
numbers the bot cites match what a reader sees in the PDF viewer.

Usage:  uv run make_handbook.py
"""

import re
import shutil
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer

HERE = Path(__file__).parent
SRC = HERE / "handbook.md"
PDF_NAME = "harbor-patient-handbook.pdf"
OUTPUTS = [
    HERE.parent / "public" / PDF_NAME,                    # rag-demo serves it
    HERE.parent.parent / "clinic" / "public" / PDF_NAME,  # clinic site links to it
]

TEAL = colors.HexColor("#0f5257")

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Title"], textColor=TEAL, fontSize=22, leading=28, alignment=TA_LEFT)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], textColor=TEAL, fontSize=16, leading=20, spaceBefore=4, spaceAfter=8)
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10.5, leading=15, spaceAfter=7)


def inline(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.grey)
    canvas.drawString(inch, 0.6 * inch, "Harbor Family Clinic - Patient Handbook (fictional demo document)")
    canvas.drawRightString(LETTER[0] - inch, 0.6 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_story(md: str) -> list:
    story: list = []
    bullets: list[str] = []
    numbered = False

    def flush_list():
        nonlocal bullets
        if bullets:
            story.append(
                ListFlowable(
                    [ListItem(Paragraph(inline(b), BODY), leftIndent=12) for b in bullets],
                    bulletType="1" if numbered else "bullet",
                    start="1" if numbered else None,
                    leftIndent=14,
                )
            )
            story.append(Spacer(1, 6))
            bullets = []

    for raw in md.splitlines():
        line = raw.strip()
        list_match = re.match(r"^(- |\d+\. )(.*)", line)
        if list_match:
            numbered = list_match.group(1)[0].isdigit()
            bullets.append(list_match.group(2))
            continue
        flush_list()
        if not line:
            continue
        if line == "---pagebreak---":
            story.append(PageBreak())
        elif line.startswith("# "):
            story.append(Paragraph(inline(line[2:]), H1))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), H2))
        else:
            story.append(Paragraph(inline(line), BODY))
    flush_list()
    return story


def main():
    out = OUTPUTS[0]
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out), pagesize=LETTER, leftMargin=inch, rightMargin=inch,
        topMargin=inch, bottomMargin=inch,
        title="Harbor Family Clinic - Patient Handbook", author="Harbor Family Clinic (fictional)",
    )
    doc.build(build_story(SRC.read_text(encoding="utf-8")), onFirstPage=footer, onLaterPages=footer)
    for extra in OUTPUTS[1:]:
        extra.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out, extra)
    print(f"Wrote {out} (+{len(OUTPUTS) - 1} copy)")


if __name__ == "__main__":
    main()
