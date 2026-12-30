
import os
import psutil

from core.brain import BujjiBrain


def show_performance():

    process = psutil.Process(os.getpid())

    ram_mb = process.memory_info().rss / 1024**2

    print(f"[BUJJI RAM] {ram_mb:.2f} MB")


def main():

    print("=" * 50)
    print("                 BUJJI AI")
    print("               VERSION 1.0")
    print("             Developed by Ram")
    print("=" * 50)

    brain = BujjiBrain()

    show_performance()

    print("\nBujji: Hi Ram! Ready when you are.")
    print("Type /exit to close.")
    print("Type /stats to check memory usage.")

    while True:

        try:

            message = input("\nRam: ").strip()

            if message == "/exit":
                print("Bujji: See you later, Ram!")
                break

            if message == "/stats":
                show_performance()
                continue

            if message == "/clear":
                brain.clear_history()
                print("Conversation cleared.")
                continue

            if not message:
                continue

            brain.respond(message)

            show_performance()

        except (KeyboardInterrupt, EOFError):

            print("\nBujji: See you later, Ram!")
            break


if __name__ == "__main__":
    main()
