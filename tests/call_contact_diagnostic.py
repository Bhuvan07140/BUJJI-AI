import json

from tools.whatsapp_web import WhatsAppWebEngine

engine = WhatsAppWebEngine()

try:

    engine.login()

    page = engine.page

    name = input("Enter contact name: ").strip()

    search = page.get_by_role(
        "textbox",
        name="Search or start a new chat",
        exact=True
    )

    search.wait_for(state="visible", timeout=15000)

    search.fill(name)

    page.wait_for_timeout(5000)

    print("\n=== SEARCH RESULTS ===")

    results = page.locator(
        "#pane-side span[title]"
    ).evaluate_all("""
        elements => elements
            .filter(e => e.getClientRects().length > 0)
            .map(e => ({
                title: e.getAttribute("title"),
                tag: e.tagName,
                dir: e.getAttribute("dir"),
                inside_row: !!e.closest("[role='row']")
            }))
    """)

    print(json.dumps(
        results,
        indent=2,
        ensure_ascii=False
    ))

    print("\n=== ROW COUNT ===")

    print(page.locator(
        "#pane-side [role='row']"
    ).count())

    print("\nCheck the visible WhatsApp search results.")

    input("Press Enter to close browser...")

finally:

    engine.close()
