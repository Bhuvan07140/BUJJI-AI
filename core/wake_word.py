import json
import queue
import re
from pathlib import Path

import sounddevice as sd

from vosk import Model, KaldiRecognizer, SetLogLevel


class WakeWordEngine:

    def __init__(self):

        SetLogLevel(-1)

        self.model_path = (
            Path(__file__).resolve().parents[1]
            / "models"
            / "vosk-model-small-en-in-0.4"
        )

        if not self.model_path.exists():
            raise RuntimeError(
                "Offline speech model not found."
            )

        print("[WAKE WORD] Loading offline model...")

        self.model = Model(str(self.model_path))

        self.sample_rate = 16000

        self.phrases = {
            "hey bujji",
            "hi bujji",
            "hey budgie",
            "hi budgie",
            "hey buji",
            "hey booji"
        }


        self.phrases.update({
            "hey buddy",
            "hi buddy"
        })

        print("[WAKE WORD] Offline recognition ready.")

    def matches(self, text):

        text = re.sub(
            r"[^a-z\s]",
            "",
            text.casefold()
        )

        text = " ".join(text.split())

        return text in self.phrases

    def wait_for_wake_word(self, cancel=None):

        cancelled = cancel or (lambda: False)
        if cancelled():
            return False

        audio_queue = queue.Queue(maxsize=20)

        recognizer = KaldiRecognizer(
            self.model,
            self.sample_rate,
            json.dumps([
                "hey budgie",
                "hi budgie",
                "hey buddy",
                "hi buddy",
                "[unk]"
            ])
        )

        recognizer.SetWords(True)

        def callback(indata, frames, time_info, status):

            try:
                audio_queue.put_nowait(bytes(indata))
            except queue.Full:
                pass

        print("\n[STANDBY] Say Hey Bujji...")

        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=4000,
            dtype="int16",
            channels=1,
            callback=callback
        ):

            while not cancelled():

                try:
                    data = audio_queue.get(timeout=0.1)
                except queue.Empty:
                    continue
                if cancelled():
                    return False

                if recognizer.AcceptWaveform(data):

                    result = json.loads(
                        recognizer.Result()
                    )

                    text = result.get("text", "")

                    if text:

                        print("[HEARD]", text)

                    if self.matches(text):

                        print("[WAKE WORD] Activated!")

                        return True

        return False
