from tools.whatsapp_web import WhatsAppWebEngine

whatsapp = WhatsAppWebEngine()

try:

    number = input(
        "Enter your own WhatsApp number with country code: "
    )

    result = whatsapp.send_message(
        number,
        "Hello Ram! This is the first WhatsApp message sent by BUJJI AI."
    )

    print("\n=== WHATSAPP RESULT ===")
    print(result)

    input("\nCheck WhatsApp and press Enter to finish...")

finally:

    whatsapp.close()
