"""`product-harness setup`: install product memory and its rule in a target repo.

Idempotent. It never touches instructions outside its own markers and never
touches an old (v1) discovery corpus: that goes through docs/MIGRATION.md first.
When anything looks off (broken markers, unreadable config), it stops and
changes nothing.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .memory import MEMORY_DIR

START = "<!-- product-memory:start -->"
END = "<!-- product-memory:end -->"
BLOCK = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
CLAUDE_IMPORT = re.compile(r"^@AGENTS\.md\s*$", re.MULTILINE)
CONFIG = "product-harness.yml"
CONFIG_VERSION = 2
LEGACY_MARKERS = (
    MEMORY_DIR / "STATUS.md",
    MEMORY_DIR / "PRODUCT_LANDSCAPE.md",
    MEMORY_DIR / "decisions" / "decision-log.md",
    MEMORY_DIR / "opportunities",
    MEMORY_DIR / "features",
)


def templates_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "templates" / "memory"


@dataclass
class SetupReport:
    root: Path
    changes: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    legacy: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def blocked(self) -> bool:
        return bool(self.legacy or self.problems)


def legacy_files(root: Path) -> list[str]:
    return [str(p) for p in LEGACY_MARKERS if (root / p).exists()]


def rule_block() -> str:
    rule = (templates_dir() / "rule.md").read_text(encoding="utf-8").strip()
    return f"{START}\n{rule}\n{END}"


def _read(path: Path) -> str | None:
    # newline="" keeps the file's own line endings (CRLF stays CRLF).
    if not path.exists():
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return handle.read()


def _write(report: SetupReport, path: Path, text: str, dry_run: bool, what: str) -> None:
    relative = path.relative_to(report.root)
    if _read(path) == text:
        report.unchanged.append(str(relative))
        return
    report.changes.append(f"{relative}: {what}")
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as handle:
            handle.write(text)


def _newline(text: str | None) -> str:
    return "\r\n" if text and "\r\n" in text else "\n"


def marker_problem(text: str) -> str | None:
    starts, ends = text.count(START), text.count(END)
    if (starts, ends) == (0, 0):
        return None
    if (starts, ends) != (1, 1) or text.index(START) > text.index(END):
        return (
            f"AGENTS.md has {starts} start and {ends} end product-memory markers; expected one of each, in order. "
            "Fix them by hand (or delete both and the text between them), then run setup again."
        )
    return None


def _agents_text(current: str | None) -> tuple[str, str]:
    nl = _newline(current)
    block = rule_block().replace("\n", nl)
    if current is None:
        return f"# AGENTS{nl}{nl}{block}{nl}", "created with the Product memory rule"
    if BLOCK.search(current):
        return BLOCK.sub(lambda _: block, current), "updated the Product memory rule"
    separator = "" if current.endswith(nl * 2) else (nl if current.endswith(nl) else nl * 2)
    return f"{current}{separator}{block}{nl}", "added the Product memory rule at the end"


def _claude_text(current: str | None) -> tuple[str, str] | None:
    if current is None:
        return "@AGENTS.md\n", "created; imports AGENTS.md so Claude Code loads the rule"
    if CLAUDE_IMPORT.search(current):
        return None
    nl = _newline(current)
    separator = "" if current.endswith(nl) or not current else nl
    return f"{current}{separator}{nl}@AGENTS.md{nl}", "added `@AGENTS.md` so Claude Code loads the rule"


def _load_config(path: Path, report: SetupReport) -> dict | None:
    text = _read(path)
    if text is None:
        return {}
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        report.problems.append(f"{CONFIG} is not valid YAML ({error.__class__.__name__}); fix it, then run setup again.")
        return None
    return data if isinstance(data, dict) else {}


def _backup_path(root: Path) -> Path:
    archive = root / MEMORY_DIR / "archive"
    candidate = archive / "product-harness.v1.yml"
    count = 1
    while candidate.exists():
        count += 1
        candidate = archive / f"product-harness.v1.{count}.yml"
    return candidate


def _config(root: Path, language: str | None, existing: dict, report: SetupReport, dry_run: bool) -> str:
    path = root / CONFIG
    is_current = existing.get("version") == CONFIG_VERSION
    chosen = language or (existing.get("memory_language") if is_current else None) or "English"
    chosen = str(chosen)
    if path.exists() and not is_current:
        backup = _backup_path(root)
        report.changes.append(f"{CONFIG}: old configuration moved to {backup.relative_to(root)}")
        if not dry_run:
            backup.parent.mkdir(parents=True, exist_ok=True)
            backup.write_bytes(path.read_bytes())
    # Keep any other keys the owner set (e.g. main_branch) on a current config.
    data = dict(existing) if is_current else {}
    data.update({"version": CONFIG_VERSION, "memory_language": chosen})
    ordered = {"version": data.pop("version"), "memory_language": data.pop("memory_language"), **data}
    text = yaml.safe_dump(ordered, allow_unicode=True, sort_keys=False)
    _write(report, path, text, dry_run, f"memory language {chosen}")
    return chosen


def setup_target(target: str | Path = ".", language: str | None = None, dry_run: bool = False) -> SetupReport:
    root = Path(target).expanduser().resolve()
    report = SetupReport(root=root)
    if not root.is_dir():
        report.problems.append(f"{root} is not an existing directory.")
        return report
    report.legacy = legacy_files(root)
    if report.legacy:
        return report

    agents = root / "AGENTS.md"
    claude = root / "CLAUDE.md"
    agents_current = _read(agents)
    if agents_current is not None and (problem := marker_problem(agents_current)):
        report.problems.append(problem)
    existing = _load_config(root / CONFIG, report)
    if report.problems:
        return report

    chosen = _config(root, language, existing or {}, report, dry_run)
    memory = root / MEMORY_DIR
    for name in ("decisions.md", "ideas.md"):
        path = memory / name
        if path.exists():
            report.unchanged.append(str(path.relative_to(root)))
        else:
            text = (templates_dir() / name).read_text(encoding="utf-8").replace("{language}", chosen)
            _write(report, path, text, dry_run, "created")
    ideas_dir = memory / "ideas"
    if not ideas_dir.exists():
        _write(report, ideas_dir / ".gitkeep", "", dry_run, "created")

    text, what = _agents_text(agents_current)
    _write(report, agents, text, dry_run, what)

    if claude.exists() and agents.exists() and claude.resolve() == agents.resolve():
        # CLAUDE.md is a link to AGENTS.md: Claude Code already reads the rule.
        report.unchanged.append("CLAUDE.md (links to AGENTS.md)")
        return report
    result = _claude_text(_read(claude))
    if result is None:
        report.unchanged.append("CLAUDE.md")
    else:
        _write(report, claude, result[0], dry_run, result[1])
    return report


def format_report(report: SetupReport, dry_run: bool) -> str:
    if report.legacy:
        lines = ["This project still uses the old product discovery layout:"]
        lines += [f"- {path}" for path in report.legacy]
        lines.append("Nothing was changed. Migrate it first: see docs/MIGRATION.md in the Product Discovery Harness.")
        return "\n".join(lines)
    if report.problems:
        return "\n".join(["Nothing was changed:", *[f"- {p}" for p in report.problems]])
    title = "Would change:" if dry_run else "Changed:"
    lines = [title, *[f"- {c}" for c in report.changes]] if report.changes else ["Already set up; nothing to change."]
    if not dry_run and report.changes:
        lines.append("Next: open a new agent session in this repo and ask \"where was I?\" or note an idea.")
    return "\n".join(lines)
