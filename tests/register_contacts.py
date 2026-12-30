from core.contact_aliases import ContactAliases

aliases = ContactAliases()

print("\n=== BUJJI CONTACT REGISTRATION ===")

while True:

    alias = input(
        "\nEnter nickname or exit: "
    ).strip()

    if alias.casefold() == "exit":
        break

    contact = input(
        "Enter exact saved WhatsApp contact name: "
    ).strip()

    print("Nickname:", alias)
    print("Saved contact:", contact)

    approval = input(
        "Save this mapping? [y/N]: "
    ).strip().casefold()

    if approval == "y":

        aliases.register(alias, contact)

        print("[SAVED] Contact alias registered.")

print("\n=== REGISTERED CONTACT ALIASES ===")

for alias, contact in aliases.list_aliases().items():
    print(alias, "->", contact)
