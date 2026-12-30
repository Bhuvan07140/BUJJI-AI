from tools.whatsapp_web import WhatsAppWebEngine


class WhatsAppContactDiscovery:

    def __init__(self):

        self.engine = WhatsAppWebEngine()

    def find_contact(self, name):

        try:

            name = name.strip()

            if not name or len(name) > 100:
                raise ValueError("Invalid contact name.")

            self.engine.login()

            page = self.engine.page

            search = page.get_by_role(
                "textbox",
                name="Search or start a new chat",
                exact=True
            )

            search.first.wait_for(
                state="visible",
                timeout=15000
            )

            if search.count() != 1:
                raise RuntimeError(
                    "WhatsApp search field is ambiguous."
                )

            search.fill(name)

            page.wait_for_timeout(2000)

            results = page.locator(
                "#pane-side span[title]"
            ).evaluate_all("""
                elements => elements
                    .filter(e => e.getClientRects().length)
                    .map(e => e.getAttribute('title'))
            """)

            names = list(dict.fromkeys(
                item.strip()
                for item in results
                if item and item.strip()
            ))

            matches = [
                item for item in names
                if name.casefold() in item.casefold()
            ]

            import unicodedata

            def normalize(value):

                value = unicodedata.normalize(
                    "NFKC", value
                ).casefold()

                return " ".join(
                    "".join(
                        char for char in value
                        if char.isalnum() or char.isspace()
                    ).split()
                )

            exact = [
                item for item in matches
                if normalize(item) == normalize(name)
            ]

            matches = exact + [
                item for item in matches
                if item not in exact
            ]

            return {
                "success": True,
                "query": name,
                "matches": matches[:20],
                "exact_matches": exact,
                "count": len(matches),
                "recipient_verified": False
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def close(self):

        self.engine.close()
