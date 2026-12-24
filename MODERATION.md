# Moderation

How submissions are reviewed, published and removed. The OpenAgentHQ maintainer moderates this repository.

## Reviewing a submission

Every issue whose title starts with `Benchmark:` is checked automatically against `schema/v1.json` and labelled `valid` or `needs-fix`, with a comment listing any problems.

Before adding the `accepted` label to a `valid` submission, check that:

- the issue body holds only the note and JSON block that `oaeval benchmark submit` produces, with nothing personal or confidential added around it;
- the scores look like a real run, not a test or a duplicate of an earlier entry from the same account;
- the submitter hasn't asked in the issue for it to be held back.

Adding `accepted` runs the publish workflow. It checks that the label came from a maintainer, validates the payload again, writes it to `entries/v1/<issue number>.json`, regenerates `SUMMARY.md`, comments and closes the issue. You can accept several submissions at once. Each one publishes the text the issue had when you added the label.

To decline a submission, close it as not planned with a short reason.

## Removal requests

Act on removal requests from the submitter, or from anyone who points out that an entry holds data it shouldn't, without asking for a reason.

1. Delete `entries/v1/<n>.json`, run `python scripts/summarize.py`, and commit both changes.
2. Delete the original submission issue, or at least edit out its JSON block, since the issue holds the same data.
3. Comment on and close the removal request.

The deleted file stays in Git history. If an entry held sensitive data, also rewrite history to purge it and ask GitHub Support to clear cached views. Copies made elsewhere can't be recalled.

## Retention

Entries stay published until a removal request. This project runs no server and keeps no request metadata. GitHub's own logging and retention apply to issues and commits.

## Changing the schema

Any change that adds a field or widens what an entry can contain needs a reviewed RFC in OpenAgent Eval and a new schema version (`schema/v2.json`, `entries/v2/`). Existing entries are never rewritten into a new schema.
