import unicodedata

from tools.whatsapp_web import WhatsAppWebEngine


def normalize(value):

    return " ".join(
        "".join(
            c for c in unicodedata.normalize(
                "NFKC", value
            ).casefold()
            if c.isalnum() or c.isspace()
        ).split()
    )


class WhatsAppCallEngine:

    def __init__(self):

        self.engine = WhatsAppWebEngine()

    def start_call(
        self, name, call_type="voice",
        approval_callback=None
    ):

        clicked = False

        try:

            if call_type not in {"voice", "video"}:
                raise ValueError("Invalid call type.")

            if not normalize(name):
                raise ValueError("Contact name required.")

            self.engine.login()

            page = self.engine.page

            rows = page.locator(
                "#pane-side [role='row']"
            )

            # INTELLIGENT CALL CONTACT SEARCH

            search = page.get_by_role(
                "textbox",
                name="Search or start a new chat",
                exact=True
            )

            search.wait_for(
                state="visible",
                timeout=15000
            )

            if search.count() != 1:
                raise RuntimeError(
                    "WhatsApp search field is ambiguous."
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

                    title = titles.first.get_attribute(
                        "title"
                    )

                    if (
                        title
                        and normalize(title) == normalize(name)
                    ):

                        found.append(title)

                return found

            print("[CALL SEARCH]", name)

            search.fill(name)

            page.wait_for_timeout(2500)

            matches = collect_matches()

            print("[CALL MATCHES]", len(matches))

            if len(matches) != 1:

                return {
                    "success": False,
                    "call_requested": False,
                    "error": (
                        "No unique exact contact match found."
                    ),
                    "matches": matches
                }

            selected = matches[0]

            target = rows.filter(
                has=page.get_by_title(
                    selected,
                    exact=True
                ).and_(
                    page.locator("span[title][dir='auto']")
                )
            ).filter(visible=True)

            if target.count() != 1:
                raise RuntimeError("Ambiguous conversation.")

            target.click()

            header = page.locator("#main header")

            header.wait_for(
                state="visible",
                timeout=30000
            )

            def verify_contact():

                names = header.locator(
                    "span[title], span[dir='auto']"
                ).evaluate_all("""
                    elements => elements.map(e =>
                        e.getAttribute('title') ||
                        e.innerText || ''
                    )
                """)

                return any(
                    normalize(value) == normalize(selected)
                    for value in names
                )

            if not verify_contact():
                raise RuntimeError(
                    "Contact identity could not be verified."
                )

            label = (
                "Voice call"
                if call_type == "voice"
                else "Video call"
            )

            button = header.get_by_role(
                "button",
                name=label,
                exact=True
            )

            if button.count() != 1:
                raise RuntimeError(
                    "Calling button not uniquely identified."
                )

            if not button.is_enabled():
                raise RuntimeError(
                    "Calling is currently unavailable."
                )

            print("\n" + "=" * 50)
            print("BUJJI CALL APPROVAL")
            print("=" * 50)
            print("Contact:", selected)
            print("Call type:", call_type)
            print("=" * 50)

            if approval_callback is None:

                approval = input(
                    "Verify the contact and type CALL to confirm: "
                ).strip().casefold()

            else:

                approved = approval_callback(
                    selected,
                    call_type
                )

                approval = (
                    "call" if approved is True else "cancel"
                )

            if approval != "call":

                return {
                    "success": False,
                    "call_requested": False,
                    "error": "Call cancelled."
                }

            if not verify_contact():
                raise RuntimeError(
                    "Conversation changed after approval."
                )

            clicked = True

            button.click(timeout=10000)

            page.wait_for_timeout(3000)

            return {
                "success": True,
                "contact": selected,
                "call_type": call_type,
                "call_requested": True,
                "connection_verified": False
            }

        except Exception as error:

            return {
                "success": False,
                "call_requested": None if clicked else False,
                "error": str(error)
            }

    def close(self):

        self.engine.close()
