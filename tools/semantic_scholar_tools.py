import json
import os
import urllib.request
import urllib.parse
import urllib.error


def search_semantic_scholar(query, limit=10):

    try:

        params = {
            "query": query,
            "limit": max(1, min(limit, 20)),
            "fields": (
                "title,abstract,authors,year,url,"
                "externalIds,citationCount,openAccessPdf"
            )
        }

        url = (
            "https://api.semanticscholar.org/graph/v1/paper/search?"
            + urllib.parse.urlencode(params)
        )

        headers = {
            "User-Agent": "BUJJI-AI/1.0",
            "Accept": "application/json"
        }

        api_key = os.environ.get(
            "SEMANTIC_SCHOLAR_API_KEY"
        )

        if api_key:
            headers["x-api-key"] = api_key

        request = urllib.request.Request(
            url,
            headers=headers
        )

        with urllib.request.urlopen(
            request,
            timeout=30
        ) as response:

            data = json.loads(response.read())

        papers = []

        for item in data.get("data", []):

            identifiers = item.get("externalIds") or {}
            doi = identifiers.get("DOI", "")

            pdf = item.get("openAccessPdf") or {}

            papers.append({
                "title": item.get("title") or "",
                "abstract": item.get("abstract") or "",
                "year": item.get("year"),
                "authors": [
                    author.get("name", "")
                    for author in item.get("authors", [])
                ],
                "doi": doi,
                "url": (
                    "https://doi.org/" + doi
                    if doi else item.get("url", "")
                ),
                "citation_count": item.get(
                    "citationCount", 0
                ),
                "open_access_pdf": pdf.get("url"),
                "provider": "Semantic Scholar"
            })

        return {
            "success": True,
            "papers": papers,
            "total": len(papers)
        }

    except urllib.error.HTTPError as error:

        return {
            "success": False,
            "error": f"HTTP {error.code}: {error.reason}",
            "papers": []
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error),
            "papers": []
        }
