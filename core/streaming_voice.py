import queue
import threading
import time

from core.streaming_intelligence import StreamingIntelligence
from core.sentence_buffer import SentenceBuffer


class StreamingVoice:

    def __init__(self, speak):

        self.speak = speak
        self.engine = StreamingIntelligence()

        print("[STREAMING VOICE] Ready.")

    def respond(self, messages, emotion="calm"):

        speech_queue = queue.Queue()
        buffer = SentenceBuffer()
        errors = []
        generated = []
        started = time.perf_counter()

        def playback():

            first = True

            while True:

                sentence = speech_queue.get()

                try:

                    if sentence is None:
                        return

                    if errors:
                        continue

                    if first:

                        print(
                            "[FIRST SPEECH REQUEST]",
                            round(
                                time.perf_counter() - started,
                                3
                            ),
                            "seconds"
                        )

                        first = False

                    print("[SPEAKING]", sentence)

                    self.speak(sentence, emotion)

                except Exception as error:

                    errors.append(str(error))

                    print("[VOICE ERROR]", str(error))

                finally:

                    speech_queue.task_done()

        worker = threading.Thread(
            target=playback,
            daemon=True
        )

        worker.start()

        generation_error = None

        try:

            for token in self.engine.generate(messages):

                generated.append(token)

                for sentence in buffer.add(token):

                    speech_queue.put(sentence)

            remaining = buffer.flush()

            if remaining:
                speech_queue.put(remaining)

        except Exception as error:

            generation_error = str(error)

            print("[STREAM ERROR]", generation_error)

        finally:

            speech_queue.put(None)

            speech_queue.join()
            worker.join()

        answer = "".join(generated).strip()

        elapsed = round(
            time.perf_counter() - started,
            3
        )

        print("[STREAMING VOICE TOTAL]", elapsed)

        return {
            "success": (
                bool(answer)
                and generation_error is None
                and not errors
            ),
            "answer": answer,
            "generation_error": generation_error,
            "voice_errors": errors,
            "duration_seconds": elapsed
        }
