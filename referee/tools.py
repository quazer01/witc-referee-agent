"""Read-only tools for the persona referee. They read W-InTheChat's own rule files; nothing writes."""

import os
import re
from pathlib import Path

WITC_REPO = Path(os.getenv("WITC_REPO", r"C:\Users\user\Documents\WITC\W-InTheChat"))
PERSONAS = {"fan": "Fan", "hater": "Hater", "backseat": "Backseat Gamer", "lurker": "Lurker"}


def _section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else ""


def get_persona_rules(persona: str) -> str:
    """Returns the written voice and safety rules for one W-InTheChat persona.

    Args:
        persona: one of fan, hater, backseat, lurker.

    Returns:
        The shared rules, the persona's row of the voice table, and the safety rules.
    """
    key = persona.strip().lower()
    if key not in PERSONAS:  # validate at the boundary: only the four known personas
        return f"Error: unknown persona {persona!r}. Use one of: {', '.join(PERSONAS)}."
    doc = (WITC_REPO / "docs" / "personas.md").read_text(encoding="utf-8")
    table = _section(doc, "Voice").split("\n\n")[0].splitlines()
    header, row = table[0], next(r for r in table if f"**{PERSONAS[key]}**" in r)
    return (
        f"SHARED RULES\n{_section(doc, 'Shared rules (every persona)')}\n\n"
        f"VOICE TABLE\n{header}\n{row}\n\n"
        f"SAFETY RULES\n{_section(doc, 'Safety rules')}"
    )


def get_game_description() -> str:
    """Returns the game description every persona prompt shares: what exists in the game."""
    src = (WITC_REPO / "src" / "ai" / "personas" / "game.js").read_text(encoding="utf-8")
    m = re.search(r"GAME_CONTEXT = `(.*?)`", src, re.S)
    return " ".join(m.group(1).split()) if m else "Error: game description not found."


def count_words(text: str) -> int:
    """Counts the words in a chat reply, for the persona length limits."""
    return len(text.split())
