"""Product memory: decisions and ideas stored as plain Markdown in the target repo.

Format reference: docs/MEMORY_FORMAT.md. Field keys are fixed English words so
tools can read them; field values are written in the project's memory language.
"""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

MEMORY_DIR = Path("docs/product-discovery")
DECISIONS_FILE = "decisions.md"
IDEAS_FILE = "ideas.md"

HEADING = re.compile(r"^###\s+((DEC|IDEA)-(\d+))\s*[·:\-–—]\s*(.+?)\s*$")
LOOSE_HEADING = re.compile(r"^###\s+(DEC|IDEA)-")
FIELD = re.compile(r"^- ([a-z][a-z ]*?)(?:\s*\([^)]*\))?:\s?(.*)$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DEC_ID = re.compile(r"DEC-\d+")
STATUS = re.compile(r"^(active|(?:partially )?superseded by (DEC-\d+)\b.*)$")
CLOSURE = re.compile(r"^(?:done (\d{4}-\d{2}-\d{2})\s*\((?:merged|cherry-picked) ([0-9a-f]{7,40})\)|paused: .+|discarded: .+)$")

DECISION_REQUIRED = ("status", "date", "rule", "why", "rejected", "areas", "scope")
IDEA_REQUIRED = ("noted", "intent")

IDEA_STATES = {
    "noted": "💡",
    "thought": "💬",
    "in engineering": "🔨",
    "done": "✅",
    "paused": "⏸️",
    "discarded": "❌",
}


@dataclass
class Record:
    id: str
    title: str
    line: int
    fields: dict[str, str] = field(default_factory=dict)

    def get(self, key: str) -> str:
        return self.fields.get(key, "").strip()


@dataclass
class Memory:
    root: Path
    decisions: list[Record] = field(default_factory=list)
    ideas: list[Record] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def memory_dir(self) -> Path:
        return self.root / MEMORY_DIR


def parse_records(text: str, prefix: str, source: str, errors: list[str]) -> list[Record]:
    """Parse `### PREFIX-nnn · Title` blocks and their top-level `- key: value` fields."""
    records: list[Record] = []
    current: Record | None = None
    last_key: str | None = None
    fence_line = 0  # line where an open fence started, 0 when none
    fence_in_entry = False
    for number, line in enumerate(text.splitlines(), start=1):
        is_fence = line.lstrip().startswith(("```", "~~~"))
        if fence_line:
            if is_fence:
                fence_line = 0
            if fence_in_entry and current is not None and last_key:
                current.fields[last_key] += " " + line.strip()
            continue
        if is_fence:
            # Outside an entry, fenced text (e.g. the format example in a file
            # header) is never parsed. Inside one, it belongs to the last field.
            fence_line, fence_in_entry = number, current is not None and last_key is not None
            if fence_in_entry:
                current.fields[last_key] += " " + line.strip()
            continue
        if line.startswith("### "):
            match = HEADING.match(line)
            if match and match.group(2) == prefix:
                current = Record(id=match.group(1), title=match.group(4), line=number)
                records.append(current)
                last_key = None
                continue
            if LOOSE_HEADING.match(line):
                errors.append(f"{source}:{number}: malformed heading; expected '### {prefix}-nnn · Title'")
            current = None
            continue
        if line.startswith(("## ", "# ", "---")):
            current = None
            continue
        if current is None:
            continue
        match = FIELD.match(line)
        if match:
            last_key = match.group(1).strip()
            if last_key in current.fields:
                errors.append(f"{source}:{number}: {current.id} repeats field '{last_key}'")
            current.fields[last_key] = match.group(2)
        elif last_key and line.startswith((" ", "\t")) and line.strip():
            current.fields[last_key] += " " + line.strip()
    if fence_line:
        errors.append(f"{source}:{fence_line}: code fence is never closed; everything after it is ignored")
    return records


def idea_state(idea: Record) -> str:
    """Derive an idea's state; it is never typed by hand."""
    closure = idea.get("closure")
    if closure.startswith("done"):
        return "done"
    if closure.startswith("paused"):
        return "paused"
    if closure.startswith("discarded"):
        return "discarded"
    if idea.get("engineering"):
        return "in engineering"
    if idea.get("detail"):
        return "thought"
    return "noted"


def first_path(value: str) -> str:
    """A path field may carry a note after the path: `docs/x (branch y)`."""
    return value.split()[0] if value.strip() else ""


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _local_branches(root: Path) -> list[str]:
    result = _git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads")
    return result.stdout.split() if result.returncode == 0 else []


def _path_on_any_branch(root: Path, path: str, branches: list[str]) -> bool:
    return any(_git(root, "cat-file", "-e", f"{branch}:{path}").returncode == 0 for branch in branches)


def load_memory(target: str | Path = ".") -> Memory:
    root = Path(target).resolve()
    memory = Memory(root=root)
    for name, prefix, bucket in ((DECISIONS_FILE, "DEC", memory.decisions), (IDEAS_FILE, "IDEA", memory.ideas)):
        path = memory.memory_dir / name
        if not path.exists():
            memory.errors.append(f"{MEMORY_DIR / name}: missing (run `product-harness setup`)")
            continue
        bucket.extend(parse_records(path.read_text(encoding="utf-8"), prefix, str(MEMORY_DIR / name), memory.errors))
    return memory


def check_memory(target: str | Path = ".") -> Memory:
    """Load the memory and validate formats and cross references."""
    memory = load_memory(target)
    _check_decisions(memory)
    _check_ideas(memory)
    return memory


def _required(record: Record, keys: tuple[str, ...], source: str, errors: list[str]) -> None:
    for key in keys:
        if not record.get(key):
            errors.append(f"{source}:{record.line}: {record.id} is missing '{key}'")


def _duplicates(records: list[Record], source: str, errors: list[str]) -> None:
    seen: dict[str, int] = {}
    for record in records:
        if record.id in seen:
            errors.append(f"{source}:{record.line}: duplicate {record.id} (first at line {seen[record.id]})")
        seen.setdefault(record.id, record.line)


def _check_decisions(memory: Memory) -> None:
    source = str(MEMORY_DIR / DECISIONS_FILE)
    errors, warnings = memory.errors, memory.warnings
    by_id = {d.id: d for d in memory.decisions}
    _duplicates(memory.decisions, source, errors)
    for decision in memory.decisions:
        where = f"{source}:{decision.line}: {decision.id}"
        _required(decision, DECISION_REQUIRED, source, errors)
        date = decision.get("date")
        if date and not DATE.match(date):
            errors.append(f"{where} date '{date}' is not YYYY-MM-DD")
        scope = decision.get("scope")
        if scope and scope != "main" and not re.match(r"^branch:\S+$", scope):
            errors.append(f"{where} scope must be 'main' or 'branch:<name>', got '{scope}'")
        status = decision.get("status")
        if status:
            match = STATUS.match(status)
            if not match:
                errors.append(f"{where} status must be 'active', 'superseded by DEC-x' or 'partially superseded by DEC-x (which part)'")
            elif match.group(2):
                successor = by_id.get(match.group(2))
                if successor is None:
                    errors.append(f"{where} is superseded by {match.group(2)}, which does not exist")
                elif decision.id not in DEC_ID.findall(successor.get("replaces")):
                    warnings.append(f"{where} is superseded by {successor.id}, but {successor.id} does not list it in 'replaces'")
                if status.startswith("partially") and "(" not in status:
                    warnings.append(f"{where} is partially superseded; say which part in parentheses")
        for replaced_id in DEC_ID.findall(decision.get("replaces")):
            replaced = by_id.get(replaced_id)
            if replaced is None:
                errors.append(f"{where} replaces {replaced_id}, which does not exist")
            elif decision.id not in DEC_ID.findall(replaced.get("status")):
                errors.append(f"{where} replaces {replaced_id}, but {replaced_id} is not marked as superseded by {decision.id}")


def _check_ideas(memory: Memory) -> None:
    source = str(MEMORY_DIR / IDEAS_FILE)
    errors, warnings = memory.errors, memory.warnings
    _duplicates(memory.ideas, source, errors)
    branches: list[str] | None = None
    for idea in memory.ideas:
        where = f"{source}:{idea.line}: {idea.id}"
        _required(idea, IDEA_REQUIRED, source, errors)
        noted = idea.get("noted")
        if noted and not DATE.match(noted):
            errors.append(f"{where} noted '{noted}' is not YYYY-MM-DD")
        detail = first_path(idea.get("detail"))
        if detail and not (memory.memory_dir / detail).exists():
            errors.append(f"{where} detail file '{detail}' does not exist (relative to {MEMORY_DIR})")
        engineering = first_path(idea.get("engineering"))
        if engineering and not (memory.root / engineering).exists():
            if branches is None:
                branches = _local_branches(memory.root)
            if not _path_on_any_branch(memory.root, engineering, branches):
                errors.append(f"{where} engineering path '{engineering}' was not found on any local branch")
        closure = idea.get("closure")
        if closure:
            match = CLOSURE.match(closure)
            if not match:
                errors.append(f"{where} closure must be 'done YYYY-MM-DD (merged <sha>)', 'paused: <reason>' or 'discarded: <reason>'")
            elif match.group(2) and _git(memory.root, "cat-file", "-e", f"{match.group(2)}^{{commit}}").returncode != 0:
                warnings.append(f"{where} closure cites commit {match.group(2)}, which is not in this repository")


def format_check(memory: Memory) -> str:
    open_ideas = sum(1 for idea in memory.ideas if idea_state(idea) not in ("done", "paused", "discarded"))
    active = sum(1 for d in memory.decisions if d.get("status") == "active")
    lines = [f"Decisions: {len(memory.decisions)} ({active} active) · Ideas: {len(memory.ideas)} ({open_ideas} open)"]
    lines += [f"error: {e}" for e in memory.errors]
    lines += [f"warning: {w}" for w in memory.warnings]
    lines.append("Memory check failed." if memory.errors else "Memory check passed.")
    return "\n".join(lines)
