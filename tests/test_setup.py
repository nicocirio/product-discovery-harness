"""`product-harness setup`: installs memory and the rule without touching anything else."""
from __future__ import annotations

from pathlib import Path

import pytest

from product_discovery_harness.cli import main
from product_discovery_harness.memory import check_memory
from product_discovery_harness.setup import END, START, rule_block, setup_target


def read(root: Path, name: str) -> str:
    return (root / name).read_text(encoding="utf-8")


def test_empty_target_gets_memory_rule_import_and_config(tmp_path: Path) -> None:
    report = setup_target(tmp_path, language="Spanish")

    assert not report.blocked
    assert read(tmp_path, "AGENTS.md").startswith(f"# AGENTS\n\n{START}\n## Product memory")
    assert read(tmp_path, "CLAUDE.md") == "@AGENTS.md\n"
    assert read(tmp_path, "product-harness.yml") == "version: 2\nmemory_language: Spanish\n"
    assert "language: Spanish." in read(tmp_path, "docs/product-discovery/ideas.md")
    assert "language: Spanish." in read(tmp_path, "docs/product-discovery/decisions.md")
    assert (tmp_path / "docs/product-discovery/ideas/.gitkeep").exists()
    assert check_memory(tmp_path).errors == []


def test_existing_instructions_are_kept_outside_the_markers(tmp_path: Path) -> None:
    agents = "# AGENTS\n\nRun `make test`.\n"
    claude = "# Claude\n\nPrefer small commits.\n"
    (tmp_path / "AGENTS.md").write_text(agents)
    (tmp_path / "CLAUDE.md").write_text(claude)

    setup_target(tmp_path)

    new_agents = read(tmp_path, "AGENTS.md")
    assert new_agents.startswith(agents)
    assert new_agents.endswith(f"{END}\n")
    assert read(tmp_path, "CLAUDE.md") == claude + "\n@AGENTS.md\n"


def test_second_run_changes_nothing_and_rule_is_refreshed_in_place(tmp_path: Path) -> None:
    setup_target(tmp_path)
    first = {name: read(tmp_path, name) for name in ("AGENTS.md", "CLAUDE.md", "product-harness.yml")}

    report = setup_target(tmp_path)

    assert report.changes == []
    assert {name: read(tmp_path, name) for name in first} == first

    outdated = first["AGENTS.md"].replace("## Product memory", "## Product memory (old text)")
    (tmp_path / "AGENTS.md").write_text(outdated + "\nMore notes after the block.\n")
    report = setup_target(tmp_path)
    assert report.changes == ["AGENTS.md: updated the Product memory rule"]
    refreshed = read(tmp_path, "AGENTS.md")
    assert "(old text)" not in refreshed
    assert refreshed.count(START) == 1
    assert refreshed.endswith("More notes after the block.\n")


def test_existing_memory_files_and_language_are_kept(tmp_path: Path) -> None:
    setup_target(tmp_path, language="Spanish")
    ideas = tmp_path / "docs/product-discovery/ideas.md"
    ideas.write_text(ideas.read_text() + "\n### IDEA-001 · Modo ensayo\n- noted: 2026-12-01\n- intent: Practicar con metrónomo.\n")

    setup_target(tmp_path)

    assert "IDEA-001" in ideas.read_text()
    assert read(tmp_path, "product-harness.yml") == "version: 2\nmemory_language: Spanish\n"


def test_claude_import_already_present_is_not_duplicated(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("Notes\n@AGENTS.md\n")
    report = setup_target(tmp_path)
    assert read(tmp_path, "CLAUDE.md") == "Notes\n@AGENTS.md\n"
    assert "CLAUDE.md" in report.unchanged


def test_dry_run_writes_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["setup", str(tmp_path), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("Would change:")
    assert "- AGENTS.md: created with the Product memory rule" in out
    assert list(tmp_path.iterdir()) == []


def test_old_layout_blocks_setup_and_points_to_migration(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    status = tmp_path / "docs/product-discovery/STATUS.md"
    status.parent.mkdir(parents=True)
    status.write_text("# Status\n")
    (tmp_path / "AGENTS.md").write_text("# Mine\n")

    assert main(["setup", str(tmp_path)]) == 1

    out = capsys.readouterr().out
    assert "old product discovery layout" in out
    assert "docs/MIGRATION.md" in out
    assert read(tmp_path, "AGENTS.md") == "# Mine\n"
    assert not (tmp_path / "product-harness.yml").exists()


def test_old_config_is_archived_after_migration(tmp_path: Path) -> None:
    (tmp_path / "product-harness.yml").write_text("version: 1\nmode: brownfield\n")

    report = setup_target(tmp_path)

    assert read(tmp_path, "docs/product-discovery/archive/product-harness.v1.yml") == "version: 1\nmode: brownfield\n"
    assert read(tmp_path, "product-harness.yml") == "version: 2\nmemory_language: English\n"
    assert any("old configuration moved" in c for c in report.changes)


def test_rule_stays_short_and_carries_the_pilot_fixes() -> None:
    block = rule_block()
    assert len(block.splitlines()) <= 120
    for phrase in (
        "product-harness where",
        "Write only the record asked for",
        "same or",
        "Never edit the text of an active",
        "plain words first, ID in parentheses",
        "Reply in the owner's",
        "answer from the active decisions",
    ):
        assert phrase in " ".join(block.split()), phrase


def test_orphan_start_marker_blocks_and_never_deletes_user_text(tmp_path: Path) -> None:
    original = f"# AGENTS\n\n{START}\nold rule\n\n## My team rules\n- never push on Friday\n"
    (tmp_path / "AGENTS.md").write_text(original)

    for _ in range(2):
        report = setup_target(tmp_path)
        assert report.blocked
        assert "1 start and 0 end" in report.problems[0]
    assert read(tmp_path, "AGENTS.md") == original
    assert not (tmp_path / "product-harness.yml").exists()


def test_duplicate_blocks_are_refused(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text(f"{START}\na\n{END}\nmine\n{START}\nb\n{END}\n")
    assert setup_target(tmp_path).blocked


def test_invalid_yaml_config_blocks_without_touching_backups(tmp_path: Path) -> None:
    (tmp_path / "product-harness.yml").write_text("version: 1\nmode: brownfield\n")
    setup_target(tmp_path, language="Español")
    (tmp_path / "product-harness.yml").write_text("version: 2\nmemory_language: Español\nfoo: [unclosed\n")

    report = setup_target(tmp_path)

    assert report.blocked and "not valid YAML" in report.problems[0]
    assert read(tmp_path, "docs/product-discovery/archive/product-harness.v1.yml") == "version: 1\nmode: brownfield\n"
    assert "foo: [unclosed" in read(tmp_path, "product-harness.yml")


def test_second_old_config_gets_its_own_backup(tmp_path: Path) -> None:
    archive = tmp_path / "docs/product-discovery/archive"
    archive.mkdir(parents=True)
    (archive / "product-harness.v1.yml").write_text("first\n")
    (tmp_path / "product-harness.yml").write_text("version: 1\n")

    setup_target(tmp_path)

    assert (archive / "product-harness.v1.yml").read_text() == "first\n"
    assert (archive / "product-harness.v1.2.yml").read_text() == "version: 1\n"


def test_claude_symlink_to_agents_is_left_alone(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("# AGENTS\n")
    (tmp_path / "CLAUDE.md").symlink_to("AGENTS.md")

    setup_target(tmp_path)

    assert "@AGENTS.md" not in read(tmp_path, "AGENTS.md")
    assert (tmp_path / "CLAUDE.md").is_symlink()


def test_crlf_files_keep_their_line_endings(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_bytes(b"# AGENTS\r\n\r\nRun tests.\r\n")
    (tmp_path / "CLAUDE.md").write_bytes(b"# Claude\r\n")

    setup_target(tmp_path)

    agents = (tmp_path / "AGENTS.md").read_bytes()
    assert agents.startswith(b"# AGENTS\r\n\r\nRun tests.\r\n")
    assert b"\n" not in agents.replace(b"\r\n", b"")
    assert (tmp_path / "CLAUDE.md").read_bytes() == b"# Claude\r\n\r\n@AGENTS.md\r\n"
    assert setup_target(tmp_path).changes == []


def test_language_is_written_as_safe_yaml(tmp_path: Path) -> None:
    import yaml

    setup_target(tmp_path, language="no")
    assert yaml.safe_load(read(tmp_path, "product-harness.yml")) == {"version": 2, "memory_language": "no"}


def test_missing_target_directory_is_not_created(tmp_path: Path) -> None:
    report = setup_target(tmp_path / "typo")
    assert report.blocked and "not an existing directory" in report.problems[0]
    assert not (tmp_path / "typo").exists()


def test_extra_config_keys_survive_a_rerun(tmp_path: Path) -> None:
    (tmp_path / "product-harness.yml").write_text("version: 2\nmemory_language: Español\nmain_branch: develop\n")
    setup_target(tmp_path)
    assert read(tmp_path, "product-harness.yml") == "version: 2\nmemory_language: Español\nmain_branch: develop\n"
