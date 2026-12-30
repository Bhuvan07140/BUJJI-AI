import time
import queue

import numpy as np
import sounddevice as sd
import speech_recognition as sr


class SpeechEngine:

    def __init__(self):

        self.recognizer = sr.Recognizer()
        self.recognizer.operation_timeout = 15

        self.sample_rate = 16000
        self.language = "en-IN"

    def listen(self, duration=5):

        try:

            duration = max(1, min(float(duration), 15))

            print("[MICROPHONE] Listening...")
            print("Speak now, Ram.")

            started = time.perf_counter()

            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16"
            )

            sd.wait()

            samples = recording.astype(np.float32)

            rms = float(
                np.sqrt(np.mean(samples ** 2))
            )

            if rms < 30:

                return {
                    "success": False,
                    "error": "No clear speech detected."
                }

            audio = sr.AudioData(
                recording.tobytes(),
                self.sample_rate,
                2
            )

            print("[SPEECH] Understanding your voice...")

            text = self.recognizer.recognize_google(
                audio,
                language=self.language
            )

            return {
                "success": True,
                "text": text,
                "language": self.language,
                "time": round(
                    time.perf_counter() - started,
                    2
                )
            }

        except sr.UnknownValueError:

            return {
                "success": False,
                "error": "I couldn't understand your speech."
            }

        except sr.RequestError as error:

            return {
                "success": False,
                "error": "Speech service unavailable: " + str(error)
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
