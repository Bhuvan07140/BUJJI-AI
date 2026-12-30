import time
import queue
from collections import deque

import numpy as np
import sounddevice as sd
import speech_recognition as sr


class AdaptiveListener:

    def __init__(self):

        self.sample_rate = 16000
        self.block_duration = 0.1
        self.block_size = 1600

        self.silence_duration = 0.8
        self.start_timeout = 8
        self.max_duration = 15

        self.recognizer = sr.Recognizer()
        self.recognizer.operation_timeout = 8

        self.language = "en-IN"
        self.threshold = 200

    def energy(self, audio):

        samples = np.frombuffer(
            audio,
            dtype=np.int16
        ).astype(np.float32)

        return float(
            np.sqrt(np.mean(samples ** 2))
        )

    def listen(self, cancel=None):

        # Allow speaker audio to settle before opening microphone.
        cancelled = cancel or (lambda: False)
        stopped = {"success": False, "error": "Listening cancelled."}
        if cancelled():
            return stopped
        time.sleep(0.25)



        frames = []
        pre_roll = deque(maxlen=10)

        speech_started = False
        speech_time = 0
        silence = 0
        consecutive_voice = 0

        audio_queue = queue.Queue(maxsize=30)

        def callback(indata, frames, time_info, status):
            try:
                audio_queue.put_nowait(bytes(indata))
            except queue.Full:
                pass

        def read_block():
            deadline = time.monotonic() + 2
            while not cancelled():
                try:
                    return audio_queue.get(timeout=0.1)
                except queue.Empty:
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Microphone stopped delivering audio.")
            raise InterruptedError("Listening cancelled.")

        try:

            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=self.block_size,
                channels=1,
                dtype="int16",
                callback=callback
            ):


                print("[MIC] Remain silent for calibration.")

                noise = []

                for _ in range(6):

                    data = read_block()

                    noise.append(
                        self.energy(bytes(data))
                    )

                background = float(
                    np.percentile(noise, 30)
                )

                self.threshold = min(6000, max(150, background * 1.5))
                if background > 4000:
                    print("[MIC] High background noise; check input gain.")
                    return {"success": False, "error": "Background noise too high. Reduce microphone gain or background noise."}

                self.calibrated = True

                print("[MIC] Background RMS:", round(background))


                print(
                    "[MIC] Energy threshold:",
                    round(self.threshold)
                )

                print("[LISTENING] Speak naturally...")

                started = time.monotonic()

                while True:

                    data = read_block()

                    audio = bytes(data)
                    level = self.energy(audio)

                    if not speech_started:

                        pre_roll.append(audio)

                        if level > self.threshold:
                            consecutive_voice += 1
                        else:
                            consecutive_voice = 0

                        if consecutive_voice >= 2:

                            speech_started = True
                            speech_time = time.monotonic()

                            frames.extend(pre_roll)

                            print("[MIC] Speech detected.")

                        elif (
                            time.monotonic() - started
                            > self.start_timeout
                        ):

                            return {
                                "success": False,
                                "error": "No speech detected."
                            }

                    else:

                        frames.append(audio)

                        if level < self.threshold:

                            silence += self.block_duration

                        else:

                            silence = 0

                        if silence >= self.silence_duration:

                            print("[MIC] Speech completed.")
                            break

                        if (
                            time.monotonic() - speech_time
                            >= self.max_duration
                        ):

                            print("[MIC] Maximum duration reached.")
                            break

            if cancelled():
                return stopped

            audio_data = sr.AudioData(
                b"".join(frames),
                self.sample_rate,
                2
            )

            print("[SPEECH] Understanding...")

            text = self.recognizer.recognize_google(
                audio_data,
                language=self.language
            )

            if cancelled():
                return stopped

            return {
                "success": True,
                "text": text
            }

        except InterruptedError:
            return stopped

        except sr.UnknownValueError:

            return {
                "success": False,
                "error": "Speech could not be understood."
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
