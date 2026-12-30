from tools.whatsapp_web import WhatsAppWebEngine
import json

engine = WhatsAppWebEngine()

try:

    engine.login()

    page = engine.page

    page.wait_for_timeout(3000)

    print("\n=== WHATSAPP INTERFACE DIAGNOSTIC ===")

    print("Page title:", page.title())

    print("\n=== EDITABLE ELEMENTS ===")

    elements = page.locator(
        "[contenteditable='true'], input, [role='textbox'], [role='searchbox']"
    ).evaluate_all("""
        elements => elements.map(e => ({
            tag: e.tagName,
            id: e.id,
            role: e.getAttribute('role'),
            aria_label: e.getAttribute('aria-label'),
            placeholder: e.getAttribute('placeholder'),
            data_tab: e.getAttribute('data-tab'),
            data_testid: e.getAttribute('data-testid'),
            contenteditable: e.getAttribute('contenteditable'),
            visible: e.getClientRects().length > 0,
            inside_side: !!e.closest('#side'),
            inside_main: !!e.closest('#main')
        }))
    """)

    print(json.dumps(elements, indent=2))

    print("\n=== SEARCH CONTROLS ===")

    controls = page.locator(
        "[aria-label*='Search' i], [title*='Search' i]"
    ).evaluate_all("""
        elements => elements.map(e => ({
            tag: e.tagName,
            role: e.getAttribute('role'),
            aria_label: e.getAttribute('aria-label'),
            title: e.getAttribute('title'),
            visible: e.getClientRects().length > 0
        }))
    """)

    print(json.dumps(controls, indent=2))

    print("\nDiagnostic completed.")

    input("\nPress Enter to close the browser...")

finally:

    engine.close()
