import json
import urllib.request
import time

from PySide6.QtCore import QObject, Signal, Slot
from core.fast_response import FastResponse


class PremiumAIWorker(QObject):

    token = Signal(str)
    completed = Signal(str)
    failed = Signal(str)
    finished = Signal()

    def __init__(self, command, history):

        super().__init__()

        self.command = command
        self.history = history[-12:]

    @Slot()
    def run(self):

        started = time.perf_counter()

        try:

            fast = FastResponse()
            reply = fast.handle(self.command)

            if reply is not None:

                self.token.emit(reply)
                self.completed.emit(reply)
                return

            messages = [{
                "role": "system",
                "content": (
                    "You are BUJJI, a personal AI assistant "
                    "developed by Ram. Be friendly, natural "
                    "and concise. Avoid unnecessary follow-up "
                    "questions. Never invent personal facts. "
                    "This interface supports conversation only. "
                    "Do not claim to execute external actions."
                )
            }]

            messages.extend(self.history)

            messages.append({
                "role": "user",
                "content": self.command
            })

            payload = {
                "model": "llama3.2:3b",
                "messages": messages,
                "stream": True,
                "keep_alive": "15m",
                "options": {
                    "temperature": 0.4,
                    "num_predict": 200,
                    "num_ctx": 4096
                }
            }

            request = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json"
                }
            )

            parts = []
            finished = False

            with urllib.request.urlopen(
                request, timeout=90
            ) as response:

                for line in response:

                    if not line.strip():
                        continue

                    result = json.loads(line)

                    if result.get("error"):
                        raise RuntimeError(result["error"])

                    content = result.get(
                        "message", {}
                    ).get("content", "")

                    if content:

                        parts.append(content)
                        self.token.emit(content)

                    if result.get("done"):

                        finished = True
                        break

            answer = "".join(parts).strip()

            if not finished or not answer:
                raise RuntimeError(
                    "Incomplete AI response."
                )

            self.completed.emit(answer)

        except Exception as error:

            self.failed.emit(str(error))

        finally:

            print(
                "[PREMIUM RESPONSE TIME]",
                round(time.perf_counter() - started, 3),
                "seconds"
            )

            self.finished.emit()
