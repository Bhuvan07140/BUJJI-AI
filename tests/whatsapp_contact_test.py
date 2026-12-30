from tools.whatsapp_contacts import WhatsAppContactDiscovery

contacts = WhatsAppContactDiscovery()

try:

    name = input("Enter a WhatsApp contact name: ")

    result = contacts.find_contact(name)

    print("\n=== CONTACT DISCOVERY ===")
    print(result)

    input("\nPress Enter to finish...")

finally:

    contacts.close()
