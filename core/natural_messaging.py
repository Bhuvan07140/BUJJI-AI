import json

from tools.whatsapp_name_sender import WhatsAppNameSender


MESSAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "recipient": {"type": "string"},
        "message": {"type": "string"}
    },
    "required": ["recipient", "message"],
    "additionalProperties": False
}


class NaturalMessaging:

    def __init__(self, brain):

        self.brain = brain
        self.recipient = None
        self.message = None
        self.pending = False
        self.uncertain = False

    def understand(self, request):

        messages = [
            {
                "role": "system",
                "content": """
You are Bujji, Ram's personal messaging assistant.

Extract the intended recipient and message
from Ram's natural-language request.

Examples:

Send hi to Amma.
Recipient: Amma
Message: Hi

Tell Surya I will call him later.
Recipient: Surya
Message: I will call you later.

Wish Dad good morning.
Recipient: Dad
Message: Good morning, Dad!

Preserve the intended meaning.
Do not invent recipient names or personal facts.
If the recipient is missing, return an empty recipient.
If the message is missing, return an empty message.
Keep messages concise.
Return valid JSON only.
"""
            },
            {
                "role": "user",
                "content": request
            }
        ]

        return json.loads(
            self.brain.chat(
                messages,
                MESSAGE_SCHEMA,
                max_tokens=250
            )
        )

    def preview(self):

        if not self.recipient or not self.message:
            return "No complete message is prepared."

        return (
            "WhatsApp recipient: " + self.recipient
            + "\nMessage: " + self.message
            + "\n\nShall I send it?"
        )

    def handle(self, request):

        try:

            import re

            text = re.sub(
                r"^hey\s+bujji[,! ]*",
                "",
                request.strip(),
                flags=re.IGNORECASE
            ).strip()
            normalized = text.casefold().rstrip(".!?")

            if normalized in {
                "cancel it",
                "cancel message",
                "cancel whatsapp message"
            }:

                self.pending = False
                self.recipient = None
                self.message = None

                return "Message cancelled."

            if normalized in {
                "send",
                "send it",
                "yes send it",
                "yes, send it",
                "send whatsapp message"
            }:

                if self.uncertain:
                    return (
                        "Previous sending status is uncertain. "
                        "Check WhatsApp before retrying."
                    )

                if not self.pending:
                    return "No message is waiting to be sent."

                sender = WhatsAppNameSender()

                try:

                    result = sender.send_by_name(
                        self.recipient,
                        self.message
                    )

                    if result.get("message_visible"):

                        contact = result.get(
                            "contact", self.recipient
                        )

                        self.pending = False
                        self.recipient = None
                        self.message = None

                        return (
                            "Your message to " + contact
                            + " is now visible in WhatsApp. "
                            "Delivery has not been verified."
                        )

                    if result.get("sent") is None:

                        self.uncertain = True
                        self.pending = False

                        return (
                            "Sending status is uncertain. "
                            "Check WhatsApp before retrying."
                        )

                    return result.get(
                        "error", "Message was not sent."
                    )

                finally:

                    sender.close()

            if normalized in {
                "show my message",
                "show my whatsapp draft",
                "preview message"
            }:
                return self.preview()

            if self.pending and normalized.startswith(
                "change the message to "
            ):

                updated = text[
                    len("change the message to "):
                ].strip()

                if not updated:
                    return "Please provide the new message."

                self.message = updated

                return self.preview()

            if self.pending:
                return (
                    "A message is already prepared. "
                    "Send it, change it or cancel it first."
                )

            plan = self.understand(text)

            recipient = plan["recipient"].strip()
            message = plan["message"].strip()

            if not recipient:
                return "Who should receive the message?"

            if not message:
                return "What would you like to say?"

            if len(recipient) > 100 or len(message) > 4000:
                return "Recipient or message is too long."

            self.recipient = recipient
            self.message = message
            self.pending = True

            return self.preview()

        except Exception as error:

            return "Messaging operation failed: " + str(error)
