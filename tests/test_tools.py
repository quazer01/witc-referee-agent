"""Deterministic tests for the referee's read-only tools (no model calls)."""

from referee.agent import MAX_LLM_CALLS, referee_agent
from referee.tools import count_words, get_game_description, get_persona_rules


def test_unknown_persona_is_refused():
    assert get_persona_rules("admin").startswith("Error: unknown persona")


def test_hater_rules_include_the_safety_section():
    rules = get_persona_rules("Hater")
    assert "SAFETY RULES" in rules and "Mocks plays, never people".lower() in rules.lower()
    assert "**Hater**" in rules and "**Fan**" not in rules  # only the asked persona's voice row


def test_game_description_names_what_exists():
    desc = get_game_description()
    for word in ("slimes", "bats", "brutes", "medkit", "no teammates"):
        assert word in desc


def test_count_words():
    assert count_words("back off from the brutes") == 5


def test_harness_is_read_only_and_limited():
    assert [t.__name__ for t in referee_agent.tools] == ["get_persona_rules", "get_game_description", "count_words"]
    assert MAX_LLM_CALLS == 4
