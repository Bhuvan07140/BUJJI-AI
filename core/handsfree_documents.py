from core.research_document_engine import ResearchDocumentEngine
import re
import os
from pathlib import Path


class HandsFreeDocuments:

    def __init__(self, brain):

        self.brain = brain
        self.research_documents = ResearchDocumentEngine(brain)
        self.pending = None

    def handle(self, request):

        text = request.strip()
        normalized = text.casefold().rstrip(".!?")


        # CONTEXTUAL DOCUMENT REFERENCES

        if normalized in {
            "open it",
            "open that",
            "open that file",
            "open the pdf",
            "open the document"
        }:

            result = self.brain.generator.last_created

            if not result or not result.get("success"):
                return None

            path = Path(result["path"])

            if not path.is_file():
                return "Ram, the generated file is missing."

            print("[CONTEXT FILE]", path)

            os.startfile(str(path))

            return (
                "Ram, I've requested Windows to open "
                "your last generated document."
            )

        if normalized in {
            "open the document you created",
            "open the generated document",
            "open the presentation you created",
            "open the last created file"
        }:

            result = self.brain.generator.last_created

            if not result:
                return "No generated document is available."

            path = Path(result["path"])

            if not path.is_file():
                return "The generated file could not be located."

            os.startfile(str(path))

            return "I've requested Windows to open your document."

        if normalized in {
            "cancel document",
            "cancel document creation"
        }:

            self.pending = None

            return "Document creation cancelled."

        if self.pending:

            if normalized.startswith("about "):

                original = self.pending
                self.pending = None

                return self.handle(
                    original + " " + text
                )

            self.pending = None

        if not re.match(
            r"^(create|prepare|make|generate|build|write)\b",
            normalized
        ):

            return None

        formats = {
            "pdf": r"\bpdf\b",
            "powerpoint": r"\b(ppt|pptx|powerpoint|presentation)\b",
            "word": r"\b(word|docx)\b",
            "excel": r"\b(excel|xlsx|spreadsheet)\b"
        }

        # Identify format from the request before its topic.

        prefix = re.split(
            r"\b(?:about|on|for)\b",
            normalized,
            maxsplit=1
        )[0]

        matches = [
            name for name, pattern in formats.items()
            if re.search(pattern, prefix)
        ]

        if not matches:
            return None

        if len(matches) != 1:
            return "Which document format would you like?"

        output_format = matches[0]

        topic = re.search(
            r"\b(?:about|on|for)\s+(.+)",
            text,
            flags=re.IGNORECASE
        )

        if not topic:

            self.pending = text

            return (
                "What topic should I use? "
                "Say about, followed by your topic."
            )

        if re.search(
            r"\b(research|latest|online sources|citations)\b",
            normalized
        ):

            return self.research_documents.generate(
                topic.group(1),
                output_format
            )

        print("[DOCUMENT FORMAT]", output_format)
        print("[DOCUMENT TOPIC]", topic.group(1))

        self.brain.generator.last_created = None

        response = self.brain.generator.generate(
            text,
            output_format
        )

        print("Bujji:", response)

        result = self.brain.generator.last_created

        if not result or not result.get("success"):

            return (
                "Sorry Ram, document creation "
                "could not be verified."
            )

        path = Path(result["path"])

        expected = {
            "pdf": ".pdf",
            "word": ".docx",
            "excel": ".xlsx",
            "powerpoint": ".pptx"
        }

        if (
            not path.is_file()
            or path.stat().st_size == 0
            or path.suffix.lower() != expected[output_format]
        ):

            return "The generated file could not be verified."

        return (
            "Ram, your " + output_format
            + " document is ready. "
            "You can ask me to open it."
        )
