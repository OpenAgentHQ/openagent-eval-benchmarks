"""Tests for the summary page."""

from __future__ import annotations

from summarize import MIN_GROUP_ENTRIES, render


def entry(task: str, faithfulness: float, version: str = "1.1.1") -> dict:
    return {
        "openagent_eval_version": version,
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

    assert "## code (rag), OpenAgent Eval 1.1" in text
    assert "| `faithfulness` | 5 | 0.40 | 0.60 | 0.80 |" in text


def test_releases_are_not_mixed() -> None:
    old = [entry("code", 0.2, "1.0.1")] * MIN_GROUP_ENTRIES
    new = [entry("code", 0.8, v) for v in ("1.1.0", "1.1.1", "1.1.2rc1")]
    newest = [entry("code", 0.9, "1.10.0")] * MIN_GROUP_ENTRIES
    unknown = [entry("code", 0.5, "unknown")] * MIN_GROUP_ENTRIES

    text = render(old + unknown + new + newest)

    headings = [line for line in text.splitlines() if line.startswith("## ")]
    assert headings == [
        f"## code (rag), OpenAgent Eval {name}"
        for name in ("1.10", "1.1", "1.0", "unknown")
    ]
    assert "| `faithfulness` | 3 | 0.20 | 0.20 | 0.20 |" in text
    assert "| `faithfulness` | 3 | 0.80 | 0.80 | 0.80 |" in text


def test_minimum_applies_to_each_release() -> None:
    entries = [entry("legal", 0.5, v) for v in ("1.0.0", "1.0.1", "1.1.0", "1.1.1")]

    assert "## legal" not in render(entries)


def test_lower_is_better_is_marked() -> None:
    entries = [
        {**entry("code", 0.9), "metrics": {"faithfulness": 0.9, "hallucination": 0.1}}
    ] * MIN_GROUP_ENTRIES

    text = render(entries)

    assert "| `hallucination` (lower is better) | 3 |" in text
    assert "| `faithfulness` | 3 |" in text
