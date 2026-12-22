"""Check the submission in a GitHub issue event, for the workflows.

Reads the event at GITHUB_EVENT_PATH, writes a Markdown comment to the path
given as the first argument, and writes `valid=true|false` to GITHUB_OUTPUT.
With --write-entry it also stores a valid payload as entries/v1/<issue>.json.
The issue body is untrusted input: it is only parsed here, never executed.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate import (  # noqa: E402
    ROOT,
    SubmissionError,
    canonical_json,
    extract_payload,
    validate_payload,
)

ENTRIES_DIR = ROOT / "entries" / "v1"


def check(body: str) -> tuple[dict | None, list[str]]:
    try:
        return validate_payload(extract_payload(body)), []
    except SubmissionError as exc:
        return None, exc.reasons


def main(argv: list[str]) -> int:
    comment_path = Path(argv[1])
    write_entry = "--write-entry" in argv
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    issue = event["issue"]
    payload, reasons = check(issue.get("body") or "")

    if payload is None:
        listed = "\n".join(f"- {reason}" for reason in reasons)
        comment = (
            "This submission doesn't match schema v1, so it can't be published yet.\n\n"
            "```text\n" + listed.replace("```", "'''") + "\n```\n\n"
            "Edit the issue to fix it, or run `oaeval benchmark submit` again. "
            "Please don't add other data to the JSON block."
        )
    elif write_entry:
        ENTRIES_DIR.mkdir(parents=True, exist_ok=True)
        path = ENTRIES_DIR / f"{int(issue['number'])}.json"
        path.write_text(canonical_json(payload), encoding="utf-8")
        comment = (
            f"Published as `entries/v1/{path.name}` and added to `SUMMARY.md`. "
            "Thank you. To remove it later, open a removal request."
        )
    else:
        comment = (
            "This submission matches schema v1. A maintainer will review it before "
            "it is published. Entries are public until a removal request."
        )

    comment_path.write_text(comment + "\n", encoding="utf-8")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"valid={'true' if payload is not None else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
