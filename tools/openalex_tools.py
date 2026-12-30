import json
import urllib.request
import urllib.parse
import os


def reconstruct_abstract(index):

    if not isinstance(index, dict) or not index:
        return ""

    words = {}

    for word, positions in index.items():

        for position in positions:

            if isinstance(position, int):
                words[position] = word

    return " ".join(
        words[position]
        for position in sorted(words)
    )


def search_openalex(query, limit=10):

    try:

        params = {
            "search": query,
            "per-page": max(1, min(limit, 25))
        }

        api_key = os.environ.get("OPENALEX_API_KEY")

        if api_key:
            params["api_key"] = api_key

        url = (
            "https://api.openalex.org/works?"
            + urllib.parse.urlencode(params)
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
            timeout=30
        ) as response:

            data = json.loads(response.read())

        papers = []

        for work in data.get("results", []):

            abstract = reconstruct_abstract(
                work.get("abstract_inverted_index")
            )

            authors = [
                item.get("author", {}).get(
                    "display_name", ""
                )
                for item in work.get("authorships", [])
            ]

            papers.append({
                "title": work.get("title") or "",
                "authors": authors,
                "year": work.get("publication_year"),
                "doi": work.get("doi") or "",
                "url": work.get("doi") or work.get("id"),
                "abstract": abstract,
                "cited_by_count": work.get(
                    "cited_by_count", 0
                ),
                "retracted": work.get(
                    "is_retracted", False
                ),
                "provider": "OpenAlex"
            })

        return {
            "success": True,
            "papers": papers,
            "total": len(papers)
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error),
            "papers": []
        }
