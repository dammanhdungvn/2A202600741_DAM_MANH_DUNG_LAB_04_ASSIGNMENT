from __future__ import annotations

from typing import Any
import requests
from tools._shared import err


def search_wikipedia(query: str = "") -> dict[str, Any]:
    """Search Wikipedia for a query and return summary page details."""
    try:
        # Search for pages matching the query
        search_url = "https://en.wikipedia.org/w/api.php"
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "utf8": 1
        }
        res = requests.get(search_url, params=search_params, timeout=10)
        res.raise_for_status()
        search_data = res.json()
        
        search_results = search_data.get("query", {}).get("search", [])
        if not search_results:
            return {"tool": "search_wikipedia", "query": query, "results": [], "message": "No pages found."}
        
        # Get the summary of the first search result
        first_title = search_results[0]["title"]
        summary_params = {
            "action": "query",
            "prop": "extracts",
            "exintro": 1,
            "explaintext": 1,
            "titles": first_title,
            "format": "json"
        }
        res2 = requests.get(search_url, params=summary_params, timeout=10)
        res2.raise_for_status()
        pages = res2.json().get("query", {}).get("pages", {})
        
        summary = ""
        for page_id, page_info in pages.items():
            if page_id != "-1":
                summary = page_info.get("extract", "")
                break
        
        return {
            "tool": "search_wikipedia",
            "query": query,
            "results": [
                {
                    "title": first_title,
                    "summary": summary,
                    "url": f"https://en.wikipedia.org/wiki/{first_title.replace(' ', '_')}"
                }
            ]
        }
    except Exception as exc:
        return err("search_wikipedia", exc)
