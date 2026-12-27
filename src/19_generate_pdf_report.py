from pathlib import Path
import re
import html

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "Zippto_Night_Owl_Analysis_Report.md"
OUTPUT = ROOT / "reports" / "Zippto_Night_Owl_Analysis_Report.pdf"

if not SOURCE.exists():
    raise FileNotFoundError(f"Markdown report not found: {SOURCE}")


def repair_text(text):
    """Repair common UTF-8 text that was decoded using the wrong encoding."""

    # Repair known corrupted superscript sequence first.
    text = text.replace("â»âµâ´", "^-54")

    # Repeatedly reverse common Windows-1252 mojibake.
    for _ in range(3):
        try:
            repaired = text.encode("cp1252").decode("utf-8")
            if repaired == text:
                break
            text = repaired
        except (UnicodeEncodeError, UnicodeDecodeError):
            break

    replacements = {
        "₹": "INR ",
        "â‚¹": "INR ",
        "Ã—": "x",
        "×": "x",
        "âˆ’": "-",
        "−": "-",
        "–": "-",
        "—": "-",
        "⁻⁵⁴": "^-54",
        "⁻": "-",
        "•": "-",
        "\u00a0": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Ensure no common currency mojibake survives.
    text = text.replace("â‚¹", "INR ")
    text = text.replace("â€”", "-")
    text = text.replace("â€“", "-")

    return text


def inline_markup(value):
    """Convert a small safe subset of Markdown inline formatting to ReportLab markup."""
    value = repair_text(value.strip())
    value = html.escape(value, quote=False)

    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`(.+?)`", r'<font name="Courier">\1</font>', value)
    value = re.sub(r"\*(.+?)\*", r"<i>\1</i>", value)

    return value


styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=21,
    leading=26,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=16,
))

styles.add(ParagraphStyle(
    name="HeadingOneCustom",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=16,
    leading=20,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=13,
    spaceAfter=8,
    keepWithNext=True,
))

styles.add(ParagraphStyle(
    name="HeadingTwoCustom",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=12,
    leading=15,
    textColor=colors.HexColor("#24527A"),
    spaceBefore=10,
    spaceAfter=5,
    keepWithNext=True,
))

styles.add(ParagraphStyle(
    name="HeadingThreeCustom",
    parent=styles["Heading3"],
    fontName="Helvetica-Bold",
    fontSize=10,
    leading=13,
    textColor=colors.HexColor("#333333"),
    spaceBefore=8,
    spaceAfter=4,
    keepWithNext=True,
))

styles.add(ParagraphStyle(
    name="BodyCustom",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8.8,
    leading=12.2,
    spaceAfter=6,
    splitLongWords=1,
))

styles.add(ParagraphStyle(
    name="BulletCustom",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8.6,
    leading=11.5,
    leftIndent=13,
    firstLineIndent=-8,
    spaceAfter=3,
))

styles.add(ParagraphStyle(
    name="TableHeaderCustom",
    fontName="Helvetica-Bold",
    fontSize=7.4,
    leading=9.2,
    textColor=colors.white,
    alignment=0,
))

styles.add(ParagraphStyle(
    name="TableCellCustom",
    fontName="Helvetica",
    fontSize=7.2,
    leading=9.1,
    alignment=0,
    splitLongWords=1,
))

styles.add(ParagraphStyle(
    name="TableCellCenterCustom",
    fontName="Helvetica",
    fontSize=7.2,
    leading=9.1,
    alignment=TA_CENTER,
    splitLongWords=1,
))


def parse_table_row(line):
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return None

    return [cell.strip() for cell in line[1:-1].split("|")]


def is_separator_row(cells):
    if not cells:
        return False

    return all(
        re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) is not None
        for cell in cells
    )


def build_markdown_table(lines, available_width):
    rows = []

    for line in lines:
        cells = parse_table_row(line)
        if cells is None or is_separator_row(cells):
            continue
        rows.append(cells)

    if not rows:
        return None

    column_count = max(len(row) for row in rows)

    # Pad uneven rows so every row has the same number of cells.
    normalized_rows = []
    for row in rows:
        row = row + [""] * (column_count - len(row))
        normalized_rows.append(row)

    if column_count == 2:
        weights = [0.30, 0.70]
    elif column_count == 3:
        weights = [0.27, 0.43, 0.30]
    elif column_count == 4:
        weights = [0.24, 0.26, 0.25, 0.25]
    else:
        weights = [1 / column_count] * column_count

    widths = [available_width * weight for weight in weights]

    table_data = []

    for row_index, row in enumerate(normalized_rows):
        formatted_row = []

        for cell in row:
            style = (
                styles["TableHeaderCustom"]
                if row_index == 0
                else styles["TableCellCustom"]
            )
            formatted_row.append(Paragraph(inline_markup(cell), style))

        table_data.append(formatted_row)

    table = Table(
        table_data,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT",
        splitByRow=1,
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C8D2DC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9"),
        ]),
    ]))

    return table


def add_page_number(canvas, document):
    canvas.saveState()
    page_width, _ = A4

    canvas.setStrokeColor(colors.HexColor("#D5DDE5"))
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 15 * mm, page_width - 18 * mm, 15 * mm)

    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(18 * mm, 10 * mm, "ZIPPTO NIGHT OWL | ANALYSIS REPORT")
    canvas.drawRightString(
        page_width - 18 * mm,
        10 * mm,
        f"Page {document.page}",
    )
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=18 * mm,
    bottomMargin=22 * mm,
    title="Zippto Night Owl - Analysis Report",
    author="Zippto Night Owl Analytics Project",
)

available_width = A4[0] - 36 * mm
story = []

raw_lines = SOURCE.read_text(encoding="utf-8-sig").splitlines()
lines = [repair_text(line) for line in raw_lines]

paragraph_buffer = []


def flush_paragraph():
    if not paragraph_buffer:
        return

    content = " ".join(part.strip() for part in paragraph_buffer)
    content = inline_markup(content)

    if content:
        story.append(Paragraph(content, styles["BodyCustom"]))
        story.append(Spacer(1, 2))

    paragraph_buffer.clear()


i = 0

while i < len(lines):
    line = lines[i].strip()

    if not line:
        flush_paragraph()
        i += 1
        continue

    # Markdown table.
    if line.startswith("|") and line.endswith("|"):
        flush_paragraph()

        table_lines = []
        while i < len(lines):
            candidate = lines[i].strip()
            if candidate.startswith("|") and candidate.endswith("|"):
                table_lines.append(candidate)
                i += 1
            else:
                break

        table = build_markdown_table(table_lines, available_width)
        if table:
            story.append(Spacer(1, 4))
            story.append(table)
            story.append(Spacer(1, 9))
        continue

    # Horizontal divider.
    if line == "---":
        flush_paragraph()
        story.append(Spacer(1, 5))
        i += 1
        continue

    # Headings.
    if line.startswith("#"):
        flush_paragraph()

        level = len(line) - len(line.lstrip("#"))
        heading_text = line[level:].strip()
        heading_text = inline_markup(heading_text)

        if level == 1:
            story.append(Paragraph(heading_text, styles["ReportTitle"]))
        elif level == 2:
            story.append(Paragraph(heading_text, styles["HeadingOneCustom"]))
        elif level == 3:
            story.append(Paragraph(heading_text, styles["HeadingTwoCustom"]))
        else:
            story.append(Paragraph(heading_text, styles["HeadingThreeCustom"]))

        i += 1
        continue

    # Bullet list.
    if line.startswith("- ") or line.startswith("* "):
        flush_paragraph()
        bullet_text = inline_markup(line[2:])
        story.append(Paragraph("- " + bullet_text, styles["BulletCustom"]))
        i += 1
        continue

    # Numbered list.
    if re.match(r"^\d+\.\s+", line):
        flush_paragraph()
        numbered_text = inline_markup(line)
        story.append(Paragraph(numbered_text, styles["BulletCustom"]))
        i += 1
        continue

    paragraph_buffer.append(line)
    i += 1

flush_paragraph()

doc.build(
    story,
    onFirstPage=add_page_number,
    onLaterPages=add_page_number,
)

print("\n========== PDF REPORT GENERATED ==========")
print(f"Source: {SOURCE}")
print(f"Output: {OUTPUT}")
print(f"Size: {OUTPUT.stat().st_size:,} bytes")
