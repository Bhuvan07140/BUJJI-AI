import json
import unicodedata

from tools.whatsapp_web import WhatsAppWebEngine


def normalize(value):

    return "".join(
        c for c in unicodedata.normalize(
            "NFKC", value
        ).casefold()
        if c.isalnum()
    )


engine = WhatsAppWebEngine()

try:

    engine.login()

    page = engine.page

    name = input("Enter contact name: ").strip()

    rows = page.locator(
        "#pane-side [role='row']"
    )

    matches = []

    for row in rows.all():

        if not row.is_visible():
            continue

        titles = row.locator(
            "span[title][dir='auto']"
        )

        if titles.count() != 1:
            continue

        title = titles.first.get_attribute("title")

        if title and normalize(title) == normalize(name):
            matches.append(row)

    print("[MATCHING CHAT ROWS]", len(matches))

    if len(matches) == 1:

        matches[0].click()

        print("[CONTACT] Conversation opened.")

    else:

        print(
            "Please open the intended conversation "
            "manually in the BUJJI Chrome window."
        )

        input("Press Enter after opening the chat...")

    header = page.locator("#main header")

    header.wait_for(
        state="visible",
        timeout=30000
    )

    print("\n=== CALLING CONTROLS ===")

    controls = header.locator(
        "button, [role='button'], [data-icon]"
    ).evaluate_all("""
        elements => elements.map(e => ({
            tag: e.tagName,
            role: e.getAttribute('role'),
            aria_label: e.getAttribute('aria-label'),
            title: e.getAttribute('title'),
            testid: e.getAttribute('data-testid'),
            icon: e.getAttribute('data-icon'),
            visible: e.getClientRects().length > 0,
            disabled: e.disabled === true ||
                e.getAttribute('aria-disabled') === 'true'
        }))
    """)

    print(json.dumps(controls, indent=2))

    print("\nDiagnostic completed.")

except Exception as error:

    print("[ERROR]", str(error))

finally:

    input("\nPress Enter to close browser...")

    engine.close()
