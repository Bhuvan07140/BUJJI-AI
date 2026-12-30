import asyncio
from concurrent.futures import ThreadPoolExecutor
import tempfile
import time
from pathlib import Path

import edge_tts
import pygame


EMOTIONS = {
    "happy": ("+18Hz", "+5%", "+5%"),
    "caring": ("+3Hz", "-12%", "-8%"),
    "excited": ("+25Hz", "+12%", "+10%"),
    "gentle": ("-8Hz", "-15%", "-10%"),
    "playful": ("+20Hz", "+8%", "+0%"),
    "serious": ("-5Hz", "-5%", "+0%"),
    "calm": ("+0Hz", "-10%", "-5%"),
    "concerned": ("+2Hz", "-5%", "+5%"),
    "neutral": ("+12Hz", "-5%", "+0%")
}


class EmotionalVoice:

    def __init__(self):

        self.voice = "en-IN-NeerjaNeural"
        self.enabled = True
        self.emotion = "neutral"

    async def generate(self, text, path, emotion):

        pitch, rate, volume = EMOTIONS[emotion]

        speech = edge_tts.Communicate(
            text=text,
            voice=self.voice,
            pitch=pitch,
            rate=rate,
            volume=volume
        )

        await speech.save(str(path))

    def speak(self, text, emotion="neutral"):

        if not self.enabled:
            return {"success": False, "error": "Voice disabled."}

        if not isinstance(text, str) or not text.strip():
            return {"success": False, "error": "Empty speech text."}

        if emotion not in EMOTIONS:
            emotion = "neutral"

        self.emotion = emotion

        try:

            with tempfile.TemporaryDirectory() as folder:

                path = Path(folder) / "speech.mp3"

                print("[VOICE EMOTION]", emotion)

                # Isolate speech synthesis from browser event loops.

                def generate_in_worker():

                    asyncio.run(
                        self.generate(text, path, emotion)
                    )

                with ThreadPoolExecutor(max_workers=1) as pool:

                    future = pool.submit(generate_in_worker)
                    future.result()

                if not pygame.mixer.get_init():
                    pygame.mixer.init()

                pygame.mixer.music.load(str(path))

                try:

                    pygame.mixer.music.play()

                    while pygame.mixer.music.get_busy():
                        time.sleep(0.05)

                finally:

                    pygame.mixer.music.stop()
                    pygame.mixer.music.unload()

            return {
                "success": True,
                "emotion": emotion,
                "voice": self.voice
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
