
from groq import Groq, RateLimitError, APIError
from dotenv import load_dotenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

client = Groq(
    max_retries=0,
    timeout=20.0
)

MODEL = "openai/gpt-oss-20b"


def show_limits(headers):

    print("\nRATE LIMIT INFORMATION")
    print("-" * 45)

    for key, value in headers.items():

        if "ratelimit" in key.lower() or key.lower() == "retry-after":

            print(f"{key}: {value}")


print("=" * 45)
print("BUJJI GROQ API DIAGNOSTIC")
print("=" * 45)
print("Model:", MODEL)

try:

    response = client.chat.completions.with_raw_response.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": "Say hello in one sentence."
            }
        ],
        max_completion_tokens=256
    )

    result = response.parse()

    print("\nAPI STATUS: SUCCESS")
    print("Response:", result.choices[0].message.content)

    if result.usage:

        print("Input tokens:", result.usage.prompt_tokens)
        print("Output tokens:", result.usage.completion_tokens)
        print("Total tokens:", result.usage.total_tokens)

    show_limits(response.headers)

except RateLimitError as error:

    print("\nAPI STATUS: RATE LIMITED")
    print("Error:", error.message)

    show_limits(error.response.headers)

except APIError as error:

    print("\nAPI STATUS: ERROR")
    print("Error type:", type(error).__name__)
    print("Details:", error.message)

print("\nDiagnostic completed.")
