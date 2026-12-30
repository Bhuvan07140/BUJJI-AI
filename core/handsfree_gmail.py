import re


class HandsFreeGmail:

    def __init__(self, brain):

        self.brain = brain

        print("[GMAIL VOICE] Intelligence ready.")

    def handle(self, request):

        text = request.strip().rstrip(".!?")
        normalized = text.casefold()

        # Explicit read-only commands.
        commands = {
            "check my emails": "Show my latest 5 emails",
            "show my emails": "Show my latest 5 emails",
            "check my email": "Show my latest 5 emails",
            "show my latest emails": "Show my latest 5 emails",
            "show unread emails": "Show my unread emails",
            "check unread emails": "Show my unread emails",
            "read my first email": "Read email 1",
            "read the first email": "Read email 1",
            "read my second email": "Read email 2",
            "read my third email": "Read email 3"
        }

        command = commands.get(normalized)

        if command is None:

            match = re.fullmatch(
                r"read (?:my )?email(?: number)? ([1-9][0-9]?)",
                normalized
            )

            if match:

                command = "Read email " + match.group(1)

        if command is None:

            match = re.fullmatch(
                r"show my latest ([1-9]|10) emails",
                normalized
            )

            if match:

                command = normalized

        if command is None:
            return None

        print("[GMAIL READ REQUEST]", command)

        try:

            response = self.brain.communication.handle(
                command
            )

            if not response:

                return (
                    "Ram, I couldn't retrieve "
                    "your email information."
                )

            print("\n=== GMAIL RESPONSE ===")
            print(response)

            return (
                "Ram, I've processed your Gmail request. "
                "Please check your screen for the result."
            )

        except Exception as error:

            print("[GMAIL ERROR]", str(error))

            return (
                "Sorry Ram, I couldn't complete "
                "your Gmail request."
            )
