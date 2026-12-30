import re

from tools.whatsapp_calling import WhatsAppCallEngine


class NaturalCalling:

    def __init__(self, brain):

        self.brain = brain
        self.caller = None
        self.active = False

    def handle(self, request):

        text = re.sub(
            r"^hey\s+bujji[,! ]*",
            "",
            request.strip(),
            flags=re.IGNORECASE
        ).strip().rstrip(".!?")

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

            return "No BUJJI call session is active."

        if self.active:

            return (
                "A call session is already open. "
                "End it before starting another call."
            )

        match = re.fullmatch(
            r"(?:make\s+(?:a\s+)?)?"
            r"(?:(?:whatsapp)\s+)?"
            r"(?:(voice|video)\s+)?"
            r"call\s+(?:to\s+)?(.+?)"
            r"(?:\s+on\s+whatsapp)?",
            text,
            flags=re.IGNORECASE
        )

        if not match:

            return (
                "Who would you like me to call? "
                "You can say call Amma or video call Dad."
            )

        call_type = (
            match.group(1) or "voice"
        ).lower()

        recipient = match.group(2).strip()

        if not recipient or len(recipient) > 100:

            return "Please provide a valid contact name."

        self.caller = WhatsAppCallEngine()

        try:

            result = self.caller.start_call(
                recipient,
                call_type
            )

            if result.get("call_requested") is True:

                self.active = True

                return (
                    "I've requested a "
                    + call_type
                    + " call to "
                    + result.get("contact", recipient)
                    + ". Say 'end the call' when finished."
                )

            if result.get("call_requested") is None:

                self.active = True

                return (
                    "Call status is uncertain. "
                    "Check WhatsApp before starting another call."
                )

            self.caller.close()
            self.caller = None

            return result.get(
                "error", "Call was not initiated."
            )

        except Exception as error:

            if self.caller:
                self.active = True

            return "Calling error: " + str(error)

    def end_call(self):

        if not self.caller:

            return "No BUJJI call session is active."

        try:

            page = self.caller.engine.page

            if page is None or page.is_closed():

                self.caller.close()
                self.caller = None
                self.active = False

                return "The call browser is already closed."

            controls = page.get_by_role(
                "button",
                name=re.compile(
                    r"^(end call|hang up|leave call)$",
                    re.IGNORECASE
                )
            ).filter(visible=True)

            if controls.count() != 1:

                return (
                    "I couldn't uniquely identify the "
                    "End Call button. Please end the call "
                    "manually in WhatsApp, then say "
                    "'close call session'."
                )

            controls.click(timeout=10000)

            page.wait_for_timeout(1500)

            if controls.count() == 0:

                self.caller.close()
                self.caller = None
                self.active = False

                return (
                    "I pressed End Call and the call "
                    "control disappeared."
                )

            return (
                "End Call was pressed, but termination "
                "could not be verified. Check WhatsApp."
            )

        except Exception as error:

            return "Could not end the call: " + str(error)

    def close_session(self):

        if not self.caller:
            return "No call session is open."

        approval = input(
            "Confirm the call has ended. Close browser? [y/N]: "
        ).strip().lower()

        if approval != "y":
            return "Call browser kept open."

        self.caller.close()
        self.caller = None
        self.active = False

        return "Call browser session closed."
