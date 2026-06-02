from __future__ import annotations

import re
from typing import Any
from urllib.parse import urljoin
import requests
from tools._shared import err, domain


def web_extract(url: str = "") -> dict[str, Any]:
    """Scrape a web page and extract all hyperlinks on it."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        html = res.text
        
        # Extract links using a clean regex
        links_raw = re.findall(r'href=["\'](https?://[^"\']+|/[^"\']+)["\']', html)
        
        extracted_links = []
        seen = set()
        for link in links_raw:
            full_url = urljoin(url, link)
            if full_url not in seen and full_url != url:
                seen.add(full_url)
                extracted_links.append({
                    "url": full_url,
                    "domain": domain(full_url)
                })
                # Limit to 50 links to avoid huge payloads
                if len(extracted_links) >= 50:
                    break
        
        return {
            "tool": "web_extract",
            "url": url,
            "domain": domain(url),
            "links": extracted_links,
            "total_links": len(extracted_links)
        }
    except Exception as exc:
        return err("web_extract", exc)
