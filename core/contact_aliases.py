from core.personal_memory import PersonalMemory


class ContactAliases:

    def __init__(self):

        self.memory = PersonalMemory()

        print("[CONTACT ALIASES] Ready.")

    def normalize(self, name):

        return " ".join(name.casefold().split())

    def register(self, alias, contact):

        alias = self.normalize(alias)
        contact = contact.strip()

        if not alias or not contact:
            raise ValueError("Alias and contact are required.")

        if len(alias) > 100 or len(contact) > 100:
            raise ValueError("Contact name is too long.")

        self.memory.remember(
            "contact_alias:" + alias,
            contact
        )

        return True

    def resolve(self, name):

        alias = self.normalize(name)

        contact = self.memory.recall(
            "contact_alias:" + alias
        )

        if contact:

            print("[CONTACT ALIAS]", name, "->", contact)

            return contact

        return name

    def remove(self, alias):

        return self.memory.forget(
            "contact_alias:" + self.normalize(alias)
        )

    def list_aliases(self):

        return {
            key.removeprefix("contact_alias:"): value
            for key, value in self.memory.list_facts().items()
            if key.startswith("contact_alias:")
        }
