import re
import webbrowser

from urllib.parse import urlencode


class WhatsAppEngine:

    def __init__(self):

        self.selected_number = None
        self.last_message = None

    def validate_number(self, number):

        number = re.sub(
            r"[\s()+-]", "", str(number)
        )

        if not re.fullmatch(
            r"[1-9][0-9]{7,14}", number
        ):
            raise ValueError(
                "Enter a phone number with country code."
            )

        return number

    def select_recipient(self, number):

        try:

            self.selected_number = (
                self.validate_number(number)
            )

            self.last_message = None

            return {
                "success": True,
                "recipient": self.selected_number
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def prepare_message(self, message):

        if not self.selected_number:

            return {
                "success": False,
                "error": "Select a recipient first."
            }

        if not isinstance(message, str):
            return {
                "success": False,
                "error": "Invalid message."
            }

        message = message.strip()

        if not message or len(message) > 4000:

            return {
                "success": False,
                "error": "Invalid message length."
            }

        self.last_message = message

        return {
            "success": True,
            "recipient": self.selected_number,
            "message": message,
            "sent": False
        }

    def preview(self):

        if not self.last_message:
            return "No WhatsApp message prepared."

        return (
            "Recipient: +" + self.selected_number
            + "\n\nMessage:\n"
            + self.last_message
            + "\n\nStatus: Not sent."
        )

    def open_chat(self):

        if not self.selected_number:

            return {
                "success": False,
                "error": "No recipient selected."
            }

        print("\n=== BUJJI WHATSAPP APPROVAL ===")
        print(self.preview())

        approval = input(
            "\nOpen this WhatsApp chat? [y/N]: "
        ).strip().lower()

        if approval not in {"y", "yes"}:

            return {
                "success": False,
                "error": "Operation cancelled."
            }

        url = (
            "https://wa.me/"
            + self.selected_number
        )

        if self.last_message:

            url += "?" + urlencode({
                "text": self.last_message
            })

        opened = webbrowser.open(url)

        return {
            "success": bool(opened),
            "recipient": self.selected_number,
            "browser_launch_requested": bool(opened),
            "sent": False
        }
