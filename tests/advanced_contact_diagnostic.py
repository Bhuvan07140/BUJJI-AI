import json

from tools.whatsapp_web import WhatsAppWebEngine

engine = WhatsAppWebEngine()

try:

    engine.login()

    page = engine.page

    search = page.get_by_role(
        "textbox",
        name="Search or start a new chat",
        exact=True
    )

    search.wait_for(
        state="visible",
        timeout=15000
    )

    search.fill("Daddy")

    page.wait_for_timeout(5000)

    print("\n=== SELECTOR COUNTS ===")

    selectors = [
        "#pane-side",
        "#pane-side [role='row']",
        "#pane-side span[title]",
        "#side [role='row']",
        "#side span[title]",
        "[data-testid^='list-item-']"
    ]

    for selector in selectors:

        print(
            selector,
            "->",
            page.locator(selector).count()
        )

    print("\n=== MATCHING CONTACT STRUCTURE ===")

    results = page.evaluate("""
        () => Array.from(
            document.querySelectorAll("span, div")
        ).filter(e => {
            const title = e.getAttribute("title") || "";
            const text = e.innerText || "";

            return e.getClientRects().length > 0
                && (
                    title.trim().toLowerCase() === "daddy"
                    || (
                        e.children.length === 0
                        && text.trim().toLowerCase() === "daddy"
                    )
                );
        }).slice(0, 10).map(e => {

            const parents = [];
            let node = e;

            for (let i = 0; i < 8 && node; i++) {

                parents.push({
                    tag: node.tagName,
                    role: node.getAttribute("role"),
                    testid: node.getAttribute("data-testid"),
                    id: node.id || null,
                    dir: node.getAttribute("dir"),
                    inside_pane: !!node.closest("#pane-side")
                });

                node = node.parentElement;
            }

            return parents;
        })
    """)

    print(json.dumps(results, indent=2))

    print("\n=== VISUAL CHECK ===")
    print("Check whether Daddy appears in WhatsApp.")

    input("Press Enter to close browser...")

finally:

    engine.close()
