import unicodedata

from tools.whatsapp_web import WhatsAppWebEngine


def normalize_name(value):

    value = unicodedata.normalize(
        "NFKC", value
    ).casefold()

    return " ".join(
        "".join(
            c for c in value
            if c.isalnum() or c.isspace()
        ).split()
    )


class WhatsAppNameSender:

    def __init__(self):

        self.engine = WhatsAppWebEngine()

    def send_by_name(
        self, name, message, approval_callback=None
    ):

        clicked = False

        try:

            name = name.strip()
            message = message.strip()

            if not normalize_name(name):
                raise ValueError("Contact name required.")

            if not message or len(message) > 4000:
                raise ValueError("Invalid message length.")

            self.engine.login()

            page = self.engine.page

            print("[SEARCH] Finding contact:", name)

            search = page.get_by_role(
                "textbox",
                name="Search or start a new chat",
                exact=True
            )

            search.wait_for(
                state="visible",
                timeout=15000
            )

            rows = page.locator(
                "#pane-side [role='row']"
            )

            def collect_matches():

                found = []

                for row in rows.all():

                    if not row.is_visible():
                        continue

                    titles = row.locator(
                        "span[title][dir='auto']"
                    )

                    if titles.count() != 1:
                        continue

                    title = titles.first.get_attribute("title")

                    if title and normalize_name(title) == normalize_name(name):

                        found.append({
                            "name": title,
                            "row": row
                        })

                return found

            search.fill("")
            page.wait_for_timeout(1500)

            matches = collect_matches()

            print("[EXISTING CHAT MATCHES]", len(matches))

            if not matches:

                search.fill(name)
                page.wait_for_timeout(2500)

                matches = collect_matches()

                print("[SEARCH MATCHES]", len(matches))

            if not matches:

                return {
                    "success": False,
                    "sent": False,
                    "error": "No exact contact match found."
                }

            if len(matches) != 1:

                return {
                    "success": False,
                    "sent": False,
                    "error": "Multiple matching conversations.",
                    "matches": [
                        item["name"]
                        for item in matches
                    ]
                }

            selected = matches[0]
            selected_name = selected["name"]

            print("[CONTACT]", selected_name)

            # Resolve the row again by its actual title.
            # Match the exact title attribute.
            target = rows.filter(
                has=page.get_by_title(
                    selected_name,
                    exact=True
                ).and_(
                    page.locator("span[title][dir='auto']")
                )
            ).filter(visible=True)

            print("[MATCHING ROWS]", target.count())

            if target.count() != 1:
                raise RuntimeError(
                    "Contact selection is ambiguous."
                )

            target.click()

            header = page.locator("#main header")

            header.wait_for(
                state="visible",
                timeout=15000
            )

            def verify_header():

                names = header.locator(
                    "span[title], span[dir='auto']"
                ).evaluate_all("""
                    elements => elements.map(e =>
                        e.getAttribute('title') ||
                        e.innerText || ''
                    )
                """)

                return any(
                    normalize_name(value)
                    == normalize_name(selected_name)
                    for value in names
                )

            if not verify_header():
                raise RuntimeError(
                    "Opened chat name could not be verified."
                )

            composer = page.locator(
                "#main footer "
                "[contenteditable='true'][role='textbox']"
            )

            composer.wait_for(
                state="visible",
                timeout=15000
            )

            if composer.count() != 1:
                raise RuntimeError(
                    "Message field is ambiguous."
                )

            # INTELLIGENT DRAFT RECOVERY

            existing_draft = composer.inner_text().strip()

            reused_draft = False

            if existing_draft:

                if existing_draft.replace(
                    "\r\n", "\n"
                ) == message.strip().replace("\r\n", "\n"):

                    reused_draft = True

                    print("[DRAFT] Reusing identical draft.")

                else:

                    print("[DRAFT] Different existing draft detected.")

                    return {
                        "success": False,
                        "sent": False,
                        "error": (
                            "A different unsent draft exists. "
                            "Please review it before continuing."
                        )
                    }

            else:

                composer.fill(message)

                print("[DRAFT] New message prepared.")

            def normalize_text(value):
                return value.replace("\r\n", "\n").strip()

            if normalize_text(composer.inner_text()) != normalize_text(message):
                raise RuntimeError(
                    "Prepared message does not match."
                )

            print("\n" + "=" * 50)
            print("BUJJI WHATSAPP APPROVAL")
            print("=" * 50)

            print("Requested contact:", name)
            print("Matched contact:", selected_name)

            print("\nMessage:")
            print(message)

            print("=" * 50)

            print(
                "Check that this is the intended person, "
                "not a group or another contact."
            )

            if approval_callback is None:

                approval = input(
                    "Type SEND to confirm: "
                ).strip().casefold()

            else:

                approved = approval_callback(
                    selected_name,
                    message
                )

                approval = (
                    "send" if approved is True else "cancel"
                )

            if approval != "send":

                # SAFE CANCEL DRAFT CLEANUP

                cleared = False

                try:

                    if (
                        not reused_draft
                        and verify_header()
                        and composer.count() == 1
                        and normalize_text(
                            composer.inner_text()
                        ) == normalize_text(message)
                    ):

                        composer.fill("")

                        cleared = (
                            not composer.inner_text().strip()
                        )

                except Exception as error:

                    print("[DRAFT CLEANUP ERROR]", str(error))

                print("[DRAFT CLEARED]", cleared)

                return {
                    "success": False,
                    "sent": False,
                    "draft_cleared": cleared,
                    "error": "Sending cancelled."
                }

            if not verify_header():
                raise RuntimeError(
                    "Conversation changed after approval."
                )

            if normalize_text(composer.inner_text()) != normalize_text(message):
                raise RuntimeError(
                    "Message changed after approval."
                )

            # BUJJI MESSAGE VERIFICATION V2

            def matching_messages():

                elements = page.locator(
                    "#main [data-testid='selectable-text']"
                )

                texts = elements.evaluate_all("""
                    elements => elements
                        .filter(e =>
                            e.getClientRects().length > 0
                            && !e.closest('footer')
                        )
                        .map(e => e.innerText || '')
                """)

                return sum(
                    normalize_text(text)
                    == normalize_text(message)
                    for text in texts
                )

            before = matching_messages()

            print("[VERIFY] Existing matching messages:", before)

            button = page.locator(
                "#main footer button[aria-label='Send']"
            )

            if button.count() != 1:

                button = page.locator(
                    "#main footer button"
                ).filter(
                    has=page.locator(
                        "[data-icon='send']"
                    )
                )

            if button.count() != 1:
                raise RuntimeError(
                    "Unique Send button not found."
                )

            clicked = True

            button.click(timeout=10000)

            verified = False

            for _ in range(30):

                page.wait_for_timeout(300)

                if (
                    verify_header()
                    and matching_messages() > before
                    and not composer.inner_text().strip()
                ):

                    verified = True
                    break

            return {
                "success": verified,
                "contact": selected_name,
                "sent": True if verified else None,
                "message_visible": verified,
                "outgoing_direction_verified": False,
                "delivery_verified": False,
                "warning": None if verified else (
                    "Check WhatsApp before retrying."
                )
            }

        except Exception as error:

            return {
                "success": False,
                "sent": None if clicked else False,
                "error": str(error)
            }

    def close(self):

        self.engine.close()
