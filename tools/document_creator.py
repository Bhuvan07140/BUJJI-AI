import re
from pathlib import Path
from datetime import datetime
from uuid import uuid4

from docx import Document
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pptx import Presentation
from pptx.util import Pt


OUTPUT_DIR = Path.home() / "Documents" / "BUJJI"


def output_path(title, extension):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    safe = re.sub(
        r"[^a-zA-Z0-9 _-]",
        "",
        str(title)
    ).strip()[:80]

    safe = safe or "BUJJI Document"

    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    unique = uuid4().hex[:6]

    return OUTPUT_DIR / (
        f"{safe}_{stamp}_{unique}.{extension}"
    )


def verify_output(path):

    if not path.is_file() or path.stat().st_size == 0:

        raise RuntimeError(
            "Document creation could not be verified."
        )

    return {
        "success": True,
        "filename": path.name,
        "path": str(path),
        "size_bytes": path.stat().st_size
    }


def create_word(title, sections):

    if not isinstance(sections, list) or not sections:

        raise ValueError("Document sections required.")

    document = Document()

    document.add_heading(title, 0)

    for section in sections[:30]:

        heading = section.get("heading", "")
        content = section.get("content", "")

        if heading:
            document.add_heading(str(heading), level=1)

        for paragraph in str(content).split("\n"):

            if paragraph.strip():
                document.add_paragraph(paragraph.strip())

    document.core_properties.author = "Ram"

    path = output_path(title, "docx")

    document.save(path)

    # Verify that the generated file can be reopened.
    Document(path)

    return verify_output(path)


def create_excel(title, headers, rows):

    if not isinstance(headers, list) or not headers:
        raise ValueError("Spreadsheet headers required.")

    if not isinstance(rows, list):
        raise ValueError("Invalid spreadsheet rows.")

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Data"

    def safe_cell(value):

        # Prevent unintended spreadsheet formulas.
        if isinstance(value, str) and value.startswith(
            ("=", "+", "-", "@")
        ):
            return "'" + value

        return value

    sheet.append([
        safe_cell(str(h)) for h in headers[:50]
    ])

    for row in rows[:1000]:

        if not isinstance(row, list):
            raise ValueError("Invalid row.")

        if len(row) != len(headers):
            raise ValueError("Row width mismatch.")

        sheet.append([
            safe_cell(value) for value in row[:50]
        ])

    for cell in sheet[1]:

        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            "solid",
            fgColor="243B53"
        )

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for column in sheet.columns:

        length = max(
            len(str(cell.value or ""))
            for cell in column
        )

        sheet.column_dimensions[
            column[0].column_letter
        ].width = min(max(length + 3, 12), 50)

    path = output_path(title, "xlsx")

    workbook.save(path)

    from openpyxl import load_workbook

    check = load_workbook(path, read_only=True)
    check.close()

    return verify_output(path)


def create_powerpoint(title, slides):

    if not isinstance(slides, list) or not slides:
        raise ValueError("Presentation slides required.")

    presentation = Presentation()

    cover = presentation.slides.add_slide(
        presentation.slide_layouts[0]
    )

    cover.shapes.title.text = title

    cover.placeholders[1].text = (
        "Prepared by Ram using BUJJI AI"
    )

    for item in slides[:20]:

        slide = presentation.slides.add_slide(
            presentation.slide_layouts[1]
        )

        slide.shapes.title.text = str(
            item.get("title", "Overview")
        )

        frame = slide.placeholders[1].text_frame
        frame.clear()
        frame.word_wrap = True

        bullets = item.get("bullets", [])

        for index, bullet in enumerate(bullets[:6]):

            paragraph = (
                frame.paragraphs[0]
                if index == 0
                else frame.add_paragraph()
            )

            paragraph.text = str(bullet)
            paragraph.font.size = Pt(20)

    path = output_path(title, "pptx")

    presentation.save(path)

    Presentation(path)

    return verify_output(path)
