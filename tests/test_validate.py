"""Tests for submission validation."""

from __future__ import annotations

import copy

import pytest

from validate import SubmissionError, canonical_json, extract_payload, validate_payload

VALID = {
    "schema_version": 1,
    "openagent_eval_version": "0.4.11",
    "task": "general_qa",
    "pipeline": "rag",
    "sample_count": 12,
    "metrics": {"faithfulness": 0.81, "context_precision": 0.62},
    "config": {"retriever": "chroma", "top_k": "4-5"},
}

ISSUE_BODY = (
    "Submitted with `oaeval benchmark submit`. This entry is public.\n\n"
    "```json\n" + canonical_json(VALID) + "```\n"
)


def changed(**fields: object) -> dict:
    payload = copy.deepcopy(VALID)
    payload.update(fields)
    return payload


def test_valid_payload_passes() -> None:
    assert validate_payload(copy.deepcopy(VALID)) == VALID


def test_issue_body_from_the_cli_is_read() -> None:
    assert extract_payload(ISSUE_BODY) == VALID


def test_windows_line_endings_are_read() -> None:
    assert extract_payload(ISSUE_BODY.replace("\n", "\r\n")) == VALID


@pytest.mark.parametrize(
    "payload",
    [
        changed(run_name="alice-prod"),
        changed(sample_count=9),
        changed(task="my private dataset"),
        changed(schema_version=2),
        changed(metrics={}),
        changed(metrics={"latency": 0.5}),
        changed(metrics={"faithfulness": 1.5}),
        changed(metrics={"faithfulness": 0.812}),
        changed(config={"retriever": "chroma", "chunk_size": 512}),
        changed(config={"retriever": "my-plugin"}),
        changed(openagent_eval_version="see https://example.com"),
    ],
)
def test_invalid_payloads_are_rejected(payload: dict) -> None:
    with pytest.raises(SubmissionError):
        validate_payload(payload)


def test_missing_field_is_rejected() -> None:
    payload = copy.deepcopy(VALID)
    del payload["sample_count"]

    with pytest.raises(SubmissionError, match="sample_count"):
        validate_payload(payload)


@pytest.mark.parametrize(
    "body",
    [
        "no json here",
        ISSUE_BODY + ISSUE_BODY,
        "```json\n{not json}\n```",
        "```json\n[1, 2]\n```",
        '```json\n{"sample_count": ' + "9" * 5_000 + "}\n```",
        '```json\n{"a": ' + "[" * 9_000 + "]" * 9_000 + "}\n```",
        "```json\n" + "x" * 30_000 + "\n```",
    ],
)
def test_bad_issue_bodies_are_rejected(body: str) -> None:
    with pytest.raises(SubmissionError):
        extract_payload(body)


def test_every_reason_is_reported() -> None:
    with pytest.raises(SubmissionError) as excinfo:
        validate_payload(changed(sample_count=1, task="nope"))

    assert len(excinfo.value.reasons) == 2


@pytest.mark.parametrize("depth", [100, 900, 3_000, 9_000])
def test_deep_nesting_is_rejected(depth: int) -> None:
    nested = '{"a": ' + "[" * depth + "]" * depth + "}"

    with pytest.raises(SubmissionError):
        validate_payload(extract_payload(f"```json\n{nested}\n```"))
