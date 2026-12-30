
import json
import time
import urllib.request

MODEL = "qwen3:4b"
URL = "http://127.0.0.1:11434/api/chat"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Launch a Windows application.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "enum": [
                            "calculator",
                            "notepad",
                            "chrome"
                        ]
                    }
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_datetime",
            "description": "Get actual current date and time.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_files",
            "description": "Find files in a specified folder.",
            "parameters": {
                "type": "object",
                "properties": {
                    "extension": {"type": "string"},
                    "location": {"type": "string"},
                    "limit": {"type": "integer"}
                },
                "required": [
                    "extension",
                    "location",
                    "limit"
                ]
            }
        }
    }
]

SYSTEM = """
You are Bujji, a friendly female AI companion
created and owned by Ram.

Never call Ram sir.
Respond naturally in English.

Use tools only when actual computer actions
or current information are requested.

For ordinary questions, answer directly.

For multiple requested actions, select all
necessary tools.

Use correct argument types.
Never invent tool names, file IDs or results.
"""

TESTS = [
    (
        "Who created you?",
        []
    ),
    (
        "Explain artificial intelligence briefly.",
        []
    ),
    (
        "I need to do some calculations.",
        ["open_application"]
    ),
    (
        "Could you start Notepad?",
        ["open_application"]
    ),
    (
        "Open Chrome and tell me the current time.",
        ["open_application", "get_datetime"]
    ),
    (
        "Find my latest three PDFs in Downloads.",
        ["find_files"]
    )
]


def test_agent(prompt, expected):

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt}
        ],
        "tools": TOOLS,
        "stream": False,
        "think": False,
        "keep_alive": "2m",
        "options": {
            "num_ctx": 4096,
            "num_thread": 4,
            "num_predict": 256,
            "temperature": 0
        }
    }

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    started = time.perf_counter()

    with urllib.request.urlopen(
        request, timeout=120
    ) as response:

        result = json.loads(response.read())

    elapsed = time.perf_counter() - started

    message = result.get("message", {})
    calls = message.get("tool_calls", [])

    actual = []
    valid = True

    print("\nREQUEST:", prompt)
    print("EXPECTED TOOLS:", expected)

    for call in calls:

        function = call.get("function", {})
        name = function.get("name")
        args = function.get("arguments", {})

        actual.append(name)

        print("TOOL:", name)
        print("ARGUMENTS:", args)

        if not isinstance(args, dict):
            valid = False
            continue

        if name == "find_files":

            if type(args.get("limit")) is not int:
                valid = False

            if args.get("limit") != 3:
                valid = False

            if args.get("extension") not in [
                "pdf", ".pdf"
            ]:
                valid = False

            if str(args.get("location")).lower() != "downloads":
                valid = False

        elif name == "open_application":

            app = args.get("name")

            if "calculations" in prompt:
                valid = valid and app == "calculator"

            elif "Notepad" in prompt:
                valid = valid and app == "notepad"

            elif "Chrome" in prompt:
                valid = valid and app == "chrome"

        elif name == "get_datetime":

            valid = valid and not args

        else:
            valid = False

    text = message.get("content") or ""

    if text:
        print("RESPONSE:", text)

    if not expected:

        if not text.strip():
            valid = False

        if text.strip().startswith("{"):
            valid = False

        if "Who created" in prompt:
            valid = valid and "ram" in text.lower()

    passed = sorted(actual) == sorted(expected) and valid

    print("TIME:", round(elapsed, 2), "seconds")
    print("RESULT:", "PASS" if passed else "FAIL")
    print("-" * 50)

    return passed


def main():

    print("=" * 50)
    print("BUJJI LOCAL AGENT BENCHMARK")
    print("MODEL:", MODEL)
    print("=" * 50)

    passed = 0

    for prompt, expected in TESTS:

        try:

            if test_agent(prompt, expected):
                passed += 1

        except Exception as error:

            print("ERROR:", error)

    print("\nFINAL RESULTS")
    print("Passed:", passed)
    print("Failed:", len(TESTS) - passed)
    print(
        "Accuracy:",
        round(passed / len(TESTS) * 100, 2),
        "%"
    )


if __name__ == "__main__":
    main()
