import re
import time
from pathlib import Path
from urllib.parse import urlparse

from tools.pdf_creator import create_pdf

from tools.document_creator import (
    create_word,
    create_excel,
    create_powerpoint
)


class ResearchDocumentEngine:

    def __init__(self, brain):

        self.brain = brain

    def validate_sources(self, sources):

        valid = []

        for source in sources:

            url = source.get("url", "")
            parsed = urlparse(url)

            if parsed.scheme not in {"http", "https"}:
                continue

            if not parsed.netloc:
                continue

            if not source.get("title"):
                continue

            if not source.get("notes"):
                continue

            if type(source.get("id")) is not int:
                continue

            valid.append(source)

        return valid

    def validate_citations(self, answer, sources):

        allowed = {
            source["id"]
            for source in sources
        }

        cited = {
            int(number)
            for number in re.findall(
                r"\[(\d+)\]",
                answer
            )
        }

        print("[ALLOWED CITATIONS]", sorted(allowed))
        print("[GENERATED CITATIONS]", sorted(cited))
        print("[INVALID CITATIONS]", sorted(cited - allowed))

        if not cited:
            print("[CITATION ERROR] No numbered citations found.")

        return bool(cited) and cited.issubset(allowed)

    def generate(self, topic, output_format):

        started = time.perf_counter()

        self.brain.generator.last_created = None

        try:

            print("[RESEARCH DOCUMENT] Topic:", topic)

            print("[FORMAT]", output_format)

            engine = self.brain.research_engine

            research = engine.research(
                "Research the following topic using reliable "
                "online evidence and academic literature: "
                + topic
            )

            print(research)

            sources = self.validate_sources(
                engine.last_sources
            )

            answer = engine.last_answer.strip()

            if not sources or not answer:

                return (
                    "Ram, I could not retrieve enough "
                    "research evidence to create a report."
                )

            if not self.validate_citations(answer, sources):

                return (
                    "Research citation validation failed. "
                    "No document was created."
                )

            print("[VALIDATION] Source IDs checked.")

            title = topic.strip().rstrip(".!?")

            title = title[:120]

            limitation = (
                f"This report uses {len(sources)} retrieved "
                "sources. Evidence may consist of abstracts, "
                "preprints or partial webpage excerpts. "
                "Full-text review and independent factual "
                "verification are not guaranteed."
            )

            if len(sources) == 1:

                limitation += (
                    " Only one usable source was available."
                )

            sections = [
                {
                    "heading": "Research Findings",
                    "content": answer
                },
                {
                    "heading": "Evidence and Limitations",
                    "content": limitation
                }
            ]

            for source in sources:

                sections.append({
                    "heading": (
                        f"Source [{source['id']}]"
                    ),
                    "content": (
                        source["title"]
                        + "\nEvidence type: "
                        + source["provider"]
                        + "\n"
                        + source["notes"]
                        + "\n"
                        + source["url"]
                    )
                })

            print("[CREATION] Building research document.")

            if output_format == "pdf":

                result = create_pdf(title, sections)

            elif output_format == "word":

                result = create_word(title, sections)

            elif output_format == "excel":

                headers = [
                    "Source ID",
                    "Title",
                    "Evidence Type",
                    "Evidence Notes",
                    "Source URL"
                ]

                rows = [
                    [
                        source["id"],
                        source["title"],
                        source["provider"],
                        source["notes"],
                        source["url"]
                    ]
                    for source in sources
                ]

                result = create_excel(
                    title,
                    headers,
                    rows
                )

            elif output_format == "powerpoint":

                slides = []

                slides.append({
                    "title": "Research Overview",
                    "bullets": [
                        topic[:150],
                        f"{len(sources)} usable sources retrieved",
                        "Evidence-based research summary"
                    ]
                })

                for source in sources:

                    notes = re.split(
                        r"(?<=[.!?])\s+",
                        source["notes"]
                    )

                    bullets = []

                    for note in notes:

                        note = note.strip()

                        if note:

                            bullets.append(
                                f"[{source['id']}] " + note
                            )

                    for offset in range(0, len(bullets), 3):

                        slides.append({
                            "title": (
                                f"Evidence from Source "
                                f"[{source['id']}]"
                            ),
                            "bullets": bullets[offset:offset+3]
                        })

                slides.append({
                    "title": "Research Limitations",
                    "bullets": [
                        f"Sources retrieved: {len(sources)}",
                        "Some sources may be abstracts or preprints",
                        "Full-text verification is not guaranteed"
                    ]
                })

                for source in sources:

                    slides.append({
                        "title": f"Reference [{source['id']}]",
                        "bullets": [
                            source["title"],
                            source["provider"],
                            source["url"]
                        ]
                    })

                if len(slides) > 20:

                    return (
                        "The research exceeds the current "
                        "presentation slide limit."
                    )

                result = create_powerpoint(
                    title,
                    slides
                )

            else:

                return "Unsupported document format."

            if not result.get("success"):

                return (
                    "Document creation failed: "
                    + result.get("error", "Unknown error")
                )

            path = Path(result["path"])

            if not path.is_file():

                return "Generated document could not be located."

            if path.stat().st_size == 0:

                return "Generated document is empty."

            self.brain.generator.last_created = result

            print("[VERIFIED FILE]", path)

            print("[SOURCES]", len(sources))

            print(
                "[TOTAL RESEARCH DOCUMENT TIME]",
                round(time.perf_counter() - started, 2),
                "seconds"
            )

            return (
                f"Ram, your research {output_format} "
                f"document is ready. "
                f"I collected {len(sources)} usable sources. "
                "You can ask me to open it."
            )

        except Exception as error:

            print("[RESEARCH DOCUMENT ERROR]", str(error))

            return (
                "Sorry Ram, research document creation "
                "could not be completed."
            )
