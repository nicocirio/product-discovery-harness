"""`product-harness where`: git evidence for "where was I?" in one read-only call."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from product_discovery_harness.cli import main
from product_discovery_harness.where import collect, default_branch, parse_plan, render

DECISIONS = """# Decisions

### DEC-001 · Parser v2 replaces v1
- status: active
- date: 2026-10-10
- rule: Only the role-based parser runs.
- why: v1 misread roles.
- rejected: Keeping both.
- areas: scrapers
- scope: branch:parser
"""

IDEAS = """# Ideas

### IDEA-001 · Rehearsal mode
- noted: 2026-11-01
- intent: Practise with a click.

### IDEA-002 · Share via link
- noted: 2026-09-28
- intent: Guests open my songbook.
- detail: ideas/share.md

### IDEA-003 · Parser v2
- noted: 2026-10-02
- intent: Better scraping.
- engineering: docs/exec-plans/current/parser (branch parser)

### IDEA-004 · Tags
- noted: 2026-07-29
- intent: Private tags.
- closure: done 2026-08-18 (merged abc1234)

### IDEA-005 · Drag chords
- noted: 2026-08-24
- intent: Drag.
- closure: paused: later

### IDEA-006 · Inline corrections
- noted: 2026-07-29
- intent: Correct inline.
- closure: discarded: keep review simple
"""


def git(root: Path, *args: str, date: str = "2026-10-01T12:00:00") -> str:
    env = {"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date, "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"}
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, env=env).stdout.strip()


def commit(root: Path, files: dict[str, str], message: str, date: str = "2026-10-01T12:00:00") -> str:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-qm", message, date=date)
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "t@t")
    git(root, "config", "user.name", "t")
    commit(root, {
        "app.txt": "v1\n",
        "docs/product-discovery/decisions.md": DECISIONS,
        "docs/product-discovery/ideas.md": IDEAS,
        "docs/product-discovery/ideas/share.md": "# Share\n",
    }, "init", date="2026-09-01T12:00:00")

    # Merged branch: fully contained in main.
    git(root, "branch", "merged-one")

    # Unmerged branch with a plan that has open steps.
    git(root, "checkout", "-qb", "parser")
    commit(root, {
        "parser.txt": "v2\n",
        "docs/exec-plans/current/parser/plan.md": "# Parser\n- [x] Build it\n- [ ] Offer review before the PR\n- [ ] Merge\n",
        "docs/exec-plans/current/parser/checkpoint.md": "- updated: 2026-10-12\n- next step: ask for review\n",
    }, "parser work", date="2026-10-12T12:00:00")
    # A branch contained in the parser branch.
    git(root, "checkout", "-qb", "parser-experiment", "HEAD~0")
    git(root, "checkout", "-q", "parser")
    commit(root, {"parser.txt": "v2.1\n"}, "parser polish", date="2026-10-13T12:00:00")

    # Cherry-picked branch: its patch is already on main.
    git(root, "checkout", "-qb", "fix-scroll", "main")
    fix = commit(root, {"scroll.txt": "fixed\n"}, "fix scroll", date="2026-10-04T12:00:00")
    git(root, "checkout", "-q", "main")
    git(root, "cherry-pick", fix, date="2026-10-05T12:00:00")

    # Squash-merged branch: two commits whose combined content landed as one.
    git(root, "checkout", "-qb", "squashed", "main")
    commit(root, {"tags.txt": "a\n"}, "tags 1", date="2026-10-02T12:00:00")
    commit(root, {"tags.txt": "a\nb\n"}, "tags 2", date="2026-10-03T12:00:00")
    git(root, "checkout", "-q", "main")
    commit(root, {"tags.txt": "a\nb\n"}, "tags (squash)", date="2026-10-06T12:00:00")
    return root


def test_snapshot_classifies_branches_by_patch_and_content(repo: Path) -> None:
    snapshot = collect(repo)

    assert snapshot.default_branch == "main"
    assert snapshot.default_last.startswith("2026-10-06 tags (squash)")
    assert [b.name for b in snapshot.unmerged] == ["parser"]
    parser = snapshot.unmerged[0]
    assert parser.contains == ["parser-experiment"]
    assert parser.decisions == ["Parser v2 replaces v1 (DEC-001)"]
    plans = {p.kind: p for p in parser.plans}
    assert (plans["plan"].done, plans["plan"].open) == (1, 2)
    assert plans["plan"].next_open == ["Offer review before the PR", "Merge"]
    assert plans["checkpoint"].next_step == "ask for review"
    leftover = {b.name: b for b in snapshot.leftover}
    assert set(leftover) == {"fix-scroll", "squashed"}
    assert leftover["fix-scroll"].not_on_default == 0
    assert leftover["squashed"].content_on_default is True
    assert snapshot.merged == ["merged-one"]


def test_snapshot_lists_open_ideas_with_derived_states(repo: Path) -> None:
    snapshot = collect(repo)

    assert [(i["id"], i["state"]) for i in snapshot.open_ideas] == [
        ("IDEA-001", "noted"),
        ("IDEA-002", "thought"),
        ("IDEA-003", "in engineering"),
    ]
    assert snapshot.closed_ideas == {"done": 1, "paused": 1, "discarded": 1}


def test_render_is_compact_and_says_leftover_is_done(repo: Path) -> None:
    text = render(collect(repo))

    assert "Branches not merged into main (newest first):\n- parser · last commit 2026-10-13 · 2 commits ahead" in text
    assert "      [ ] Offer review before the PR" in text
    assert "    checkpoint parser: next step: ask for review" in text
    assert "Already on main (cherry-picked or squash-merged = done; branch is leftover):" in text
    assert "- fix-scroll · last commit 2026-10-04 · same patches" in text
    assert "- squashed · last commit 2026-10-03 · same content" in text
    assert "Open ideas (3; closed: ❌ discarded 1, ✅ done 1, ⏸️ paused 1):" in text
    assert "- 💬 thought · Share via link (IDEA-002) · noted 2026-09-28 · detail ideas/share.md" in text
    assert "%" not in text


def test_uncommitted_work_and_worktrees_are_reported(repo: Path) -> None:
    (repo / "app.txt").write_text("v1\n# TODO: recently played\n")
    plan = repo / "docs/exec-plans/current/recent/plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("# Recent\n- [x] Model\n- [ ] Sidebar\n- [ ] Tests\n")
    git(repo, "worktree", "add", "-q", str(repo.parent / "scroll-wt"), "fix-scroll")
    (repo.parent / "scroll-wt" / "note.txt").write_text("wip\n")

    text = render(collect(repo))

    assert " M app.txt" in text
    assert "?? docs/exec-plans/" in text
    assert "    plan recent: 1 done, 2 open" in text
    assert "      [ ] Sidebar" in text
    assert "scroll-wt (fix-scroll)" in text
    assert "?? note.txt" in text
    assert "worktree " in text and "scroll-wt" in text.split("Already on main")[1]


def test_recent_plans_on_default_branch_are_measured_from_its_last_commit(repo: Path) -> None:
    commit(repo, {"docs/exec-plans/current/offline/plan.md": "# Offline\n- [x] Ship\n- [ ] iOS check\n"}, "offline", date="2026-10-07T12:00:00")
    commit(repo, {"docs/exec-plans/current/old/plan.md": "# Old\n- [ ] forgotten\n"}, "old", date="2026-10-08T12:00:00")
    git(repo, "commit", "-q", "--allow-empty", "-m", "later", date="2026-12-01T12:00:00")

    text = render(collect(repo))

    assert "Plans on main with open steps" not in text  # both are older than 30 days before the last commit
    commit(repo, {"docs/exec-plans/current/old/plan.md": "# Old\n- [ ] revisited\n"}, "revisit", date="2026-12-02T12:00:00")
    text = render(collect(repo))
    assert "Plans on main with open steps (changed in the last 30 days of activity):" in text
    assert "plan old: 0 done, 1 open" in text
    assert "plan offline" not in text


def test_repo_without_memory_or_extra_branches(tmp_path: Path) -> None:
    root = tmp_path / "plain"
    root.mkdir()
    git(root, "init", "-q", "-b", "master")
    git(root, "config", "user.email", "t@t")
    git(root, "config", "user.name", "t")
    commit(root, {"a.txt": "a\n"}, "init")

    text = render(collect(root))

    assert default_branch(root) == "master"
    assert "Branches not merged into master: none" in text
    assert "Uncommitted changes: none" in text
    assert "No product memory found" in text


def test_detached_head_and_missing_worktree(repo: Path) -> None:
    git(repo, "worktree", "add", "-q", str(repo.parent / "gone"), "parser-experiment")
    subprocess.run(["rm", "-rf", str(repo.parent / "gone")], check=True)
    git(repo, "checkout", "-q", "--detach", "HEAD")

    snapshot = collect(repo)

    assert snapshot.current.startswith("detached at ")
    assert any("missing on disk" in w["label"] for w in snapshot.worktrees)


def test_cli_where_text_json_and_not_a_repo(repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["where", str(repo)]) == 0
    assert "Default branch: main" in capsys.readouterr().out
    assert main(["where", str(repo), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["unmerged"][0]["name"] == "parser"
    outside = tmp_path / "nothing"
    outside.mkdir()
    assert main(["where", str(outside)]) == 1
    assert "not inside a git repository" in capsys.readouterr().out


def test_first_status_line_keeps_its_leading_space(repo: Path) -> None:
    (repo / "app.txt").write_text("changed\n")
    snapshot = collect(repo)
    lines = next(iter(snapshot.uncommitted.values()))
    assert lines == [" M app.txt"]


def test_parse_plan_counts_boxes() -> None:
    plan = parse_plan("x", "plan", "- [x] a\n  - [X] b\n* [ ] c\n- [ ] d\n- [ ] e\n- [ ] f\n")
    assert (plan.done, plan.open, plan.next_open) == (2, 4, ["c", "d", "e"])


def _plain_repo(tmp_path: Path, branch: str) -> Path:
    root = tmp_path / "r"
    root.mkdir()
    git(root, "init", "-q", "-b", branch)
    git(root, "config", "user.email", "t@t")
    git(root, "config", "user.name", "t")
    git(root, "config", "init.defaultBranch", "zzz-none")
    commit(root, {"a.txt": "a\n"}, "init")
    return root


def test_unknown_default_branch_is_flagged_and_can_be_configured(tmp_path: Path) -> None:
    root = _plain_repo(tmp_path, "develop")
    git(root, "checkout", "-qb", "feat")
    commit(root, {"f.txt": "f\n"}, "feat work")

    text = render(collect(root))
    assert "Default branch: feat (GUESSED" in text

    (root / "product-harness.yml").write_text("version: 2\nmemory_language: English\nmain_branch: develop\n")
    text = render(collect(root))
    assert "Default branch: develop ·" in text
    assert "- feat · " in text


def test_remote_default_is_used_when_local_branch_is_gone(tmp_path: Path) -> None:
    origin = _plain_repo(tmp_path, "main")
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(origin), str(clone)], check=True, capture_output=True)
    git(clone, "config", "user.email", "t@t")
    git(clone, "config", "user.name", "t")
    git(clone, "checkout", "-qb", "feat")
    commit(clone, {"f.txt": "f\n"}, "feat work")
    git(clone, "branch", "-D", "main")

    snapshot = collect(clone)
    assert snapshot.default_branch == "origin/main"
    assert [b.name for b in snapshot.unmerged] == ["feat"]
    assert not snapshot.default_guessed


def test_renamed_and_accented_uncommitted_plans_are_read(repo: Path) -> None:
    commit(repo, {"docs/exec-plans/current/old/plan.md": "# Old\n- [ ] keep\n"}, "old plan", date="2026-10-07T12:00:00")
    git(repo, "mv", "docs/exec-plans/current/old", "docs/exec-plans/current/ren")
    plan = repo / "docs/exec-plans/current/canción/plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("# Canción\n- [ ] paso\n")
    git(repo, "add", "docs/exec-plans/current/canción/plan.md")

    text = render(collect(repo))

    assert "plan canción: 0 done, 1 open" in text
    assert "plan ren: 0 done, 1 open" in text
    assert "docs/exec-plans/current/canción/plan.md" in text


def test_branches_on_the_same_commit_are_not_both_hidden(repo: Path) -> None:
    git(repo, "branch", "parser-copy", "parser")
    names = [b.name for b in collect(repo).unmerged]
    assert len(names) == 1 and names[0] in ("parser", "parser-copy")


def test_nested_branch_chain_shows_every_branch(repo: Path) -> None:
    git(repo, "checkout", "-qb", "a", "main")
    commit(repo, {"a.txt": "a\n"}, "a", date="2026-11-01T12:00:00")
    git(repo, "checkout", "-qb", "b")
    commit(repo, {"b.txt": "b\n"}, "b", date="2026-11-02T12:00:00")
    git(repo, "checkout", "-qb", "c")
    commit(repo, {"c.txt": "c\n"}, "c", date="2026-11-03T12:00:00")
    git(repo, "checkout", "-q", "main")

    snapshot = collect(repo)
    top = {b.name: b for b in snapshot.unmerged}
    assert "c" in top and "a" not in top and "b" not in top
    assert sorted(top["c"].contains) == ["a", "b"]
