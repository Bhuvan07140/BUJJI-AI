from tools.whatsapp_name_sender import WhatsAppNameSender

sender = WhatsAppNameSender()

try:

    name = input("Enter contact name: ")

    message = input("Enter message: ")

    result = sender.send_by_name(
        name,
        message
    )

    print("\n=== WHATSAPP RESULT ===")
    print(result)

    input("\nPress Enter to finish...")

finally:

    sender.close()
