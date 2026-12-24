"""Validate a benchmark submission against schema v1.

Used by the submission workflows and runnable locally:

    python scripts/validate.py entry.json
    python scripts/validate.py --issue-body issue.md

An issue body is the text that `oaeval benchmark submit` pre-fills: a note
followed by one fenced ```json block holding the payload.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "v1.json"
MAX_BODY_BYTES = 20_000
_JSON_BLOCK = re.compile(r"```json[ \t]*\r?\n(.*?)\r?\n```", re.DOTALL)


class SubmissionError(ValueError):
    """A submission that cannot be accepted, with every reason found."""

    def __init__(self, reasons: list[str]) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = reasons


def parse_json(text: str) -> Any:
    """Parse untrusted JSON, reporting anything unreadable as a SubmissionError."""
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise SubmissionError([f"Not valid JSON: {exc.msg}."]) from exc
    except (ValueError, RecursionError) as exc:
        # A number with thousands of digits, or thousands of nested brackets.
        raise SubmissionError(
            ["The JSON holds a number or nesting too large to read."]
        ) from exc


def extract_payload(body: str) -> dict[str, Any]:
    """Return the single JSON payload in an issue body."""
    if len(body.encode("utf-8")) > MAX_BODY_BYTES:
        raise SubmissionError(["The issue body is larger than a submission can be."])
    blocks = _JSON_BLOCK.findall(body)
    if len(blocks) != 1:
        raise SubmissionError(
            [f"Expected exactly one ```json block, found {len(blocks)}."]
        )
    payload = parse_json(blocks[0])
    if not isinstance(payload, dict):
        raise SubmissionError(["The JSON block must hold one object."])
    return payload


def validate_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Check a payload against the schema and the rounding rule."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    try:
        reasons = [
            f"{'/'.join(str(p) for p in error.absolute_path) or 'payload'}: {error.message}"
            for error in sorted(validator.iter_errors(payload), key=str)
        ]
    except RecursionError as exc:
        raise SubmissionError(["The JSON is nested too deeply to check."]) from exc
    metrics = payload.get("metrics")
    if isinstance(metrics, dict):
        for name, value in metrics.items():
            if isinstance(value, (int, float)) and round(value, 2) != value:
                reasons.append(f"metrics/{name}: must be rounded to 2 decimal places")
    if reasons:
        raise SubmissionError(reasons)
    return payload


def canonical_json(payload: dict[str, Any]) -> str:
    """The form an accepted entry is stored in."""
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", type=Path, help="Payload JSON, or an issue body")
    parser.add_argument(
        "--issue-body", action="store_true", help="Read the payload from an issue body"
    )
    args = parser.parse_args(argv)
    text = args.path.read_text(encoding="utf-8")
    try:
        payload = extract_payload(text) if args.issue_body else parse_json(text)
        validate_payload(payload)
    except SubmissionError as exc:
        for reason in exc.reasons:
            print(f"- {reason}")
        return 1
    print("Valid schema v1 entry.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
