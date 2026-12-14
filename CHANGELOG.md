# Changelog

## 0.2.0 — unreleased

Breaking: memory-first redesign. See `docs/MIGRATION.md`.

- Replace the 19 discovery skills and 4 agent personas with three skills:
  - `product-resume` ("where was I?", read-only, medium effort);
  - `product-think` (ideas and decisions, with the guard, high effort);
  - `product-deliver` (engineering handoff, closure on merge, alignment check,
    high effort).
- New product memory format: `docs/product-discovery/decisions.md`, `ideas.md`
  and `ideas/`. Idea states are derived; "done" means merged into the main
  branch.
- New commands:
  - `product-harness setup` installs the memory and a "Product memory" rule
    in the target's `AGENTS.md`, between markers, imported from `CLAUDE.md`;
  - `product-harness where` gives a one-call "where was I?" snapshot with
    patch-level merge detection (cherry-picks and squash merges count as done);
  - `product-harness check` validates the memory.
- The installer links each skill directly in the skills root
  (`~/.claude/skills/product-think`, …) instead of nesting it inside the
  `product-discovery-harness` folder, where agents could not discover it.
  Reinstalling removes nested and stale v0.1 skill links and never replaces a
  same-named skill it does not manage.
- Remove `bootstrap`, `audit`, `detect`, `landscape`, `reconcile`,
  `validate`, handoff/`informal.md` export, the v0.1 target templates, JSON
  schemas and the `jsonschema` dependency. `product-harness-validate` now
  runs `check`.
- Reinstalling removes links to skills that this version no longer ships.

## 0.1.1 — 2026-07-29

- Expose `product-harness` and maintenance commands in `~/.local/bin` during
  install/update, with safe collision protection and symlink-aware entrypoints.
- Ensure normal installations refresh and select the requested stable/latest
  channel; reserve the local-checkout bypass for explicit development use.
- Refresh tags forcibly so an installed checkout can recover from a corrected
  release tag.

## 0.1.0 — 2026-07-28

- Initial end-to-end Product Discovery Harness: target contract, skills,
  local validation, evidence-based audit, sessions, handoff, installer, tests,
  and CI.
- Added product landscape generation with real document links, review-age
  signals, safe stale-record prompts, and no Engineering Harness dependency.
- Made product specs canonical and Engineering Harness handoffs optional,
  explicit compatibility exports with ownership-conflict protection.
- Added relationship validation and product reconciliation reports so durable
  opportunities/features can record proposed or confirmed overlap, conflict,
  decision, and current-capability alignment.
