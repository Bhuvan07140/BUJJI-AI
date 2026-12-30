import json
import re

from core.email_engine import EmailEngine

from tools.gmail_tools import (
    get_recent_emails,
    get_unread_emails,
    search_emails,
    read_email
)

from tools.email_sender import send_email


EMAIL_ACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "operation": {
            "type": "string",
            "enum": [
                "recent",
                "unread",
                "search",
                "read",
                "compose",
                "preview",
                "save",
                "send",
                "clarify"
            ]
        },
        "query": {"type": "string"},
        "limit": {"type": "integer"},
        "index": {"type": "integer"}
    },
    "required": [
        "operation",
        "query",
        "limit",
        "index"
    ],
    "additionalProperties": False
}


class CommunicationEngine:

    def __init__(self, brain):

        self.brain = brain
        self.email = EmailEngine(brain)
        self.last_emails = []
        self.selected_recipient = None
        self.send_uncertain = False

    def classify(self, request):

        messages = [
            {
                "role": "system",
                "content": """
Classify Ram's email request.

recent: retrieve recent inbox emails.
unread: retrieve unread emails.
search: search emails by topic or sender.
read: read an email from the previous list.
compose: prepare a new email draft.
preview: display the existing draft.
save: save the existing draft locally.
send: send the existing draft.
clarify: insufficient information.

For new email requests that also ask to send,
choose compose first. Sending requires a
separate explicit request and approval.

Never invent message IDs or recipients.

For read, index is the email number from
the previous list, starting at 1.

Default limit is 5.
Default index is 0.
Default query is empty.

Return structured JSON only.
"""
            },
            {
                "role": "user",
                "content": json.dumps({
                    "request": request,
                    "draft_available": bool(
                        self.email.last_draft
                    ),
                    "listed_emails": len(
                        self.last_emails
                    )
                })
            }
        ]

        return json.loads(
            self.brain.chat(
                messages,
                EMAIL_ACTION_SCHEMA,
                max_tokens=200
            )
        )

    def display_emails(self, result):

        if not result.get("success"):
            return result.get(
                "error", "Email retrieval failed."
            )

        self.last_emails = result.get(
            "emails", []
        )

        if not self.last_emails:
            return "No matching emails found."

        lines = [
            f"I found {len(self.last_emails)} emails:"
        ]

        for index, item in enumerate(
            self.last_emails, start=1
        ):

            lines.append(
                f"\n{index}. {item['subject']}"
            )

            lines.append(
                "From: " + item["sender"]
            )

            lines.append(
                "Date: " + item["date"]
            )

            lines.append(
                "Status: "
                + (
                    "Unread"
                    if item.get("unread")
                    else "Read"
                )
            )

        if result.get("more_available"):
            lines.append(
                "\nMore matching emails are available."
            )

        return "\n".join(lines)

    def handle(self, request):

        try:

            # COMMUNICATION CONTEXT

            text = request.strip()
            normalized = text.casefold().rstrip(".!?")
            normalized = re.sub(r"\bfrist\b", "first", normalized)

            if re.fullmatch(
                r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                text
            ):

                self.selected_recipient = text

                if self.email.last_draft:
                    self.email.last_draft["recipient"] = text

                return (
                    "Recipient selected: " + text
                    + "\nWhat would you like to say?"
                )

            if normalized in {
                "send", "send it", "send email",
                "send mail", "send my prepared email"
            }:

                if self.send_uncertain:
                    return (
                        "Check Gmail Sent before retrying. "
                        "The previous sending status is uncertain."
                    )

                if not self.email.last_draft:
                    return (
                        "Please tell me what you want "
                        "to write in the email first."
                    )

                plan = {
                    "operation": "send",
                    "limit": 5,
                    "index": 0,
                    "query": ""
                }

            elif normalized in {
                "send mail to that email",
                "send email to that address",
                "send an email to that address"
            }:

                if not self.selected_recipient:
                    return "What is the recipient's email address?"

                return (
                    "I'll prepare an email to "
                    + self.selected_recipient
                    + ". What would you like to say?"
                )

            else:

                plan = self.classify(request)

                words = {
                    "one": 1, "two": 2,
                    "three": 3, "four": 4,
                    "five": 5, "six": 6,
                    "seven": 7, "eight": 8,
                    "nine": 9, "ten": 10
                }

                if re.search(
                    r"\b(latest|recent)\b", normalized
                ) and re.search(
                    r"\b(emails|messages|inbox)\b",
                    normalized
                ) and re.match(
                    r"^(show|list|get|retrieve)\b",
                    normalized
                ):

                    plan["operation"] = "recent"

                    for word, number in words.items():
                        if re.search(
                            r"\b" + word + r"\b",
                            normalized
                        ):
                            plan["limit"] = number

                    number = re.search(
                        r"\b(\d+)\b", normalized
                    )

                    if number:
                        plan["limit"] = int(number.group(1))

                ordinals = {
                    "first": 1,
                    "second": 2,
                    "third": 3,
                    "fourth": 4,
                    "fifth": 5
                }

                if normalized.startswith(("read ", "check ")) and re.search(
                    r"\\b(email|emails|message|messages)\\b",
                    normalized
                ):

                    for word, number in ordinals.items():

                        if re.search(
                            r"\b" + word + r"\b",
                            normalized
                        ):
                            plan["operation"] = "read"
                            plan["index"] = number
                            break

            operation = plan["operation"]

            limit = max(
                1, min(int(plan.get("limit", 5)), 20)
            )


            if (
                re.search(r"\bunread\b", normalized)
                and re.search(
                    r"\b(email|emails|messages|inbox)\b",
                    normalized
                )
                and not normalized.startswith(
                    ("read ", "summarize ", "send ")
                )
            ):
                operation = "unread"

            print("[EMAIL OPERATION]", operation)

            if operation == "recent":

                return self.display_emails(
                    get_recent_emails(limit)
                )

            if operation == "unread":

                return self.display_emails(
                    get_unread_emails(limit)
                )

            if operation == "search":

                query = plan.get("query", "").strip()

                if not query:
                    return "What should I search for?"

                return self.display_emails(
                    search_emails(query, limit)
                )

            if operation == "read":

                index = int(plan.get("index", 0))

                if not self.last_emails and 1 <= index <= 20:

                    recent = get_recent_emails(max(5, index))

                    if not recent.get("success"):
                        return recent.get("error", "Inbox retrieval failed.")

                    self.last_emails = recent.get("emails", [])

                if not 1 <= index <= len(self.last_emails):
                    return (
                        "Please select an email "
                        "number from the previous list."
                    )

                result = read_email(
                    self.last_emails[
                        index - 1
                    ]["message_id"]
                )

                if not result.get("success"):
                    return result.get(
                        "error", "Email reading failed."
                    )

                return (
                    "From: " + result["sender"]
                    + "\nSubject: " + result["subject"]
                    + "\n\n" + result["body"]
                    + (
                        "\n\n[Partial email content]"
                        if result.get("truncated")
                        else ""
                    )
                )

            if operation == "compose":

                # Clear old drafts before creating a new one.
                previous_draft = self.email.last_draft

                composition_request = request

                if self.selected_recipient:
                    composition_request += (
                        "\nPreviously selected recipient: "
                        + self.selected_recipient
                    )

                result = self.email.compose(
                    composition_request
                )

                if not result.get("success"):
                    self.email.last_draft = previous_draft

                if not result.get("success"):
                    return result.get(
                        "error", "Email composition failed."
                    )

                return self.email.preview()

            if operation == "preview":

                return self.email.preview()

            if operation == "save":

                result = self.email.save_draft()

                if not result.get("success"):
                    return result.get(
                        "error", "Draft saving failed."
                    )

                return (
                    "I've saved your email draft at:\n"
                    + result["path"]
                )

            if operation == "send":

                draft = self.email.last_draft

                if not draft:
                    return "Please prepare an email first."

                if not draft.get("recipient"):
                    return (
                        "The draft has no recipient address. "
                        "Please prepare it again with the "
                        "correct email address."
                    )

                result = send_email(
                    draft["recipient"],
                    draft["subject"],
                    draft["body"]
                )

                if result.get("sent") is True:

                    self.email.last_draft = None

                    return (
                        "Gmail accepted your email to "
                        + result["recipient"]
                        + ".\nMessage ID: "
                        + result["message_id"]
                    )

                if result.get("sent") is None:
                    self.send_uncertain = True
                    return (
                        "Sending status is uncertain. "
                        "Check Gmail Sent before retrying."
                    )

                return result.get(
                    "error", "Email was not sent."
                )

            return (
                "Would you like me to read, search, "
                "compose or send an email?"
            )

        except Exception as error:

            return "Email operation failed: " + str(error)
