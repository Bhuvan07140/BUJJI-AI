import json
import re
import html
import urllib.request

from urllib.parse import urlencode


def clean_text(value):

    value = re.sub(
        r"<[^>]+>",
        " ",
        str(value or "")
    )

    return " ".join(
        html.unescape(value).split()
    )


def search_academic_papers(query, limit=5):

    try:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Research query required.")

        limit = max(1, min(int(limit), 10))

        params = urlencode({
            "query.bibliographic": query,
            "rows": limit,
            "select": (
                "title,author,published,DOI,"
                "URL,abstract,container-title"
            )
        })

        url = (
            "https://api.crossref.org/works?"
            + params
        )

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "BUJJI-AI/1.0",
                "Accept": "application/json"
            }
        )

        with urllib.request.urlopen(
            request,
            timeout=20
        ) as response:

            data = json.loads(response.read())

        papers = []

        for item in data["message"]["items"]:

            titles = item.get("title", [])

            if not titles:
                continue

            authors = []

            for author in item.get("author", [])[:8]:

                name = " ".join([
                    author.get("given", ""),
                    author.get("family", "")
                ]).strip()

                if name:
                    authors.append(name)

            date_parts = item.get(
                "published", {}
            ).get("date-parts", [[]])

            year = (
                date_parts[0][0]
                if date_parts and date_parts[0]
                else None
            )

            papers.append({
                "title": clean_text(titles[0]),
                "authors": authors,
                "year": year,
                "doi": item.get("DOI"),
                "url": item.get("URL"),
                "abstract": clean_text(
                    item.get("abstract", "")
                )[:5000],
                "journal": item.get(
                    "container-title", []
                )
            })

        return {
            "success": True,
            "provider": "Crossref",
            "query": query,
            "count": len(papers),
            "papers": papers
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }

def search_arxiv(query, limit=5):

    import xml.etree.ElementTree as ET

    try:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Research query required.")

        limit = max(1, min(int(limit), 10))

        terms = re.findall(
            r"[a-zA-Z0-9]+",
            query
        )[:15]

        if not terms:
            raise ValueError("No valid search terms.")

        search_query = " AND ".join(
            "all:" + term for term in terms
        )

        params = urlencode({
            "search_query": search_query,
            "start": 0,
            "max_results": limit,
            "sortBy": "relevance",
            "sortOrder": "descending"
        })

        url = (
            "https://export.arxiv.org/api/query?"
            + params
        )

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "BUJJI-AI/1.0"
            }
        )

        with urllib.request.urlopen(
            request,
            timeout=30
        ) as response:

            root = ET.fromstring(response.read())

        ns = {
            "atom": "http://www.w3.org/2005/Atom"
        }

        papers = []

        for entry in root.findall("atom:entry", ns):

            title = clean_text(
                entry.findtext(
                    "atom:title", "", ns
                )
            )

            abstract = clean_text(
                entry.findtext(
                    "atom:summary", "", ns
                )
            )

            published = entry.findtext(
                "atom:published", "", ns
            )

            authors = [
                author.findtext(
                    "atom:name", "", ns
                )
                for author in entry.findall(
                    "atom:author", ns
                )
            ]

            paper_url = entry.findtext(
                "atom:id", "", ns
            )

            if not title or not paper_url:
                continue

            papers.append({
                "title": title,
                "authors": authors,
                "year": published[:4],
                "url": paper_url,
                "abstract": abstract[:5000],
                "provider": "arXiv",
                "publication_type": "preprint"
            })

        return {
            "success": True,
            "provider": "arXiv",
            "count": len(papers),
            "papers": papers
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
