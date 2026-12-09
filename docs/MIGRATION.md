# Migrating from the v0.1 layout

Version 0.2 replaces the discovery corpus (`STATUS.md`, opportunities,
features, sessions, landscape, specs) with product memory:

- `decisions.md`;
- `ideas.md`;
- `ideas/`.

See [MEMORY_FORMAT.md](MEMORY_FORMAT.md) for the format. Nothing is deleted:
the old files move to `docs/product-discovery/archive/`, and every decision
keeps its original ID and text.

`product-harness setup` refuses to run while the old layout is live, so
migration comes first. It takes one agent session plus your review. On a
project with about 60 decisions and 25 ideas (the pilot), it took less than an
hour.

## Before you start

1. Update the harness: `product-harness-update`.
2. Commit or stash your work, and create a branch: `git switch -c product-memory`.
3. Pick the memory language, for example the one most of your decisions are
   written in.

## Run the migration

Open a new agent session at the project root and paste this prompt. Replace
`<LANGUAGE>` first.

```text
Migrate this project's product discovery docs to the Product Discovery Harness
v0.2 memory format. Read the format first: it is docs/MEMORY_FORMAT.md in the
harness checkout, found with
`dirname "$(dirname "$(readlink -f "$(command -v product-harness)")")"`.
Check that `product-harness --version` says 0.2 or later. Memory language:
<LANGUAGE>.

1. Move everything under docs/product-discovery/ into
   docs/product-discovery/archive/ with `git mv` (keep paths; if your sandbox
   blocks git, move the files and say so). Move
   docs/product-specs/ there too if it exists.
2. Create docs/product-discovery/decisions.md from
   archive/decisions/decision-log.md:
   - one `### DEC-nnn · <title>` entry per decision, keeping the original IDs;
   - fill status/date/rule/why/rejected/areas/scope, plus aliases, code
     (hints) and replaces where you can find them;
   - keep the original text verbatim in `original:`;
   - split an entry that holds two independent rules (new IDs after the
     highest existing one, linked in `original:`);
   - mark superseded and partially superseded decisions, with which part;
   - decisions recorded only in unmerged branches get
     `scope: branch:<name>`;
   - write "not recorded" when no reason was given. Never invent a reason.
3. Create docs/product-discovery/ideas.md from opportunities, features,
   sessions and rejected ideas:
   - one `### IDEA-nnn · <title>` per idea, with `noted` and `intent` in the
     owner's words;
   - `engineering:` for ideas that reached docs/exec-plans (the work item
     path; add "(branch X)" if it only exists on a branch);
   - `closure: done <date> (merged <sha>)` only when the implementing commits
     are on the default branch;
   - `closure: discarded: <reason>` for ideas the owner rejected;
   - cite the archive file the idea came from in the intent, e.g.
     "(archive FEATURE-003)".
4. Move ideas with real detail (problem, constraints, open questions) into
   docs/product-discovery/ideas/<slug>.md and link them with `detail:`.
   Accepted constraints for unbuilt ideas go under "Decided constraints".
5. Run `product-harness check` until it passes, then run `product-harness
   setup --language <LANGUAGE>`.
6. Do not change application code, engineering work items or AGENTS.md
   content outside the product-memory markers. You may update links in other
   docs that point to files you moved (for example docs/README.md); list each
   such edit. Report what you could not map, and every place where you were
   unsure.
```

## Review (you)

Plan about 20 minutes. Check:

- **The decisions you care most about:**
  - Is the rule right?
  - Are the rejected alternatives listed?
  - Are superseded decisions marked?
- **Ideas:**
  - Are the right ones marked done (merged, not just planned)?
  - Is anything missing that you remember?
- **The agent's "unsure" list.**

Then commit, merge, and try it from a new session:
- "Where was I?";
- a request that contradicts a decision you know well.

## Example: cancionero (December 2026)

**Prompt run as-is (Codex, high effort):**
- It took 10 minutes and produced 81 decisions (12 of them split, 10
  scoped to a branch) and 40 ideas with 29 detail files.
- `check` passed and `setup` ran.
- It kept the 85 old files in the archive, unchanged.
- It edited `docs/README.md` and one design doc only to fix links to moved
  files.

**Hand-reviewed migration used in the pilot:**

- **Decisions:** 59 decisions plus one scoped to the
  `parser-v2-absorption` branch.
  - 5 were superseded and 2 partially superseded: for example, chord repair
    keeps its classification but no longer blocks saving.
- **Ideas:** 26 from the archive and 1 new one with a detail file.
  - 10 were done, 1 discarded, 2 in engineering on an unmerged branch, and
    13 noted.
- **Result:** `product-harness check` passes. Across 60 scripted sessions in
  English and Spanish, the guard caught 16 of 16 contradictions with 0 false
  alarms.
