import re
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]

PROFILE = ROOT / "profiles" / "whatsapp"


class WhatsAppWebEngine:

    def __init__(self):

        self.playwright = None
        self.context = None
        self.page = None

    def start(self):

        if self.page and not self.page.is_closed():
            return

        PROFILE.mkdir(parents=True, exist_ok=True)

        self.playwright = sync_playwright().start()

        self.context = (
            self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(PROFILE),
                channel="chrome",
                headless=False,
                accept_downloads=False
            )
        )

        self.page = (
            self.context.pages[0]
            if self.context.pages
            else self.context.new_page()
        )

        self.page.set_default_timeout(15000)

    def login(self):

        self.start()

        self.page.goto(
            "https://web.whatsapp.com/",
            wait_until="domcontentloaded"
        )

        print("[WHATSAPP] Waiting for login.")

        print(
            "Scan the QR code using your phone "
            "if WhatsApp requests it."
        )

        self.page.locator("#pane-side").wait_for(
            state="visible",
            timeout=180000
        )

        print("[WHATSAPP] Login verified.")

        return True

    def validate_number(self, number):

        number = re.sub(
            r"[\s()+-]", "", str(number)
        )

        if not re.fullmatch(
            r"[1-9][0-9]{7,14}", number
        ):
            raise ValueError(
                "Phone number must include country code."
            )

        return number

    def send_message(self, number, message):

        clicked = False

        try:

            number = self.validate_number(number)

            message = str(message).strip()

            if not message or len(message) > 4000:
                raise ValueError("Invalid message length.")

            self.login()

            url = (
                "https://web.whatsapp.com/send?"
                + urlencode({
                    "phone": number,
                    "text": message
                })
            )

            self.page.goto(
                url,
                wait_until="domcontentloaded"
            )

            composer = self.page.locator(
                "#main footer "
                "[contenteditable='true'][role='textbox']"
            )

            composer.wait_for(
                state="visible",
                timeout=60000
            )

            if composer.count() != 1:
                raise RuntimeError(
                    "Message field is ambiguous."
                )

            def normalize(text):
                return " ".join(text.split())

            actual = composer.inner_text()

            if normalize(actual) != normalize(message):
                raise RuntimeError(
                    "Prepared message does not match."
                )

            header = self.page.locator("#main header")

            header_text = header.inner_text()

            print("\n" + "=" * 50)
            print("BUJJI WHATSAPP APPROVAL")
            print("=" * 50)
            print("Requested number: +" + number)
            print("Visible chat header:", header_text)
            print("\nMessage:\n" + message)
            print("=" * 50)

            print(
                "\nCheck the recipient in WhatsApp Web "
                "before approving."
            )

            approval = input(
                "Type SEND to confirm: "
            ).strip().casefold()

            if approval != "send":

                return {
                    "success": False,
                    "sent": False,
                    "error": "Sending cancelled."
                }

            if header.inner_text() != header_text:
                raise RuntimeError(
                    "Conversation changed after preview."
                )

            if normalize(composer.inner_text()) != normalize(message):
                raise RuntimeError(
                    "Message changed after preview."
                )

            outgoing = self.page.locator(
                "#main .message-out"
            ).filter(has_text=message)

            before = outgoing.count()

            send_button = self.page.locator(
                "#main footer button[aria-label='Send']"
            )

            if send_button.count() != 1:

                send_button = self.page.locator(
                    "#main footer button"
                ).filter(
                    has=self.page.locator(
                        "[data-icon='send']"
                    )
                )

            if send_button.count() != 1:
                raise RuntimeError(
                    "Unique Send button not found."
                )

            clicked = True

            send_button.click(timeout=10000)

            verified = False

            for _ in range(30):

                self.page.wait_for_timeout(300)

                if outgoing.count() > before:
                    verified = True
                    break

            return {
                "success": verified,
                "sent": True if verified else None,
                "recipient": "+" + number,
                "message_visible": verified,
                "delivery_verified": False,
                "warning": None if verified else (
                    "Sending status uncertain. "
                    "Check the chat before retrying."
                )
            }

        except Exception as error:

            return {
                "success": False,
                "sent": None if clicked else False,
                "error": str(error),
                "warning": (
                    "Check the conversation before retrying."
                    if clicked else None
                )
            }

    def close(self):

        try:

            if self.context:
                self.context.close()

        finally:

            self.context = None
            self.page = None

            if self.playwright:
                self.playwright.stop()

            self.playwright = None
