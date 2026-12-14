# Product Discovery Harness

[Leer en español](README.es.md)

Product memory for projects you work on now and then, with coding agents
(Claude Code, Codex).

Return to a project after weeks, understand in a minute where you left off and
which ideas are still open, and keep moving without accidentally contradicting
what you already decided with good reasons. Changing your mind is fine;
forgetting is not.

Everything is plain text in your repository, with no database or service. It
works in English and Spanish.

## How it works

```mermaid
flowchart LR
    back["You come back<br/>“where was I?”"] --> resume["product-resume<br/>reads git + memory"]
    idea["You have an idea<br/>or decide something"] --> think["product-think<br/>notes it, guards decisions"]
    build["You want it built<br/>or it is merged"] --> deliver["product-deliver<br/>hands off, closes on merge"]
    think --> memory[("docs/product-discovery/<br/>decisions.md · ideas.md")]
    deliver --> memory
    memory --> resume
    deliver --> eng["Engineering Harness<br/>$harness-analyze / $harness-work"]
```

You talk to your agent normally. Three skills pick up the right moment:

| You say | Skill | What happens |
|---|---|---|
| "Where was I?" · "What ideas do I have pending?" | `$product-resume` | A short summary: what is merged, what is implemented on a branch, what was half-done, and your open ideas. It writes nothing. |
| "Write this idea down" · "What if…" · "I've decided…" · "Let's change the decision on…" | `$product-think` | Notes ideas (asking only if one looks like an existing idea), develops them, and records decisions after you confirm. |
| "Build it" · "Send it to engineering" · "It's merged, mark it done" · "Does the code follow our decisions?" | `$product-deliver` | Gives you the exact engineering command, closes ideas only when the work is merged, and runs an alignment check on request. |

A rule installed in your project's `AGENTS.md` makes every agent session, including
engineering work, **stop you when a request clashes with an earlier
decision**:

> ⚠️ **Careful: this clashes with something you decided.**
> On 3 Oct you decided that **offline mode uses the same screens as online**
> (DEC-057), because two interfaces kept diverging. You rejected a separate
> JavaScript reader back then.
> What you're proposing would bring that reader back.
> What do we do?
> 1. Keep the decision and adjust the idea.
> 2. Change the decision (the reason gets recorded).
> 3. It's a different case (tell me how).

And "where was I?" looks like this:

> **Where you left off** (last commit: 12 Oct, branch `parser-v2-absorption`)
> - 🔨 **Admin home and rhythm management**: implemented on `parser-v2-absorption`; review before the PR is pending. Not merged.
> - ✅ **Autoscroll fix**: already on `main` (4 Oct). The branch can be deleted.
>
> **Pending ideas (16):**
> - 💬 **Share a songbook via link** (thought through in September, 2 decided constraints): open questions about expiry and offline access.
> - 💡 **Rehearsal mode with a metronome** (noted in November): not developed yet.
>
> Do you want to pick up with the admin review?

## What lives in your repository

| File | What it holds |
|---|---|
| `docs/product-discovery/decisions.md` | Decisions you don't want silently undone: rule, reason, rejected alternatives |
| `docs/product-discovery/ideas.md` | Every idea and what happened to it: 💡 noted · 💬 thought · 🔨 in engineering · ✅ done · ⏸️ paused · ❌ discarded |
| `docs/product-discovery/ideas/<idea>.md` | Optional detail: problem, goal, open questions, decided constraints |
| `AGENTS.md` (a marked block) and `CLAUDE.md` (`@AGENTS.md`) | The rule that makes agents use the memory |
| `product-harness.yml` | The memory language |

The format is described in [docs/MEMORY_FORMAT.md](docs/MEMORY_FORMAT.md).
Status is never typed by hand: idea states are derived from their fields, and
"done" means merged into your main branch.

## Install once

```bash
curl -fsSL https://raw.githubusercontent.com/nicocirio/product-discovery-harness/main/install.sh | bash
```

This installs the tagged `stable` channel in
`~/.local/share/product-discovery-harness`. It links the three skills directly in
`~/.agents/skills` and/or `~/.claude/skills` (as `product-resume`,
`product-think` and `product-deliver`, so agents in any repository discover
them), keeps its own files in a `product-discovery-harness` folder there, and
links `product-harness` and its maintenance commands
in `~/.local/bin`, which should be on your `PATH`. Use `… | bash -s -- latest`
for the default branch, or `./bin/product-harness-install latest` from a local
checkout.

```bash
product-harness-update   # fetch the selected channel and repair links (removes skills older versions shipped)
product-harness-status   # checkout, channel, version, and broken links
```

Requirements: Git, Bash and Python 3.10+.

## Set up each project

```bash
cd your-project
product-harness setup --language English   # or Spanish
```

`setup` creates `decisions.md` and `ideas.md`, adds the rule to `AGENTS.md`
between `<!-- product-memory:start -->` and `<!-- product-memory:end -->`, and
imports it from `CLAUDE.md`. It never touches anything outside its markers, and
running it again changes nothing. `--dry-run` shows what it would do.

If the project uses the previous layout (with `STATUS.md`, opportunities and
features), `setup` stops and points to [docs/MIGRATION.md](docs/MIGRATION.md).

## Commands

| Command | What it does |
|---|---|
| `product-harness setup [dir]` | Install the memory and the rule (idempotent) |
| `product-harness where [dir]` | Read-only "where was I?" snapshot in one call: uncommitted work, worktrees, unmerged branches with open plan steps, branches already on main by patch (cherry-picks and squash merges count as done), and open ideas. `--json` for tools |
| `product-harness check [dir]` | Validate decisions and ideas: required fields, IDs, supersede links, paths and closures |

Agents run these commands themselves; you rarely need to.

## With the Engineering Harness

The [Simon Initiative Engineering Harness](https://github.com/Simon-Initiative/harness)
owns how things get built: PRDs, requirements, plans, reviews. This harness
owns what you want and why. They meet at two points:

- **Handoff:** `$product-deliver` gives you the exact command, for example
  `$harness-analyze share-link from docs/product-discovery/ideas/share-link.md`,
  and links the work item in the idea. Engineering documents link the idea
  instead of copying it.
- **The guard:** the rule in `AGENTS.md` also applies while you work with
  `$harness-work`, `$harness-fixbug` and the rest. A technical change that
  breaks a recorded decision is stopped the same way. Decisions made during
  engineering are recorded on the spot, scoped to their branch until it is
  merged.

## Reasoning effort

In Claude Code, `product-resume` runs at `medium` effort (the evidence comes
pre-assembled by `product-harness where`), and `product-think` and
`product-deliver` run at `high`. Codex ignores this field and uses its
configured effort.

## Developing this repository

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
make test
make validate
```

Releases are manual. From a clean, reviewed `main`: run the gates, update
`version.json`, `pyproject.toml` and `CHANGELOG.md`, commit `Release vX.Y.Z`, tag
`vX.Y.Z` and push with `--follow-tags`. `stable` installs the newest tag. To
uninstall, remove only namespaces marked `.product-harness-install-root` and,
optionally, the checkout.
