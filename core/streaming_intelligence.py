import json
import time
import urllib.request


class StreamingIntelligence:

    def __init__(self, model="llama3.2:3b"):

        self.model = model
        self.url = "http://127.0.0.1:11434/api/chat"

        print("[STREAMING AI] Ready.")

    def generate(self, messages):

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "keep_alive": "15m",
            "options": {
                "temperature": 0.4,
                "num_predict": 180
            }
        }

        request = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            }
        )

        started = time.perf_counter()
        first_token = True

        with urllib.request.urlopen(
            request, timeout=120
        ) as response:

            for line in response:

                if not line.strip():
                    continue

                result = json.loads(line)

                if result.get("error"):
                    raise RuntimeError(result["error"])

                token = result.get(
                    "message", {}
                ).get("content", "")

                if token:

                    if first_token:

                        print(
                            "\n[FIRST TOKEN TIME]",
                            round(
                                time.perf_counter() - started,
                                3
                            ),
                            "seconds"
                        )

                        first_token = False

                    yield token

                if result.get("done"):
                    break

        print(
            "\n[STREAM TOTAL TIME]",
            round(time.perf_counter() - started, 3),
            "seconds"
        )
