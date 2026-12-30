import re

from proactive.daily_briefing import DailyBriefing


class BriefingIntelligence:

    def __init__(self):

        self.engine = DailyBriefing()

        print("[BRIEFING INTELLIGENCE] Ready.")

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )

        text = " ".join(text.split())

        try:

            if text in {
                "good morning",
                "good morning bujji",
                "morning briefing",
                "give me my morning briefing"
            }:

                return self.engine.briefing("morning")

            if text in {
                "good evening",
                "good evening bujji",
                "evening briefing",
                "summarize my day",
                "give me my evening briefing"
            }:

                return self.engine.briefing("evening")

            if text in {
                "daily briefing",
                "give me my daily briefing",
                "give me a briefing",
                "brief me",
                "daily summary"
            }:

                return self.engine.briefing()

            if text in {
                "what is my schedule today",
                "what is my plan today",
                "what are my upcoming tasks",
                "show today's agenda",
                "show my agenda",
                "what should i do today"
            }:

                items = self.engine.agenda()

                self.engine.print_agenda(items)

                return (
                    f"Ram, you have {len(items)} "
                    "upcoming agenda entries today. "
                    "The details are in the terminal."
                )

            if text in {
                "what is my plan for tomorrow",
                "what is my schedule tomorrow",
                "show tomorrow's agenda",
                "show tomorrow schedule"
            }:

                items = self.engine.agenda(1)

                self.engine.print_agenda(items)

                return (
                    f"Ram, I found {len(items)} "
                    "agenda entries for tomorrow. "
                    "The details are in the terminal."
                )

            return None

        except Exception as error:

            print("[BRIEFING ERROR]", str(error))

            return (
                "Sorry Ram, I couldn't prepare "
                "your briefing."
            )
