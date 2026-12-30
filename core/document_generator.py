from tools.pdf_creator import create_pdf
import json

from tools.document_creator import (
    create_word,
    create_excel,
    create_powerpoint
)


CREATION_SCHEMA = {
    "type": "object",
    "properties": {
        "format": {
            "type": "string",
            "enum": ["word", "excel", "powerpoint", "pdf"]
        },
        "title": {"type": "string"},
        "sections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "heading": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["heading", "content"]
            }
        },
        "headers": {
            "type": "array",
            "items": {"type": "string"}
        },
        "rows": {
            "type": "array",
            "items": {
                "type": "array",
                "items": {
                    "type": [
                        "string", "number",
                        "boolean", "null"
                    ]
                }
            }
        },
        "slides": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "bullets": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": ["title", "bullets"]
            }
        }
    },
    "required": [
        "format", "title", "sections",
        "headers", "rows", "slides"
    ]
}


class DocumentGenerator:

    def __init__(self, brain):
        self.brain = brain
        self.last_created = None

    def generate(self, request, output_format):

        if output_format not in {
            "word", "excel", "powerpoint", "pdf"
        }:
            return "Please specify Word, Excel, PowerPoint or PDF."

        instructions = """
You are Bujji, a document creation assistant
developed by Ram.

Generate useful document content matching
the user's request.

Use the requested output format.

For Word and PDF:
Generate a title and meaningful sections.

For Excel:
Generate column headers and consistent rows.
Every row must match the number of headers.

For PowerPoint:
Generate a title and concise content slides.
The creation engine adds a separate cover slide.
Use short bullet points.

Leave fields for unused formats empty.

Do not invent research findings, citations,
experimental results or personal information.

Clearly label illustrative data.
Never claim a file has already been created.
Return valid structured JSON only.
"""

        messages = [
            {
                "role": "system",
                "content": instructions
            },
            {
                "role": "user",
                "content": json.dumps({
                    "request": request,
                    "required_format": output_format
                })
            }
        ]

        try:

            print("[CREATION] Preparing document content.")

            raw = self.brain.chat(
                messages,
                CREATION_SCHEMA,
                max_tokens=1800
            )

            data = json.loads(raw)

            if data.get("format") != output_format:
                raise ValueError(
                    "Generated format does not match request."
                )

            title = data.get("title", "").strip()

            if not title:
                raise ValueError("Document title missing.")

            print("[CREATION] Generating actual file.")

            if output_format == "word":

                result = create_word(
                    title,
                    data["sections"]
                )

            elif output_format == "pdf":

                result = create_pdf(
                    title,
                    data["sections"]
                )

            elif output_format == "excel":

                result = create_excel(
                    title,
                    data["headers"],
                    data["rows"]
                )

            else:

                result = create_powerpoint(
                    title,
                    data["slides"]
                )

            if not result.get("success"):

                return "Document creation could not be verified."

            self.last_created = result

            print("[VERIFICATION] File created successfully.")

            return (
                "I've created your "
                + output_format
                + " document.\n\n"
                + "Filename: "
                + result["filename"]
                + "\nSaved at: "
                + result["path"]
                + "\nFile size: "
                + str(result["size_bytes"])
                + " bytes"
            )

        except Exception as error:

            return (
                "I couldn't create the document: "
                + str(error)
            )
