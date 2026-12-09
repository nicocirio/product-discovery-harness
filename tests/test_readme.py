"""The public guides stay in sync with the shipped skills and commands, in both languages."""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
README_PATHS = (ROOT / "README.md", ROOT / "README.es.md")
SKILLS = ("$product-resume", "$product-think", "$product-deliver")
COMMANDS = ("product-harness setup", "product-harness where", "product-harness check")


@pytest.mark.parametrize("readme_path", README_PATHS)
def test_guides_cover_every_skill_and_command(readme_path: Path) -> None:
    content = readme_path.read_text(encoding="utf-8")
    for name in SKILLS + COMMANDS:
        assert name in content, name


@pytest.mark.parametrize("readme_path", README_PATHS)
def test_guides_explain_the_engineering_boundary_and_memory_format(readme_path: Path) -> None:
    content = readme_path.read_text(encoding="utf-8")
    assert "https://github.com/Simon-Initiative/harness" in content
    assert "mermaid" in content
    assert "docs/MEMORY_FORMAT.md" in content
    assert "docs/MIGRATION.md" in content
    assert "$harness-analyze" in content


@pytest.mark.parametrize("readme_path", README_PATHS)
def test_guides_do_not_mention_removed_skills_or_commands(readme_path: Path) -> None:
    content = readme_path.read_text(encoding="utf-8")
    for removed in ("$product-talk", "$product-bootstrap", "$product-landscape", "product-harness bootstrap", "STATUS.md is"):
        assert removed not in content


def test_linked_docs_exist() -> None:
    for name in ("docs/MEMORY_FORMAT.md", "docs/MIGRATION.md"):
        assert (ROOT / name).is_file(), name
