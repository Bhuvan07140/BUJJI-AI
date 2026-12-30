import base64
import re

from email.message import EmailMessage

from tools.gmail_tools import get_service


def send_email(recipient, subject, body):

    try:

        recipient = recipient.strip()
        subject = subject.strip()
        body = body.strip()

        if not re.fullmatch(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            recipient
        ):
            raise ValueError("Invalid recipient address.")

        if not subject or not body:
            raise ValueError("Subject and body are required.")

        if "\r" in subject or "\n" in subject:
            raise ValueError("Invalid subject.")

        if re.search(r"\[[^\]\n]+\]", subject + "\n" + body):
            raise ValueError(
                "Resolve draft placeholders before sending."
            )

        service = get_service()

        profile = (
            service.users()
            .getProfile(userId="me")
            .execute()
        )

        sender = profile["emailAddress"]

        print("\n" + "=" * 50)
        print("BUJJI EMAIL APPROVAL")
        print("=" * 50)
        print("From:", sender)
        print("To:", recipient)
        print("Subject:", subject)
        print("\n" + body)
        print("=" * 50)

        approval = input(
            "\nType SEND to confirm: "
        ).strip()

        if approval.upper() != "SEND":

            return {
                "success": False,
                "sent": False,
                "error": "Email sending cancelled."
            }

        message = EmailMessage()

        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(body)

        encoded = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("ascii")

        try:

            result = (
                service.users()
                .messages()
                .send(
                    userId="me",
                    body={"raw": encoded}
                )
                .execute()
            )

        except Exception as error:

            return {
                "success": False,
                "sent": None,
                "error": str(error),
                "warning": (
                    "Sending status uncertain. Check Gmail "
                    "Sent folder before retrying."
                )
            }

        message_id = result.get("id")

        return {
            "success": bool(message_id),
            "sent": True if message_id else None,
            "recipient": recipient,
            "subject": subject,
            "message_id": message_id,
            "thread_id": result.get("threadId")
        }

    except Exception as error:

        return {
            "success": False,
            "sent": False,
            "error": str(error)
        }

