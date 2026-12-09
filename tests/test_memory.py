"""Product memory format: parsing, derived idea states and `product-harness check`."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from product_discovery_harness.cli import main
from product_discovery_harness.memory import check_memory, idea_state, parse_records

DECISIONS = """# Decisions

Format notes here are ignored, including `- status: example` lines outside entries.

---

### DEC-001 · Offline uses the same screens as online
- status: active
- date: 2026-10-03
- rule: Offline pages run the real LiveViews in the browser; there is no separate reader.
- why: Two interfaces diverged with every change.
- rejected: Separate JavaScript reader (DEC-002).
- areas: offline, reader
- aliases: sin conexión, modo avión
- code (hints): offline_vm/**
- scope: main
- replaces: DEC-002

### DEC-002 · Separate JavaScript offline reader
- status: superseded by DEC-001
- date: 2026-09-20
- rule: Offline reading uses a lightweight JavaScript reader.
- why: Faster start.
- rejected: —
- areas: offline
- scope: main

### DEC-003 · Lyric repairs keep the classification but still save
- status: partially superseded by DEC-004 (saving is no longer blocked)
- date: 2026-08-01
- rule: Classify changes by syllable impact
  and block saving when anchors break.
- why: Avoid orphan chords.
- rejected: —
- areas: chords
- scope: main

### DEC-004 · Broken anchors still save atomically
- status: active
- date: 2026-09-05
- rule: Saving never blocks; chords are marked for review.
- why: Blocking lost edits.
- rejected: Blocking save (DEC-003).
- areas: chords
- scope: branch:chords-v2
- replaces: DEC-003
"""

IDEAS = """# Ideas

| State | How it is known |
|---|---|
| 💡 noted | Only a title and an intent |

---

### IDEA-001 · Rehearsal mode with a metronome
- noted: 2026-11-01
- intent: Practise songs with a click.

### IDEA-002 · Share a songbook via link
- noted: 2026-09-28
- intent: Guests open my repertoire without an account.
- detail: ideas/share-link.md

### IDEA-003 · Offline mode
- noted: 2026-09-01
- intent: Read without a connection.
- engineering: docs/exec-plans/current/offline (branch offline)

### IDEA-004 · Private tags
- noted: 2026-07-29
- intent: Organize songs with private tags.
- engineering: docs/exec-plans/current/tags
- closure: done 2026-08-18 (merged {sha})

### IDEA-005 · Drag chords
- noted: 2026-08-24
- intent: Move chords by dragging.
- closure: paused: waiting for touch support research

### IDEA-006 · Review with corrections
- noted: 2026-07-29
- intent: Reviewers correct songs inline.
- closure: discarded: keep review to approve or reject
"""


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    (root / "docs/product-discovery/ideas").mkdir(parents=True)
    (root / "docs/exec-plans/current/tags").mkdir(parents=True)
    (root / "docs/exec-plans/current/tags/plan.md").write_text("# Tags\n- [x] done\n")
    (root / "docs/product-discovery/ideas/share-link.md").write_text("# IDEA-002\n## Decided constraints\n1. Read-only.\n")
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "t@t")
    git(root, "config", "user.name", "t")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "tags")
    sha = git(root, "rev-parse", "--short", "HEAD")
    # The offline work item exists only on an unmerged branch.
    git(root, "checkout", "-qb", "offline")
    (root / "docs/exec-plans/current/offline").mkdir(parents=True)
    (root / "docs/exec-plans/current/offline/plan.md").write_text("# Offline\n- [ ] start\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "offline plan")
    git(root, "checkout", "-q", "main")
    (root / "docs/product-discovery/decisions.md").write_text(DECISIONS)
    (root / "docs/product-discovery/ideas.md").write_text(IDEAS.replace("{sha}", sha))
    return root


def write(root: Path, name: str, text: str) -> None:
    (root / "docs/product-discovery" / name).write_text(text)


def test_valid_memory_passes_and_derives_idea_states(project: Path) -> None:
    memory = check_memory(project)

    assert memory.errors == []
    assert memory.warnings == []
    assert [d.id for d in memory.decisions] == ["DEC-001", "DEC-002", "DEC-003", "DEC-004"]
    assert memory.decisions[2].get("rule") == "Classify changes by syllable impact and block saving when anchors break."
    assert memory.decisions[0].get("code") == "offline_vm/**"
    assert [idea_state(i) for i in memory.ideas] == ["noted", "thought", "in engineering", "done", "paused", "discarded"]


def test_cli_check_reports_counts_and_exit_code(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["check", str(project)]) == 0
    out = capsys.readouterr().out
    assert "Decisions: 4 (2 active) · Ideas: 6 (3 open)" in out
    assert "Memory check passed." in out

    write(project, "ideas.md", IDEAS.replace("- noted: 2026-11-01\n", ""))
    assert main(["check", str(project)]) == 1
    assert "IDEA-001 is missing 'noted'" in capsys.readouterr().out


def test_missing_files_point_to_setup(tmp_path: Path) -> None:
    memory = check_memory(tmp_path)
    assert any("decisions.md: missing (run `product-harness setup`)" in e for e in memory.errors)


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("- date: 2026-10-03", "- date: 3 Oct", "date '3 Oct' is not YYYY-MM-DD"),
        ("- scope: branch:chords-v2", "- scope: chords-v2", "scope must be 'main' or 'branch:<name>'"),
        ("- status: superseded by DEC-001", "- status: replaced", "status must be 'active'"),
        ("- status: superseded by DEC-001", "- status: superseded by DEC-099", "superseded by DEC-099, which does not exist"),
        ("- replaces: DEC-003", "- replaces: DEC-098", "replaces DEC-098, which does not exist"),
        ("- status: superseded by DEC-001", "- status: active", "replaces DEC-002, but DEC-002 is not marked as superseded by DEC-001"),
        ("### DEC-002 · Separate", "### DEC-001 · Separate", "duplicate DEC-001"),
        ("### DEC-004 · Broken", "### DEC-4 Broken", "malformed heading"),
        ("- why: Faster start.\n", "", "DEC-002 is missing 'why'"),
        ("- rule: Saving never blocks", "- rule: x\n- rule: Saving never blocks", "repeats field 'rule'"),
    ],
)
def test_decision_errors(project: Path, old: str, new: str, message: str) -> None:
    assert old in DECISIONS
    write(project, "decisions.md", DECISIONS.replace(old, new, 1))
    errors = check_memory(project).errors
    assert any(message in e for e in errors), errors


def test_superseded_without_replaces_and_partial_without_part_warn(project: Path) -> None:
    text = DECISIONS.replace("- replaces: DEC-002\n", "").replace("(saving is no longer blocked)", "")
    write(project, "decisions.md", text)
    memory = check_memory(project)
    assert memory.errors == []
    assert any("does not list it in 'replaces'" in w for w in memory.warnings)
    assert any("say which part" in w for w in memory.warnings)


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("- detail: ideas/share-link.md", "- detail: ideas/missing.md", "detail file 'ideas/missing.md' does not exist"),
        ("current/offline (branch offline)", "current/nowhere", "engineering path 'docs/exec-plans/current/nowhere' was not found"),
        ("- closure: paused: waiting", "- closure: parked waiting", "closure must be"),
        ("- closure: discarded: keep", "- closure: done (merged abc1234) keep", "closure must be"),
        ("- noted: 2026-11-01", "- noted: yesterday", "noted 'yesterday' is not YYYY-MM-DD"),
        ("### IDEA-002 · Share", "### IDEA-001 · Share", "duplicate IDEA-001"),
    ],
)
def test_idea_errors(project: Path, old: str, new: str, message: str) -> None:
    sha = git(project, "rev-parse", "--short", "HEAD")
    text = IDEAS.replace("{sha}", sha)
    assert old in text
    write(project, "ideas.md", text.replace(old, new, 1))
    errors = check_memory(project).errors
    assert any(message in e for e in errors), errors


def test_unknown_closure_commit_warns(project: Path) -> None:
    write(project, "ideas.md", IDEAS.replace("{sha}", "deadbee"))
    memory = check_memory(project)
    assert memory.errors == []
    assert any("cites commit deadbee" in w for w in memory.warnings)


def test_parser_ignores_fields_outside_entries() -> None:
    errors: list[str] = []
    records = parse_records("# T\n- status: x\n## Areas\n### DEC-001 · A\n- status: active\n## Next\n- date: x\n", "DEC", "f", errors)
    assert errors == []
    assert records[0].fields == {"status": "active"}


def test_fenced_examples_are_not_entries() -> None:
    errors: list[str] = []
    text = "# Decisions\n\n```markdown\n### DEC-999 · Example\n- status: active\n```\n\n### DEC-001 · Real\n- status: active\n"
    records = parse_records(text, "DEC", "f", errors)
    assert [r.id for r in records] == ["DEC-001"]


def test_replaces_check_compares_whole_ids(project: Path) -> None:
    text = DECISIONS.replace("### DEC-002 · Separate", "### DEC-02 · Separate").replace("- replaces: DEC-002", "- replaces: DEC-02")
    text = text.replace("- status: superseded by DEC-001", "- status: superseded by DEC-0011")
    write(project, "decisions.md", text)
    errors = check_memory(project).errors
    assert any("replaces DEC-02, but DEC-02 is not marked as superseded by DEC-001" in e for e in errors), errors


def test_fences_inside_entries_stay_in_their_field_and_unclosed_fences_are_errors() -> None:
    errors: list[str] = []
    text = (
        "### DEC-001 · A\n- status: active\n- original:\n  ```\n  ### DEC-9 · quoted\n  - why: quoted\n  ```\n"
        "- why: real\n- scope: main\n\n### DEC-002 · B\n- status: active\n"
    )
    records = parse_records(text, "DEC", "f", errors)
    assert errors == []
    assert [r.id for r in records] == ["DEC-001", "DEC-002"]
    assert records[0].get("why") == "real" and records[0].get("scope") == "main"
    assert "quoted" in records[0].get("original")

    parse_records("# D\n```\n### DEC-001 · hidden\n", "DEC", "f", errors)
    assert any("code fence is never closed" in e for e in errors)
