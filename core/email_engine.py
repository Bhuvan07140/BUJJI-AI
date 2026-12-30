import json
import re

from email.message import EmailMessage
from pathlib import Path
from datetime import datetime
from uuid import uuid4


EMAIL_SCHEMA = {
    "type": "object",
    "properties": {
        "recipient": {"type": "string"},
        "subject": {"type": "string"},
        "body": {"type": "string"}
    },
    "required": [
        "recipient",
        "subject",
        "body"
    ],
    "additionalProperties": False
}


class EmailEngine:

    def __init__(self, brain):

        self.brain = brain
        self.last_draft = None


    def compose(self, request):

        try:

            addresses = list(dict.fromkeys(
                re.findall(
                    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}",
                    request
                )
            ))

            recipient = (
                addresses[0] if len(addresses) == 1
                else ""
            )

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are Bujji, Ram's email assistant. "
                        "Write a professional email in plain English. "
                        "First line must be Subject: followed by the subject. "
                        "Then write the email body. "
                        "Keep the body under 150 words. "
                        "Sign as Ram. "
                        "Do not invent dates, reasons or personal details. "
                        "Use a general greeting if the name is unknown. "
                        "Do not output JSON or Markdown fences. "
                        "Do not claim the email was sent."
                    )
                },
                {
                    "role": "user",
                    "content": request
                }
            ]

            raw = self.brain.chat(
                messages,
                max_tokens=400
            ).strip()

            lines = raw.splitlines()

            if not lines:
                raise ValueError("Empty email response.")

            if not lines[0].lower().startswith("subject:"):
                raise ValueError("Email subject missing.")

            subject = lines[0].split(":", 1)[1].strip()

            body = "\\n".join(lines[1:]).strip()

            if not subject or not body:
                raise ValueError("Incomplete email draft.")

            self.last_draft = {
                "recipient": recipient,
                "subject": subject,
                "body": body
            }

            return {
                "success": True,
                "draft": self.last_draft,
                "sent": False
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def preview(self):

        if not self.last_draft:
            return "No email draft is available."

        draft = self.last_draft

        return (
            "\nTo: "
            + (draft["recipient"] or "Not specified")
            + "\nSubject: "
            + draft["subject"]
            + "\n\n"
            + draft["body"]
            + "\n\n[STATUS] Draft only. Not sent."
        )

    def save_draft(self):

        if not self.last_draft:
            return {
                "success": False,
                "error": "No email draft available."
            }

        try:

            draft = self.last_draft

            message = EmailMessage()

            if draft["recipient"]:
                message["To"] = draft["recipient"]

            message["Subject"] = draft["subject"]

            message.set_content(draft["body"])

            folder = (
                Path.home()
                / "Documents"
                / "BUJJI"
                / "Emails"
            )

            folder.mkdir(
                parents=True,
                exist_ok=True
            )

            stamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            path = folder / (
                "Email_"
                + stamp
                + "_"
                + uuid4().hex[:6]
                + ".eml"
            )

            path.write_bytes(message.as_bytes())

            verified = (
                path.is_file()
                and path.stat().st_size > 0
            )

            return {
                "success": verified,
                "path": str(path),
                "sent": False
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
