"""Contract checks for the three product skills (routing, effort and pilot fixes)."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {"resume": ("product-resume", "medium"), "think": ("product-think", "high"), "deliver": ("product-deliver", "high")}


def frontmatter_and_body(folder: str) -> tuple[dict, str]:
    text = (ROOT / "skills" / folder / "SKILL.md").read_text(encoding="utf-8")
    _, raw, body = text.split("---", 2)
    return yaml.safe_load(raw), " ".join(body.split())


def test_exactly_three_skills_ship() -> None:
    assert sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")) == sorted(SKILLS)
    assert not (ROOT / "agents").exists()


@pytest.mark.parametrize("folder", sorted(SKILLS))
def test_frontmatter_routes_in_both_languages_and_sets_effort(folder: str) -> None:
    meta, _ = frontmatter_and_body(folder)
    name, effort = SKILLS[folder]

    assert meta["name"] == name
    assert meta["effort"] == effort
    description = meta["description"]
    assert len(description) <= 1024
    assert "Not for" in description
    assert any(word in description for word in ("¿", "anotá", "construyamos", "estaba"))  # Spanish triggers
    assert any(word in description for word in ("where was I", "write this idea down", "build it"))  # English triggers
    others = [n for f, (n, _) in SKILLS.items() if f != folder]
    assert all(other in description for other in others), "each skill names its siblings in 'Not for'"


def test_resume_runs_where_first_and_never_writes() -> None:
    _, body = frontmatter_and_body("resume")
    assert "Run `product-harness where` once" in body
    assert "Do not read all of `decisions.md`" in body
    assert '"Already on <default branch>"' in body and "cherry-picked or squash-merged" in body
    assert "GUESSED" in body and "main_branch:" in body
    assert "No percentages" in body
    assert "## Writing None." in body


def test_think_carries_write_discipline_and_similar_idea_question() -> None:
    _, body = frontmatter_and_body("think")
    assert "Same idea, or a different one?" in body
    assert "Never merge it into the existing idea" in body
    assert "Write only that record." in body
    assert "the text of any active decision" in body
    assert "change **only** the old entry's `status`" in body
    assert "apply them only if the owner says yes" in body
    assert "⚠️ **Careful: this clashes with something you decided.**" in body
    assert "plain words first, ID in parentheses" in body


def test_deliver_closes_only_on_merge_evidence_and_links_engineering() -> None:
    _, body = frontmatter_and_body("deliver")
    assert "Never write `done` without that evidence" in body
    assert "already on the main branch (cherry-pick or squash)" in body
    assert "$harness-analyze" in body and "$harness-work" in body
    assert "The engineering harness owns the PRD, requirements and plans" in body
    assert "write nothing" in body.lower()
