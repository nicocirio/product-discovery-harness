# Architecture

## System map

The distribution is a small Python package, three agent skills, one rule
template and POSIX shell entrypoints for installation.

| Part | Owns |
|---|---|
| `src/product_discovery_harness/memory.py` | Parsing `decisions.md` / `ideas.md`, derived idea states, `check` |
| `src/product_discovery_harness/where.py` | The read-only "where was I?" snapshot from git and memory |
| `src/product_discovery_harness/setup.py` | Installing memory files and the rule block in a target repo |
| `src/product_discovery_harness/cli.py` | `product-harness setup | where | check` |
| `skills/{resume,think,deliver}` | Agent workflows: re-entry, ideas and decisions, handoff and closure |
| `templates/memory/` | The rule installed in target `AGENTS.md`, and starter memory files |
| `bin/` | Install, update, status and command delegation only |

## Boundaries

- **Target repositories own their memory:** `docs/product-discovery/` plus
  a marked block in `AGENTS.md` and `@AGENTS.md` in `CLAUDE.md`. `setup`
  writes nothing outside its markers and refuses to touch a v0.1 layout
  (see `docs/MIGRATION.md`).
- **The Engineering Harness is external and unchanged:** this harness never
  writes under `docs/exec-plans/`. Ideas link engineering work items, and
  engineering documents link ideas and decisions; nothing is copied either
  way.
- **The guard lives in the target's `AGENTS.md`,** not in a skill, so it applies
  to every agent session, including engineering work.
- **Status is derived:**
  - idea states come from fields;
  - "done" comes from git (merge, cherry-pick or squash evidence);
  - no hand-kept status files.
- **No network during use.** Git is used read-only by `where` and `check`, and
  by the installer to fetch the harness checkout.

Design rationale and pilot evidence:
`docs/exec-plans/current/memory-first-redesign/`.
