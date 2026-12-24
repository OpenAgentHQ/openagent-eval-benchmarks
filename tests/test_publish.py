"""Tests for publishing accepted entries, against a local Git remote."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash")
ENTRY = {
    "openagent_eval_version": "1.1.1",
    "task": "code",
    "pipeline": "rag",
    "metrics": {"faithfulness": 0.8},
}

pytestmark = pytest.mark.skipif(BASH is None, reason="needs bash")


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


@pytest.fixture
def remote(tmp_path: Path) -> Path:
    """A bare repository whose main holds the scripts and no entries."""
    seed = tmp_path / "seed"
    shutil.copytree(ROOT / "scripts", seed / "scripts")
    (seed / "entries" / "v1").mkdir(parents=True)
    (seed / "entries" / "v1" / ".gitkeep").touch()
    git(tmp_path, "init", "-q", "-b", "main", str(seed))
    identify(seed)
    git(seed, "add", ".")
    git(seed, "commit", "-q", "-m", "seed")
    bare = tmp_path / "remote.git"
    git(tmp_path, "clone", "-q", "--bare", str(seed), str(bare))
    return bare


def identify(repo: Path) -> None:
    git(repo, "config", "user.name", "test")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "core.autocrlf", "false")


def start_publish(remote: Path, clone: Path, issue: int) -> subprocess.Popen:
    (clone / "entries" / "v1" / f"{issue}.json").write_text(json.dumps(ENTRY))
    path = os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]])
    return subprocess.Popen(
        [BASH, "scripts/publish_entry.sh", str(issue)],
        cwd=clone,
        env={**os.environ, "PATH": path},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def clone_of(remote: Path, name: str) -> Path:
    clone = remote.parent / name
    git(remote.parent, "clone", "-q", str(remote), str(clone))
    identify(clone)
    return clone


def test_entries_accepted_together_are_all_published(remote: Path) -> None:
    # Every clone is made first, so all of them start from the same commit.
    clones = [clone_of(remote, f"job{issue}") for issue in (1, 2, 3, 4)]
    jobs = [start_publish(remote, c, i) for i, c in enumerate(clones, start=1)]

    for job in jobs:
        output, _ = job.communicate(timeout=120)
        assert job.returncode == 0, output

    files = git(remote, "ls-tree", "--name-only", "main", "entries/v1/")
    assert [f"entries/v1/{n}.json" in files for n in (1, 2, 3, 4)] == [True] * 4
    summary = git(remote, "show", "main:SUMMARY.md")
    assert "Published entries: 4." in summary


def test_accepting_an_entry_again_changes_nothing(remote: Path) -> None:
    for name in ("first", "again"):
        job = start_publish(remote, clone_of(remote, name), 7)
        output, _ = job.communicate(timeout=60)
        assert job.returncode == 0, output

    assert "already published" in output
    assert git(remote, "rev-list", "--count", "main").strip() == "2"
