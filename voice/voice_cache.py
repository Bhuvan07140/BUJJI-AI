import hashlib
import json

from pathlib import Path


class VoiceCache:

    def __init__(self):

        self.directory = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "voice_cache"
        )

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.allowed = {
            "hello ram!",
            "hi ram!",
            "yes ram, i'm here.",
            "yes ram! i am listening.",
            "i was developed by you, ram.",
            "i was developed by ram.",
            "my name is bujji.",
            "you're welcome, ram!",
            "you're welcome!",
            "anytime, ram.",
            "all ready, ram!",
            "thank you, ram!",
            "glad that helped, ram!",
            "i'm ready to assist you, ram."
        }

        print("[VOICE CACHE] Ready.")

    def cacheable(self, text):

        return text.strip().casefold() in self.allowed

    def path_for(
        self,
        text,
        voice,
        rate="+0%",
        pitch="+0Hz",
        volume="+0%"
    ):

        settings = {
            "text": text,
            "voice": voice,
            "rate": rate,
            "pitch": pitch,
            "volume": volume
        }

        key = hashlib.sha256(
            json.dumps(
                settings,
                sort_keys=True,
                ensure_ascii=False
            ).encode("utf-8")
        ).hexdigest()

        return self.directory / (key + ".mp3")

    def valid(self, path):

        path = Path(path)

        return (
            path.is_file()
            and path.stat().st_size > 128
        )

    def statistics(self):

        files = list(self.directory.glob("*.mp3"))

        return {
            "cached_responses": len(files),
            "size_mb": round(
                sum(f.stat().st_size for f in files)
                / 1024**2, 3
            )
        }
