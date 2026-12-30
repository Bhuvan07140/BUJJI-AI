from tools.whatsapp_web import WhatsAppWebEngine
import json

engine = WhatsAppWebEngine()

try:

    engine.login()

    page = engine.page

    input(
        "\nOpen Amma's conversation in WhatsApp Web "
        "and press Enter here..."
    )

    print("\n=== MESSAGE VERIFICATION DIAGNOSTIC ===")

    selectors = [
        "#main .message-out",
        "#main .message-in",
        "#main [data-id]",
        "#main [data-id^='true_']",
        "#main [data-testid='msg-container']",
        "#main [data-testid='msg-check']",
        "#main [data-testid='msg-dblcheck']",
        "#main [data-icon='msg-check']",
        "#main [data-icon='msg-dblcheck']",
        "#main footer [contenteditable='true']"
    ]

    for selector in selectors:

        print(
            selector,
            "=>",
            page.locator(selector).count()
        )

    print("\n=== HELLO MESSAGE STRUCTURE ===")

    messages = page.get_by_text(
        "Hello",
        exact=True
    )

    structures = messages.evaluate_all("""
        elements => elements.slice(-5).map(e => {
            let result = [];
            let node = e;

            for (let i = 0; i < 7 && node; i++) {

                const id = node.getAttribute('data-id') || '';

                result.push({
                    tag: node.tagName,
                    class_name: node.getAttribute('class'),
                    role: node.getAttribute('role'),
                    testid: node.getAttribute('data-testid'),
                    outgoing_id: id.startsWith('true_'),
                    incoming_id: id.startsWith('false_'),
                    visible: node.getClientRects().length > 0
                });

                node = node.parentElement;
            }

            return result;
        })
    """)

    print(json.dumps(structures, indent=2))

    print("\nDiagnostic completed.")

    input("\nPress Enter to close the browser...")

finally:

    engine.close()
