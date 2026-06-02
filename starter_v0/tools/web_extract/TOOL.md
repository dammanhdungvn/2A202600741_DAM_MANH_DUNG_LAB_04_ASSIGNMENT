---
name: web_extract
track: extension
kind: live_api
provider: Requests
requires_env: []
inputs: [url]
outputs: [links, total_links]
side_effect: false
---
# web_extract

Scrapes the given URL and extracts all outgoing hyperlinks on the page.
