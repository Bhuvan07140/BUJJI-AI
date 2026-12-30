import re

from core.music_engine import MusicEngine


class MusicIntelligence:

    def __init__(self):

        self.engine = MusicEngine()

        print("[MUSIC] Music intelligence ready.")

    def handle(self, request):

        text = request.strip().rstrip(".!?")

        normalized = text.casefold()

        controls = {
            "pause music": "pause",
            "pause song": "pause",
            "resume music": "resume",
            "resume song": "resume",
            "stop music": "stop",
            "stop song": "stop",
            "mute music": "mute",
            "unmute music": "unmute",
            "what song is playing": "status"
        }

        if normalized in controls:

            action = controls[normalized]

            result = self.engine.control(action)

            print("[MUSIC RESULT]", result)

            if not result.get("success"):

                return (
                    "Sorry Ram, I couldn't verify "
                    "that music operation."
                )

            if action == "status":

                state = result["state"]

                status = (
                    "Paused" if state["paused"]
                    else "Playing"
                )

                return status + ": " + result["title"]

            replies = {
                "pause": "Music paused, Ram.",
                "resume": "Music resumed, Ram.",
                "stop": "Music stopped, Ram.",
                "mute": "Music muted.",
                "unmute": "Sound restored."
            }

            return replies[action]

        match = re.fullmatch(
            r"(?:open youtube and\s+)?play\s+(.+)",
            text,
            flags=re.IGNORECASE
        )

        if not match:
            return None

        query = match.group(1).strip()

        explicit_youtube = normalized.startswith(
            "open youtube and play "
        )

        music_request = re.search(
            r"\b(song|songs|music|soundtrack)\b",
            query,
            flags=re.IGNORECASE
        )

        if not explicit_youtube and not music_request:
            return None

        result = self.engine.play(query)

        print("[MUSIC RESULT]", result)

        if not result.get("success"):

            return (
                "Sorry Ram, I couldn't find or play "
                "a sufficiently matching song."
            )

        if result.get("playing"):

            return (
                "Enjoy your music, Ram! Playing "
                + result["title"]
            )

        if result.get("warning"):

            return (
                "I opened your selected song, Ram. "
                + result["warning"]
            )

        return (
            "I opened the selected song, Ram, "
            "but playback is not verified."
        )
