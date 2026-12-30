import re
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from xml.sax.saxutils import escape

import pymupdf

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors


def create_pdf(title, sections):

    path = None

    try:

        if not title.strip() or not sections:
            raise ValueError("Document content missing.")

        folder = (
            Path(__file__).resolve().parents[1]
            / "generated_documents"
        )

        folder.mkdir(parents=True, exist_ok=True)

        safe_title = re.sub(
            r"[^a-zA-Z0-9_-]+",
            "_",
            title
        ).strip("_")[:80] or "Report"

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            safe_title + "_" + timestamp
            + "_" + uuid4().hex[:8] + ".pdf"
        )

        path = folder / filename

        styles = getSampleStyleSheet()

        styles["Title"].textColor = colors.HexColor(
            "#17365D"
        )

        styles["Heading2"].textColor = colors.HexColor(
            "#245B78"
        )

        styles["BodyText"].fontSize = 11
        styles["BodyText"].leading = 16

        document = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=50,
            bottomMargin=50,
            title=title,
            author="BUJJI AI"
        )

        story = [
            Paragraph(
                escape(title),
                styles["Title"]
            ),
            Spacer(1, 12),
            Paragraph(
                "Prepared by BUJJI AI | Developed by Ram",
                styles["Normal"]
            ),
            Spacer(1, 22)
        ]

        for section in sections:

            heading = str(
                section.get("heading", "")
            ).strip()

            content = str(
                section.get("content", "")
            ).strip()

            if heading:

                story.append(
                    Paragraph(
                        escape(heading),
                        styles["Heading2"]
                    )
                )

            for paragraph in content.splitlines():

                if paragraph.strip():

                    story.append(
                        Paragraph(
                            escape(paragraph),
                            styles["BodyText"]
                        )
                    )

                    story.append(Spacer(1, 7))

            story.append(Spacer(1, 12))

        def footer(canvas, doc):

            canvas.saveState()

            canvas.setFont("Helvetica", 9)

            canvas.setFillColor(colors.grey)

            canvas.drawString(
                45, 25, "BUJJI AI"
            )

            canvas.drawRightString(
                A4[0] - 45,
                25,
                f"Page {doc.page}"
            )

            canvas.restoreState()

        document.build(
            story,
            onFirstPage=footer,
            onLaterPages=footer
        )

        with pymupdf.open(str(path)) as pdf:

            pages = len(pdf)

            text = "".join(
                page.get_text() for page in pdf
            )

            if pages < 1 or not text.strip():
                raise ValueError("PDF verification failed.")

        return {
            "success": True,
            "filename": filename,
            "path": str(path),
            "size_bytes": path.stat().st_size,
            "pages": pages
        }

    except Exception as error:

        if path and path.exists():
            path.unlink()

        return {
            "success": False,
            "error": str(error)
        }
