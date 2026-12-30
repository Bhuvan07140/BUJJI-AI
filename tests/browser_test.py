import time

from tools.browser_tools import BrowserEngine

browser = BrowserEngine()

try:

    print("\n=== WEBSITE NAVIGATION ===")

    print(browser.navigate(
        "https://www.python.org"
    ))

    print("\n=== WEBPAGE READING ===")

    result = browser.read_current_page(1500)

    print("Success:", result.get("success"))
    print("Title:", result.get("title"))
    print("Text:", result.get("text", ""))

    print("\n=== LINK DISCOVERY ===")

    print(browser.get_page_links(5))

    print("\n=== GOOGLE SEARCH ===")

    print(browser.search_web(
        "Deepfake detection research papers"
    ))

    print("Displaying Google for 10 seconds...")
    time.sleep(10)

    print("\n=== YOUTUBE SEARCH ===")

    print(browser.search_youtube(
        "Python artificial intelligence tutorial"
    ))

    print("Displaying YouTube for 10 seconds...")
    time.sleep(10)

finally:

    print(browser.close())

print("\nBUJJI browser testing completed.")
