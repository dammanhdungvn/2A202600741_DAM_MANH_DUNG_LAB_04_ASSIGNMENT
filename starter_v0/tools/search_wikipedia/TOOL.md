---
name: search_wikipedia
track: extension
kind: live_api
provider: Wikipedia
requires_env: []
inputs: [query]
outputs: [results]
side_effect: false
---
# search_wikipedia

Searches Wikipedia for the given query and retrieves the introduction text of the most relevant page.
