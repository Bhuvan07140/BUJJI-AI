import time

from urllib.parse import urlencode, urlparse

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


class BrowserEngine:

    def __init__(self):

        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None


    def start(self):

        try:

            if (
                self.browser
                and self.browser.is_connected()
                and self.page
                and not self.page.is_closed()
            ):
                return

        except Exception:
            pass

        print("[BROWSER] Starting fresh session.")

        try:
            self.close()
        except Exception:
            self.browser = None
            self.context = None
            self.page = None
            self.playwright = None

        self.playwright = sync_playwright().start()

        try:

            self.browser = self.playwright.chromium.launch(
                channel="chrome",
                headless=False
            )

            self.context = self.browser.new_context(
                accept_downloads=False
            )

            self.page = self.context.new_page()

            self.page.set_default_timeout(15000)

            print("[BROWSER] Chrome session ready.")

        except Exception:

            try:
                self.close()
            except Exception:
                pass

            raise

    def validate_url(self, url):

        parsed = urlparse(url)

        if parsed.scheme not in {"http", "https"}:
            raise ValueError(
                "Only HTTP and HTTPS websites are supported."
            )

        if not parsed.hostname:
            raise ValueError("Invalid website address.")

        if parsed.username or parsed.password:
            raise ValueError(
                "Credentials inside URLs are not supported."
            )

        return url


    def navigate(self, url):

        from urllib.parse import urlsplit, urlunsplit

        try:

            url = url.strip()

            parsed = urlsplit(url)

            # Remove accidental sentence punctuation
            # from a bare website hostname.
            if (
                parsed.hostname
                and parsed.netloc.endswith(".")
                and not parsed.path
                and not parsed.query
                and not parsed.fragment
            ):
                url = urlunsplit((
                    parsed.scheme,
                    parsed.netloc.rstrip("."),
                    parsed.path,
                    parsed.query,
                    parsed.fragment
                ))

            url = self.validate_url(url)

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

        for attempt in range(2):

            try:

                self.start()

                response = self.page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                status = (
                    response.status
                    if response else None
                )

                if status is None or status >= 400:

                    return {
                        "success": False,
                        "error": f"Website response: {status}",
                        "url": self.page.url
                    }

                current = urlparse(self.page.url)

                if (
                    "/sorry/" in current.path
                    and "google." in
                    (current.hostname or "")
                ):
                    return {
                        "success": False,
                        "blocked": True,
                        "error": "Website requires verification."
                    }

                return {
                    "success": True,
                    "title": self.page.title(),
                    "url": self.page.url,
                    "http_status": status
                }

            except Exception as error:

                reason = str(error).lower()

                closed = any(
                    marker in reason
                    for marker in [
                        "has been closed",
                        "target closed",
                        "browser closed",
                        "connection closed"
                    ]
                )

                if closed and attempt == 0:

                    print(
                        "[RECOVERY] Recreating browser session."
                    )

                    try:
                        self.close()
                    except Exception:
                        pass

                    continue

                return {
                    "success": False,
                    "error": str(error)
                }

        return {
            "success": False,
            "error": "Browser recovery failed."
        }


    def search_web(self, query):

        if not isinstance(query, str) or not query.strip():
            return {
                "success": False,
                "error": "Search query required."
            }

        if len(query) > 500:
            return {
                "success": False,
                "error": "Search query too long."
            }

        url = (
            "https://www.google.com/search?"
            + urlencode({"q": query})
        )

        result = self.navigate(url)

        if not result.get("success"):
            return result

        try:

            current_url = urlparse(self.page.url)

            if (
                "/sorry/" in current_url.path
                or "consent.google." in
                (current_url.hostname or "")
            ):
                return {
                    "success": False,
                    "blocked": True,
                    "error": (
                        "Google requires verification "
                        "or consent. Search not completed."
                    )
                }

            self.page.locator(
                "#search h3"
            ).first.wait_for(
                state="visible",
                timeout=10000
            )

            headings = self.page.locator(
                "#search h3"
            ).all_inner_texts()

            headings = [
                h.strip() for h in headings
                if h.strip()
            ]

            if not headings:
                return {
                    "success": False,
                    "error": "No search results verified."
                }

            return {
                "success": True,
                "query": query,
                "provider": "Google",
                "url": self.page.url,
                "results_verified": True,
                "headings": headings[:10]
            }

        except Exception as error:

            return {
                "success": False,
                "error": (
                    "Google search results could not "
                    "be verified."
                )
            }

    def search_youtube(self, query):

        if not isinstance(query, str) or not query.strip():

            return {
                "success": False,
                "error": "Search query required."
            }

        url = (
            "https://www.youtube.com/results?"
            + urlencode({"search_query": query})
        )

        return self.navigate(url)

    def read_current_page(self, max_chars=12000):

        try:

            if not self.page or self.page.is_closed():

                return {
                    "success": False,
                    "error": "No active browser page."
                }

            max_chars = max(
                500, min(int(max_chars), 20000)
            )

            html = self.page.content()

            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            for element in soup([
                "script",
                "style",
                "noscript",
                "svg",
                "header",
                "footer",
                "nav"
            ]):

                element.decompose()

            content = (
                soup.find("article")
                or soup.find("main")
                or soup.body
                or soup
            )

            text = content.get_text(
                separator="\n",
                strip=True
            )

            lines = [
                line.strip()
                for line in text.splitlines()
                if line.strip()
            ]

            text = "\n".join(lines)

            if not text:

                return {
                    "success": False,
                    "error": "No readable webpage text found."
                }

            return {
                "success": True,
                "title": self.page.title(),
                "url": self.page.url,
                "text": text[:max_chars],
                "truncated": len(text) > max_chars
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def get_page_links(self, limit=15):

        try:

            if not self.page or self.page.is_closed():

                return {
                    "success": False,
                    "error": "No active browser page."
                }

            limit = max(1, min(int(limit), 30))

            links = self.page.locator(
                "a[href]"
            ).evaluate_all("""
                elements => elements.map(a => ({
                    title: (a.innerText || "").trim(),
                    url: a.href
                }))
            """)

            results = []
            seen = set()

            for link in links:

                title = link.get("title", "")
                url = link.get("url", "")

                if len(title) < 5:
                    continue

                if url in seen:
                    continue

                if urlparse(url).scheme not in {
                    "http", "https"
                }:
                    continue

                seen.add(url)

                results.append({
                    "title": title[:200],
                    "url": url
                })

                if len(results) >= limit:
                    break

            return {
                "success": True,
                "links": results,
                "count": len(results)
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def close(self):

        try:
            if self.browser:
                self.browser.close()
        finally:
            self.browser = None
            self.context = None
            self.page = None

            if self.playwright:
                self.playwright.stop()

            self.playwright = None

        return {
            "success": True,
            "browser_closed": True
        }

    def search_duckduckgo(self, query):

        if not isinstance(query, str) or not query.strip():
            return {
                "success": False,
                "error": "Search query required."
            }

        if len(query) > 500:
            return {
                "success": False,
                "error": "Search query too long."
            }

        url = (
            "https://html.duckduckgo.com/html/?"
            + urlencode({"q": query})
        )

        result = self.navigate(url)

        if not result.get("success"):
            return result

        try:

            self.page.locator(
                ".result__a"
            ).first.wait_for(
                state="visible",
                timeout=10000
            )

            links = self.page.locator(
                ".result__a"
            ).evaluate_all("""
                elements => elements.map(a => ({
                    title: a.innerText.trim(),
                    url: a.href
                }))
            """)

            links = [
                item for item in links
                if item["title"]
                and urlparse(item["url"]).scheme
                in {"http", "https"}
            ]

            if not links:
                return {
                    "success": False,
                    "error": "No search results verified."
                }

            return {
                "success": True,
                "provider": "DuckDuckGo",
                "query": query,
                "results_verified": True,
                "results": links[:10]
            }

        except Exception:

            return {
                "success": False,
                "error": (
                    "DuckDuckGo results unavailable "
                    "or could not be verified."
                )
            }

# BUJJI BROWSER CONTROL

import atexit

from urllib.parse import parse_qs


_browser_engine = BrowserEngine()

atexit.register(_browser_engine.close)


def open_website(url):

    return _browser_engine.navigate(url)


def internet_search(query):

    result = _browser_engine.search_duckduckgo(query)

    if not result.get("success"):
        return result

    cleaned = []
    seen = set()

    for item in result.get("results", []):

        url = item["url"]
        parsed = urlparse(url)

        if (
            parsed.hostname in {
                "duckduckgo.com",
                "www.duckduckgo.com"
            }
            and parsed.path == "/l/"
        ):

            target = parse_qs(
                parsed.query
            ).get("uddg", [])

            if target:
                url = target[0]

        try:
            _browser_engine.validate_url(url)
        except ValueError:
            continue

        if url in seen:
            continue

        seen.add(url)

        cleaned.append({
            "title": item["title"],
            "url": url
        })

    result["results"] = cleaned
    result["count"] = len(cleaned)
    result["success"] = bool(cleaned)

    if not cleaned:
        result["error"] = "No valid search links found."

    return result


def youtube_search(query):

    result = _browser_engine.search_youtube(query)

    if not result.get("success"):
        return result

    try:

        _browser_engine.page.locator(
            "ytd-video-renderer"
        ).first.wait_for(
            state="visible",
            timeout=15000
        )

        result["results_verified"] = True

    except Exception:

        result["success"] = False
        result["results_verified"] = False
        result["error"] = (
            "YouTube video results could not be verified."
        )

    return result


def read_webpage(max_chars=8000):

    return _browser_engine.read_current_page(
        max_chars
    )


def website_links(limit=10):

    return _browser_engine.get_page_links(limit)


def close_browser():

    return _browser_engine.close()
