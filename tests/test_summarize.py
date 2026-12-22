"""Tests for the summary page."""

from __future__ import annotations

from summarize import MIN_GROUP_ENTRIES, render


def entry(task: str, faithfulness: float) -> dict:
    return {
        "task": task,
        "pipeline": "rag",
        "metrics": {"faithfulness": faithfulness},
    }


def test_empty_summary_says_so() -> None:
    assert "No task has enough entries" in render([])


def test_groups_below_minimum_are_hidden() -> None:
    entries = [entry("legal", 0.5)] * (MIN_GROUP_ENTRIES - 1)

    text = render(entries)

    assert "## legal" not in text
    assert "0.50" not in text


def test_quartiles_are_shown_once_a_group_is_large_enough() -> None:
    entries = [entry("code", value) for value in (0.2, 0.4, 0.6, 0.8, 1.0)]

    text = render(entries)

    assert "## code (rag)" in text
    assert "| `faithfulness` | 5 | 0.40 | 0.60 | 0.80 |" in text
