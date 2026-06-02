---
name: save_note
track: extension
kind: local_filesystem
provider: LocalFS
requires_env: []
inputs: [title, content]
outputs: [saved_path, status]
side_effect: true
---
# save_note

Saves a research note or finding locally to the 'research_notes' directory.
