import re
import time

from tools.whatsapp_calling import WhatsAppCallEngine
from core.natural_calling import NaturalCalling


class HandsFreeCalling(NaturalCalling):

    def __init__(self, brain, speak, listen):

        super().__init__(brain)

        self.speak = speak
        self.listen = listen

        print("[CALLING VOICE] Intelligence ready.")

    def approve(self, contact, call_type):

        print("\n=== VOICE CALL APPROVAL ===")
        print("Contact:", contact)
        print("Call type:", call_type)

        self.speak(
            "Ram, please check the contact and call type "
            "on your screen. Say confirm call or cancel.",
            "calm"
        )

        time.sleep(0.8)

        result = self.listen()

        print("[CALL APPROVAL RAW]", repr(result))

        if isinstance(result, dict):

            if result.get("success") is not True:
                return False

            answer = result.get("text", "")

        elif isinstance(result, str):

            answer = result

        else:

            return False

        if not isinstance(answer, str):
            return False

        answer = re.sub(
            r"[^a-z0-9\s]",
            "",
            answer.casefold()
        )

        answer = " ".join(answer.split())

        approved = answer == "confirm call"

        print("[CALL APPROVAL VERIFIED]", approved)

        return approved

    def handle(self, request):

        text = request.strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text,
            flags=re.IGNORECASE
        )

        normalized = text.casefold()

        if normalized in {
            "end the call",
            "end call",
            "hang up",
            "disconnect the call"
        }:

            return self.end_call()

        if normalized in {
            "call status",
            "show call status"
        }:

            if self.active:
                return (
                    "A WhatsApp call session is open. "
                    "Connection status is not verified."
                )

            return "No active BUJJI call session."

        match = re.fullmatch(
            r"(?:call\s+)?"
            r"(?:whatsapp\s+)?"
            r"(?:(voice|video)\s+)?"
            r"call\s+(?:to\s+)?(.+?)"
            r"(?:\s+on\s+whatsapp)?",
            text,
            flags=re.IGNORECASE
        )

        if not match:
            return None

        if self.active:

            return (
                "A call session is already open, Ram. "
                "End it before starting another call."
            )

        call_type = (
            match.group(1) or "voice"
        ).casefold()

        contact = match.group(2).strip()

        if not contact or len(contact) > 100:
            return "Please provide a valid contact name."


        # TRUSTED CONTACT ALIAS

        from core.contact_aliases import ContactAliases

        contact = ContactAliases().resolve(contact)

        self.caller = WhatsAppCallEngine()

        try:

            result = self.caller.start_call(
                contact,
                call_type,
                approval_callback=self.approve
            )

            print("[CALL RESULT]", result)

            if result.get("call_requested") is True:

                self.active = True

                return (
                    "Ram, I requested your "
                    + call_type
                    + " call. Connection is not yet verified."
                )

            if (
                "call_requested" in result
                and result["call_requested"] is None
            ):

                self.active = True

                return (
                    "Call status is uncertain. "
                    "Please check WhatsApp before retrying."
                )

            self.caller.close()
            self.caller = None

            error = result.get(
                "error", "Unknown error."
            )

            print("[CALL FAILED]", error)

            return (
                "Ram, the call was not initiated. "
                + error
            )

        except Exception as error:

            print("[CALL ERROR]", str(error))

            self.active = True

            return (
                "Call status is uncertain. "
                "Please check WhatsApp."
            )
