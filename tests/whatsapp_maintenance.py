from tools.whatsapp_web import WhatsAppWebEngine

engine = WhatsAppWebEngine()

try:

    engine.login()

    print("\n=== BUJJI WHATSAPP MAINTENANCE ===")
    print("1. Open Amma's conversation.")
    print("2. Review the unsent draft.")
    print("3. Delete it if no longer needed.")
    print("4. Do not send the message.")

    input("\nPress Enter after clearing the draft...")

finally:

    engine.close()

print("WhatsApp maintenance completed.")
