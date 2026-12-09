"""`product-harness where`: one read-only snapshot for "where was I?".

It gathers every piece of git evidence an agent needs to resume a project in a
single call: the default branch, uncommitted work in every worktree, unmerged
branches (checked by patch, so cherry-picks and squash merges count as done),
open plan steps per branch, branch-scoped decisions and open ideas.
"""
from __future__ import annotations

import json
import re
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .memory import IDEA_STATES, MEMORY_DIR, first_path, idea_state, load_memory

PLAN_GLOB = "docs/exec-plans/current"
PLAN_FILE = re.compile(r"^docs/exec-plans/current/([^/]+)/(plan|checkpoint)\.md$")
OPEN_BOX = re.compile(r"^\s*[-*] \[ \]\s*(.*)$")
DONE_BOX = re.compile(r"^\s*[-*] \[[xX]\]")
CHECKPOINT_NEXT = re.compile(r"^- next step:\s*(.+)$", re.MULTILINE)
RECENT_DAYS = 30
MAX_OPEN_STEPS = 3


@dataclass
class Plan:
    work_item: str
    kind: str
    done: int = 0
    open: int = 0
    next_open: list[str] = field(default_factory=list)
    next_step: str = ""


@dataclass
class Branch:
    name: str
    last_date: str
    ahead: int
    not_on_default: int
    content_on_default: bool = False
    worktree: str = ""
    contains: list[str] = field(default_factory=list)
    plans: list[Plan] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)


@dataclass
class Snapshot:
    root: str
    default_branch: str
    default_last: str
    current: str
    default_guessed: bool = False
    uncommitted: dict[str, list[str]] = field(default_factory=dict)
    uncommitted_plans: list[Plan] = field(default_factory=list)
    worktrees: list[dict[str, str]] = field(default_factory=list)
    unmerged: list[Branch] = field(default_factory=list)
    leftover: list[Branch] = field(default_factory=list)
    merged: list[str] = field(default_factory=list)
    default_plans: list[Plan] = field(default_factory=list)
    open_ideas: list[dict[str, str]] = field(default_factory=list)
    closed_ideas: dict[str, int] = field(default_factory=dict)
    memory_note: str = ""


class NotARepository(Exception):
    pass


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def _status(path: Path) -> list[tuple[str, str]]:
    """(XY code, path) per entry. -z keeps paths raw (no quoting of spaces or accents)."""
    result = subprocess.run(["git", "-C", str(path), "status", "--porcelain", "-z"], capture_output=True, text=True)
    if result.returncode != 0:
        return []
    entries, parts = [], iter(result.stdout.split("\0"))
    for part in parts:
        if not part:
            continue
        code, file = part[:2], part[3:]
        if code[0] in "RC":
            next(parts, None)  # the original path of a rename or copy
        entries.append((code, file))
    return entries


def _ok(root: Path, *args: str) -> bool:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True).returncode == 0


def _has(root: Path, ref: str) -> bool:
    return _ok(root, "show-ref", "--verify", "--quiet", ref)


def _configured_main_branch(root: Path) -> str:
    path = root / "product-harness.yml"
    if not path.exists():
        return ""
    try:
        import yaml

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        return ""
    value = data.get("main_branch") if isinstance(data, dict) else None
    return str(value) if value else ""


def default_branch(root: Path) -> str:
    """The project's main branch: origin/HEAD, then main/master, then init.defaultBranch.

    Returns a local branch name when one exists, otherwise the remote-tracking ref
    (e.g. `origin/main`), so work is never measured against a feature branch.
    """
    names: list[str] = []
    configured_main = _configured_main_branch(root)
    if configured_main:
        names.append(configured_main)
    remote_head = _git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if remote_head:
        names.append(remote_head.split("/", 1)[-1])
    names += ["main", "master"]
    configured = _git(root, "config", "--get", "init.defaultBranch")
    if configured:
        names.append(configured)
    for name in names:
        if _has(root, f"refs/heads/{name}"):
            return name
    for name in names:
        if _has(root, f"refs/remotes/origin/{name}"):
            return f"origin/{name}"
    return _git(root, "branch", "--show-current") or "HEAD"


def parse_plan(work_item: str, kind: str, text: str) -> Plan:
    plan = Plan(work_item=work_item, kind=kind)
    for line in text.splitlines():
        match = OPEN_BOX.match(line)
        if match:
            plan.open += 1
            if len(plan.next_open) < MAX_OPEN_STEPS:
                plan.next_open.append(match.group(1).strip())
        elif DONE_BOX.match(line):
            plan.done += 1
    if kind == "checkpoint":
        match = CHECKPOINT_NEXT.search(text)
        plan.next_step = match.group(1).strip() if match else ""
    return plan


def _plans_at(root: Path, ref: str, paths: list[str]) -> list[Plan]:
    plans = []
    for path in sorted(set(paths)):
        match = PLAN_FILE.match(path)
        if not match:
            continue
        text = _git(root, "show", f"{ref}:{path}")
        if text:
            plans.append(parse_plan(match.group(1), match.group(2), text))
    return plans


def _worktrees(root: Path) -> list[dict[str, str]]:
    worktrees, current = [], {}
    for line in _git(root, "worktree", "list", "--porcelain").splitlines() + [""]:
        if not line:
            if current:
                worktrees.append(current)
            current = {}
            continue
        key, _, value = line.partition(" ")
        if key == "worktree":
            current["path"] = value
        elif key == "branch":
            current["branch"] = value.removeprefix("refs/heads/")
        elif key in ("detached", "prunable"):
            current[key] = "yes"
    return worktrees


def _uncommitted_plans(path: Path, entries: list[tuple[str, str]]) -> list[Plan]:
    plans = []
    for _, file in entries:
        candidates = [file]
        if file.endswith("/"):
            candidates = [str(p.relative_to(path)) for p in (path / file).rglob("*.md")]
        for candidate in candidates:
            match = PLAN_FILE.match(candidate)
            full = path / candidate
            if match and full.is_file():
                plans.append(parse_plan(match.group(1), match.group(2), full.read_text(encoding="utf-8")))
    return plans


def collect(target: str | Path = ".") -> Snapshot:
    root = Path(target).resolve()
    top = _git(root, "rev-parse", "--show-toplevel")
    if not top:
        raise NotARepository(f"{root} is not inside a git repository")
    root = Path(top)
    base = default_branch(root)
    current_branch = _git(root, "branch", "--show-current")
    snapshot = Snapshot(
        root=str(root),
        default_branch=base,
        default_last=_git(root, "log", "-1", "--date=short", "--format=%ad %s", base),
        current=current_branch or f"detached at {_git(root, 'rev-parse', '--short', 'HEAD')}",
    )
    snapshot.default_guessed = base not in ("main", "master", "origin/main", "origin/master") and base != _configured_main_branch(root) \
        and not _git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").endswith(f"/{base.removeprefix('origin/')}") \
        and base != _git(root, "config", "--get", "init.defaultBranch")

    worktree_of: dict[str, str] = {}
    for worktree in _worktrees(root):
        path = Path(worktree["path"])
        label = f"{worktree['path']} ({worktree.get('branch', 'detached')})"
        if worktree.get("prunable") or not path.exists():
            label += " · missing on disk"
        snapshot.worktrees.append({"path": worktree["path"], "branch": worktree.get("branch", "detached"), "label": label})
        if "branch" in worktree:
            worktree_of[worktree["branch"]] = worktree["path"]
        if path.exists():
            status = _status(path)
            if status:
                snapshot.uncommitted[label] = [f"{code} {file}" for code, file in status]
                snapshot.uncommitted_plans.extend(_uncommitted_plans(path, status))

    memory = load_memory(root)
    branch_decisions: dict[str, list[str]] = {}
    for decision in memory.decisions:
        scope = decision.get("scope")
        if scope.startswith("branch:") and decision.get("status") == "active":
            branch_decisions.setdefault(scope[len("branch:"):], []).append(f"{decision.title} ({decision.id})")

    refs = [line.split("\t") for line in _git(
        root, "for-each-ref", "--sort=-committerdate", "--format=%(refname:short)\t%(committerdate:short)\t%(objectname)", "refs/heads"
    ).splitlines()]
    merged = set(_git(root, "for-each-ref", f"--merged={base}", "--format=%(refname:short)", "refs/heads").split("\n"))
    tips = {name: tip for name, _, tip in refs}
    candidates: list[Branch] = []
    for name, last_date, _ in refs:
        if name == base:
            continue
        if name in merged:
            snapshot.merged.append(name)
            continue
        ahead = int(_git(root, "rev-list", "--count", f"{base}..{name}") or 0)
        cherry = _git(root, "cherry", base, name).splitlines()
        branch = Branch(
            name=name,
            last_date=last_date,
            ahead=ahead,
            not_on_default=sum(1 for line in cherry if line.startswith("+")),
            worktree=worktree_of.get(name, ""),
            decisions=branch_decisions.get(name, []),
        )
        changed = _git(root, "diff", "--name-only", f"{base}...{name}").splitlines()
        if branch.not_on_default and changed:
            # Squash merges: every file the branch touched already matches the default branch.
            branch.content_on_default = _ok(root, "diff", "--quiet", base, name, "--", *changed)
        if branch.not_on_default == 0 or branch.content_on_default:
            snapshot.leftover.append(branch)
            continue
        branch.plans = _plans_at(root, name, changed)
        candidates.append(branch)

    # One call per branch: which other unmerged branches already contain it.
    order = {b.name: i for i, b in enumerate(candidates)}
    by_name = {b.name: b for b in candidates}
    holders_of: dict[str, list[str]] = {}
    for branch in candidates:
        holders = _git(root, "for-each-ref", f"--contains={branch.name}", "--format=%(refname:short)", "refs/heads").split("\n")
        holders_of[branch.name] = [
            h for h in holders
            if h in by_name and h != branch.name
            # Same commit: only the branch listed later counts as contained.
            and not (tips[h] == tips[branch.name] and order[h] > order[branch.name])
        ]
    contained = {name for name, holders in holders_of.items() if holders}
    for name in sorted(contained, key=order.get):
        # Attach to a visible (top-level) container so nothing disappears in a chain a ⊂ b ⊂ c.
        visible = [h for h in holders_of[name] if h not in contained]
        holder = min(visible or holders_of[name], key=order.get)
        by_name[holder].contains.append(name)
    snapshot.unmerged = [b for b in candidates if b.name not in contained]

    # Plans on the default branch matter only if they moved near its last commit
    # (measured from that commit, not from today: the owner may return months later).
    last_commit_date = _git(root, "log", "-1", "--format=%cI", base)
    if last_commit_date:
        since = _days_before(last_commit_date, RECENT_DAYS)
        recent = _git(root, "log", "--name-only", "--format=", f"--since={since}", base).splitlines()
        snapshot.default_plans = [p for p in _plans_at(root, base, recent) if p.open or p.next_step]

    if not (root / MEMORY_DIR / "ideas.md").exists():
        snapshot.memory_note = f"No product memory found ({MEMORY_DIR}/ideas.md). Run `product-harness setup` to start one."
    for idea in memory.ideas:
        state = idea_state(idea)
        if state in ("done", "paused", "discarded"):
            snapshot.closed_ideas[state] = snapshot.closed_ideas.get(state, 0) + 1
            continue
        snapshot.open_ideas.append({
            "id": idea.id,
            "title": idea.title,
            "state": state,
            "noted": idea.get("noted"),
            "detail": first_path(idea.get("detail")),
            "engineering": idea.get("engineering"),
        })
    return snapshot


def _days_before(iso_date: str, days: int) -> str:
    from datetime import date, timedelta

    return (date.fromisoformat(iso_date[:10]) - timedelta(days=days)).isoformat()


def _plan_line(plan: Plan) -> list[str]:
    if plan.kind == "checkpoint":
        return [f"    checkpoint {plan.work_item}: next step: {plan.next_step or 'not stated'}"]
    lines = [f"    plan {plan.work_item}: {plan.done} done, {plan.open} open"]
    lines += [f"      [ ] {step}" for step in plan.next_open]
    return lines


def render(snapshot: Snapshot) -> str:
    guess = " (GUESSED: no origin/HEAD, main or master; set `main_branch:` in product-harness.yml)" if snapshot.default_guessed else ""
    out = [
        f"Default branch: {snapshot.default_branch}{guess} · last commit: {snapshot.default_last or 'none'}",
        f"Checked out here: {snapshot.current}",
    ]
    out.append("Uncommitted changes:" if snapshot.uncommitted else "Uncommitted changes: none")
    for label, lines in snapshot.uncommitted.items():
        out.append(f"  {label}")
        out += [f"    {line}" for line in lines[:15]]
        if len(lines) > 15:
            out.append(f"    … {len(lines) - 15} more")
    for plan in snapshot.uncommitted_plans:
        out += _plan_line(plan)
    if len(snapshot.worktrees) > 1:
        out.append("Worktrees:")
        out += [f"  {w['label']}" for w in snapshot.worktrees]

    out.append(f"Branches not merged into {snapshot.default_branch} (newest first):" if snapshot.unmerged else f"Branches not merged into {snapshot.default_branch}: none")
    for branch in snapshot.unmerged:
        extra = f", {branch.ahead - branch.not_on_default} already on {snapshot.default_branch} by patch" if branch.ahead != branch.not_on_default else ""
        out.append(f"- {branch.name} · last commit {branch.last_date} · {branch.ahead} commits ahead{extra}")
        if branch.worktree:
            out.append(f"    worktree: {branch.worktree}")
        if branch.contains:
            out.append(f"    contains: {', '.join(branch.contains)}")
        for plan in branch.plans:
            out += _plan_line(plan)
        for decision in branch.decisions:
            out.append(f"    decision scoped to this branch: {decision}")

    if snapshot.leftover:
        out.append(f"Already on {snapshot.default_branch} (cherry-picked or squash-merged = done; branch is leftover):")
        for branch in snapshot.leftover:
            how = "same content" if branch.content_on_default else "same patches"
            where = f" · worktree {branch.worktree}" if branch.worktree else ""
            out.append(f"- {branch.name} · last commit {branch.last_date} · {how}{where}")
    if snapshot.merged:
        out.append(f"Branches with nothing beyond {snapshot.default_branch} (merged, or no commits yet): {', '.join(snapshot.merged)}")

    if snapshot.default_plans:
        out.append(f"Plans on {snapshot.default_branch} with open steps (changed in the last {RECENT_DAYS} days of activity):")
        for plan in snapshot.default_plans:
            out += _plan_line(plan)

    if snapshot.memory_note:
        out.append(snapshot.memory_note)
    else:
        closed = ", ".join(f"{IDEA_STATES[k]} {k} {v}" for k, v in sorted(snapshot.closed_ideas.items())) or "none"
        out.append(f"Open ideas ({len(snapshot.open_ideas)}; closed: {closed}):")
        for idea in snapshot.open_ideas:
            extra = f" · detail {idea['detail']}" if idea["detail"] else ""
            extra += f" · engineering {idea['engineering']}" if idea["engineering"] else ""
            out.append(f"- {IDEA_STATES[idea['state']]} {idea['state']} · {idea['title']} ({idea['id']}) · noted {idea['noted']}{extra}")
    return "\n".join(out)


def to_json(snapshot: Snapshot) -> str:
    return json.dumps(asdict(snapshot), ensure_ascii=False, indent=2)
