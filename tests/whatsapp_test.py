from core.whatsapp_engine import WhatsAppEngine

whatsapp = WhatsAppEngine()

number = input(
    "Enter your WhatsApp number with country code: "
)

result = whatsapp.select_recipient(number)

print(result)

if result.get("success"):

    print(whatsapp.prepare_message(
        "Hello Ram! This is a test message prepared by BUJJI AI."
    ))

    print(whatsapp.preview())

    print(whatsapp.open_chat())
