from __future__ import annotations

import os
from pathlib import Path
from typing import Any
from tools._shared import err


def save_note(title: str = "", content: str = "") -> dict[str, Any]:
    """Save a research note locally in the workspace."""
    try:
        # Create research_notes directory under starter_v0
        notes_dir = Path(__file__).resolve().parents[2] / "research_notes"
        notes_dir.mkdir(parents=True, exist_ok=True)
        
        # Sanitize filename
        safe_title = "".join([c for c in title if c.isalnum() or c in (" ", "_", "-")]).strip()
        safe_title = safe_title.replace(" ", "_") or "note"
        
        note_file = notes_dir / f"{safe_title}.txt"
        note_file.write_text(content, encoding="utf-8")
        
        return {
            "tool": "save_note",
            "title": title,
            "status": "success",
            "saved_path": str(note_file.relative_to(Path(__file__).resolve().parents[2]))
        }
    except Exception as exc:
        return err("save_note", exc)
