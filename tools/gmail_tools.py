from core.gmail_engine import GmailEngine


_gmail = GmailEngine()


def get_service():

    if _gmail.service is None:
        _gmail.authenticate()

    return _gmail.service


def search_emails(query="", limit=5):

    try:

        limit = max(1, min(int(limit), 20))

        service = get_service()

        result = (
            service.users()
            .messages()
            .list(
                userId="me",
                q=query,
                maxResults=limit
            )
            .execute()
        )

        emails = []

        for item in result.get("messages", []):

            message = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=item["id"],
                    format="metadata",
                    metadataHeaders=[
                        "From", "To",
                        "Subject", "Date"
                    ]
                )
                .execute()
            )

            headers = {
                h["name"].lower(): h["value"]
                for h in message.get(
                    "payload", {}
                ).get("headers", [])
            }

            emails.append({
                "message_id": message["id"],
                "sender": headers.get("from", ""),
                "subject": headers.get(
                    "subject", "(No subject)"
                ),
                "date": headers.get("date", ""),
                "unread": "UNREAD" in message.get(
                    "labelIds", []
                )
            })

        return {
            "success": True,
            "count": len(emails),
            "emails": emails,
            "more_available": bool(
                result.get("nextPageToken")
            )
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def get_unread_emails(limit=5):

    return search_emails(
        "in:inbox is:unread",
        limit
    )


def get_recent_emails(limit=5):

    return search_emails(
        "in:inbox",
        limit
    )


def read_email(message_id):

    import base64

    from bs4 import BeautifulSoup

    try:

        service = get_service()

        message = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=message_id,
                format="full"
            )
            .execute()
        )

        payload = message.get("payload", {})

        headers = {
            h["name"].lower(): h["value"]
            for h in payload.get("headers", [])
        }

        def extract(part):

            plain = []
            html = []

            if (
                part.get("filename")
                or part.get("body", {}).get("attachmentId")
            ):
                return plain, html

            mime = part.get("mimeType", "")

            data = part.get(
                "body", {}
            ).get("data")

            if data:

                decoded = base64.urlsafe_b64decode(
                    data + "=" * (-len(data) % 4)
                ).decode(
                    "utf-8", errors="replace"
                )

                if mime == "text/plain":
                    plain.append(decoded)

                elif mime == "text/html":

                    soup = BeautifulSoup(
                        decoded, "html.parser"
                    )

                    for tag in soup(["script", "style"]):
                        tag.decompose()

                    html.append(
                        soup.get_text(
                            separator="\n",
                            strip=True
                        )
                    )

            for child in part.get("parts", []):

                child_plain, child_html = extract(child)

                plain.extend(child_plain)
                html.extend(child_html)

            return plain, html

        plain, html = extract(payload)

        body = "\n".join(plain or html).strip()

        if not body:

            return {
                "success": False,
                "error": "No readable email body found."
            }

        return {
            "success": True,
            "message_id": message_id,
            "sender": headers.get("from", ""),
            "subject": headers.get("subject", ""),
            "date": headers.get("date", ""),
            "body": body[:12000],
            "truncated": len(body) > 12000
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
