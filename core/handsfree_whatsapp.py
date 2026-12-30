import re

from tools.whatsapp_name_sender import WhatsAppNameSender


class HandsFreeWhatsApp:

    def __init__(self, speak, listen):

        self.speak = speak
        self.listen = listen

        print("[WHATSAPP VOICE] Intelligence ready.")

    def approve(self, contact, message):

        import time

        print("\n=== VOICE APPROVAL ===")
        print("Contact:", contact)
        print("Message:", message)

        self.speak(
            "Ram, please check the recipient and message. "
            "Give your approval after the listening prompt, "
            "or say cancel.",
            "calm"
        )

        time.sleep(0.8)

        result = self.listen()

        print("[APPROVAL RAW]", repr(result))

        # Support dictionary-based speech recognition.

        if isinstance(result, dict):

            if result.get("success") is not True:

                print("[APPROVAL] Recognition failed.")
                return False

            answer = result.get("text", "")

        elif isinstance(result, str):

            answer = result

        else:

            return False

        if not isinstance(answer, str):
            return False

        normalized = re.sub(
            r"[^a-z0-9\s]",
            "",
            answer.casefold()
        )

        normalized = " ".join(normalized.split())

        print("[APPROVAL HEARD]", normalized)

        accepted = {
            "confirm",
            "confirm send",
            "confirm whatsapp send",
            "confirm whats app send"
        }

        approved = normalized in accepted

        print("[APPROVAL VERIFIED]", approved)

        return approved

    def handle(self, request):

        text = request.strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text,
            flags=re.IGNORECASE
        )

        if re.search(
            r"\b(email|gmail|attachment|pdf|"
            r"instagram|sms)\b",
            text,
            flags=re.IGNORECASE
        ):
            return None

        match = re.fullmatch(
            r"send\s+(?:a\s+)?"
            r"(?:whatsapp\s+)?"
            r"(?:message\s+)?"
            r"(.+?)\s+to\s+(.+)",
            text,
            flags=re.IGNORECASE
        )

        if not match:
            return None

        message = match.group(1).strip()
        contact = match.group(2).strip()

        # REPEATED RECIPIENT CORRECTION

        original_contact = contact

        parts = re.split(
            r"\s+to\s+",
            contact,
            flags=re.IGNORECASE
        )

        normalized_parts = [
            " ".join(part.casefold().split())
            for part in parts
        ]

        if (
            len(parts) > 1
            and normalized_parts[0]
            and len(set(normalized_parts)) == 1
        ):

            contact = parts[0].strip()

            print(
                "[CONTACT CORRECTION]",
                original_contact,
                "->",
                contact
            )



        contact = re.sub(
            r"\s+on whatsapp$",
            "",
            contact,
            flags=re.IGNORECASE
        )

        if not message or not contact:
            return "Please provide a contact and message."

        if len(contact) > 100 or len(message) > 4000:
            return "The recipient or message is too long."


        # TRUSTED CONTACT ALIAS

        from core.contact_aliases import ContactAliases

        contact = ContactAliases().resolve(contact)

        sender = WhatsAppNameSender()

        try:

            result = sender.send_by_name(
                contact,
                message,
                approval_callback=self.approve
            )

            print("[WHATSAPP RESULT]", result)

            if result.get("message_visible"):

                return (
                    "Ram, your message is now visible "
                    "in WhatsApp. Delivery has not "
                    "been verified."
                )

            if result.get("sent") is None:

                return (
                    "The sending status is uncertain. "
                    "Please check WhatsApp before retrying."
                )

            print(
                "[WHATSAPP ERROR]",
                result.get("error")
            )

            return (
                "Ram, the message was not sent. "
                "Please check the screen for details."
            )

        except Exception as error:

            print("[WHATSAPP ERROR]", str(error))

            return (
                "Sorry Ram, I couldn't complete "
                "the WhatsApp operation."
            )

        finally:

            try:
                sender.close()
            except Exception as error:
                print("[CLOSE ERROR]", str(error))
