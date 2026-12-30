
import json
import time
import psutil
import urllib.request

MODEL = "llama3.2:3b"
URL = "http://localhost:11434/api/chat"

TESTS = [
    "Who are you and who created you?",
    "Explain artificial intelligence in two sentences.",
    "What is 25 multiplied by 16?",
    "Explain machine learning in Telugu.",
    "I need to do some calculations. Which Windows application should I open?"
]

SYSTEM_PROMPT = """
You are Bujji, a female personal AI assistant
developed and owned by Ram.

Never address Ram as sir.
Understand English and Telugu.
Keep answers concise and natural.
Do not claim to execute computer actions.
"""


def memory_status():

    memory = psutil.virtual_memory()

    return {
        "used_gb": round(memory.used / 1024**3, 2),
        "available_gb": round(
            memory.available / 1024**3, 2
        ),
        "percent": memory.percent
    }


def benchmark(prompt):

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": True,
        "keep_alive": "2m",
        "options": {
            "num_ctx": 2048,
            "num_thread": 4,
            "num_predict": 160,
            "temperature": 0.2
        }
    }

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        }
    )

    started = time.perf_counter()
    first_token = None
    final = {}

    print("\nRam:", prompt)
    print("Bujji: ", end="", flush=True)

    with urllib.request.urlopen(
        request,
        timeout=120
    ) as response:

        for line in response:

            result = json.loads(line)

            text = result.get(
                "message", {}
            ).get("content", "")

            if text:

                if first_token is None:
                    first_token = time.perf_counter()

                print(text, end="", flush=True)

            if result.get("done"):
                final = result

    print()

    elapsed = time.perf_counter() - started

    if first_token is not None:

        print(
            f"First response: "
            f"{first_token - started:.2f}s"
        )

    print(f"Total time: {elapsed:.2f}s")

    tokens = final.get("eval_count", 0)

    duration = final.get(
        "eval_duration", 0
    ) / 1e9

    if duration > 0:

        print(
            f"Generation speed: "
            f"{tokens / duration:.2f} tokens/sec"
        )

    print(
        "Model loading time:",
        round(final.get("load_duration", 0) / 1e9, 2),
        "seconds"
    )

    print("System memory:", memory_status())

    print("-" * 50)


def main():

    print("=" * 50)
    print("BUJJI LOCAL AI BENCHMARK")
    print("Model:", MODEL)
    print("=" * 50)

    print("Initial memory:", memory_status())

    try:

        for prompt in TESTS:
            benchmark(prompt)

    except Exception as error:

        print("\nBenchmark error:", error)

    print("\nBenchmark completed.")
    print("Run ollama ps and nvidia-smi now.")


if __name__ == "__main__":
    main()
