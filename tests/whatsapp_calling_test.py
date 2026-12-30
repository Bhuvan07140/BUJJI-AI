from tools.whatsapp_calling import WhatsAppCallEngine

caller = WhatsAppCallEngine()

try:

    name = input("Enter contact name: ")

    call_type = input(
        "Enter call type (voice/video): "
    ).strip().lower()

    result = caller.start_call(
        name,
        call_type
    )

    print("\n=== BUJJI CALL RESULT ===")
    print(result)

    print(
        "\nKeep this program running during the call."
    )

    input(
        "End the call manually, then press Enter..."
    )

finally:

    caller.close()
