# Product memory format

Product memory lives in the target repository under `docs/product-discovery/`:

| Path | Holds |
|---|---|
| `decisions.md` | Decisions the owner does not want silently undone |
| `ideas.md` | Every feature idea and what happened to it |
| `ideas/<slug>.md` | Optional detail for an idea that was thought through |
| `docs/exec-plans/current/<work-item>/checkpoint.md` | Optional next step for a work item |
| `archive/` | History from older formats; never current state |

`product-harness check` validates this format. Field **keys** are fixed English
words so tools can read them. Field **values** are written in the project's
memory language (`memory_language` in `product-harness.yml`); original reasons
are kept verbatim.

## Entries

Each entry is a level-3 heading followed by top-level `- key: value` lines. An
indented line continues the previous field. Anything outside an entry (intro,
tables, area vocabulary) is ignored.

```markdown
### DEC-057 · Offline uses the same screens as online
```

IDs are `DEC-nnn` and `IDEA-nnn`, never reused. The title must be
understandable on its own: agents cite records as "title (ID)".

## Decisions (`decisions.md`)

Keep only decisions that pass one filter: *would I mind if an agent
contradicted this without telling me?* Product and technical decisions both
belong here. Split a decision with two independent rules into two entries.

```markdown
### DEC-057 · Offline uses the same screens as online
- status: active
- date: 2026-10-03
- rule: Offline pages run the real LiveViews in the browser; there is no separate reader.
- why: Two interfaces doubled the work and diverged with every change.
- rejected: Separate JavaScript reader (DEC-052). Read-only projection.
- areas: offline, reader
- aliases: sin conexión, modo avión, offline mode
- code (hints): offline_vm/**, assets/offline/**
- scope: main
- replaces: DEC-052
```

| Key | Required | Value |
|---|---|---|
| `status` | yes | `active` · `superseded by DEC-x` · `partially superseded by DEC-x (which part)` |
| `date` | yes | `YYYY-MM-DD`, when the owner accepted it |
| `rule` | yes | One verifiable line |
| `why` | yes | The reason; `not recorded` when none was stated |
| `rejected` | yes | Alternatives already rejected, or `—`. The most important field for catching contradictions; valid within the original scope and reason |
| `areas` | yes | Words from the project's area vocabulary |
| `scope` | yes | `main`, or `branch:<name>` for a decision made in unmerged work. A branch decision informs related work but never silently replaces what governs `main` |
| `aliases` | no | Synonyms in both languages |
| `code` | no | Paths that implement it. Hints, not proof. Written `code (hints):` |
| `replaces` | no | IDs this entry supersedes. Each must be marked superseded by this entry |
| `original` | no | The original record, verbatim, when migrated |

Changing a decision is fine when it is conscious: add a new entry with
`replaces`, and change only the old entry's `status`. The text of an active
decision is never edited.

## Ideas (`ideas.md`)

```markdown
### IDEA-004 · Share a songbook via link
- noted: 2026-08-10
- intent: Pass my repertoire to guest musicians without them signing up.
- detail: ideas/share-songbook-link.md
- engineering: docs/exec-plans/current/share-link
- closure: done 2026-11-02 (merged a3f9e1c)
```

| Key | Required | Value |
|---|---|---|
| `noted` | yes | `YYYY-MM-DD` |
| `intent` | yes | One or two lines in the owner's words |
| `detail` | no | Path relative to `docs/product-discovery/` |
| `engineering` | no | Work item path relative to the repo root. It may exist only on a branch. A note may follow the path: `docs/x (branch y)` |
| `closure` | no | `done YYYY-MM-DD (merged <sha>)` · `done YYYY-MM-DD (cherry-picked <sha>)` · `paused: <reason>` · `discarded: <reason>`. Written only after the owner confirms |

States are derived, never typed:

| State | How it is known |
|---|---|
| 💡 noted | Only a title and an intent |
| 💬 thought | Has `detail` |
| 🔨 in engineering | Has `engineering` |
| ✅ done | `closure: done …`, with the merge into the main branch as evidence |
| ⏸️ paused · ❌ discarded | `closure: paused: …` / `closure: discarded: …` |

"Done" means merged into the default branch (`main` or `master`), or all of a
branch's patches already being there (cherry-picked). A complete plan on a
branch only means "implemented on the branch".

## Idea detail (`ideas/<slug>.md`)

Short, free-form, with these sections when they apply: `Problem`, `Goal`,
`Rejected`, `Open questions`, `Decided constraints`. Decided constraints are
decisions for something that does not exist yet: they block contradicting
proposals for that idea and travel to engineering as fixed inputs. When the
idea closes as done, the owner confirms which become entries in
`decisions.md`. They stop applying if the idea is paused or discarded.

## Checkpoint (`checkpoint.md`)

Optional, inside the engineering work item (or in the idea detail before a
work item exists), so it travels with its branch. Not needed when the plan
already shows a reliable next step. When it is older than git evidence, git
wins.

```markdown
- updated: 2026-10-12 · branch: parser-v2-absorption · seen commit: a1b2c3d
- next step: ask for review of the admin rhythm work
- blocker / open question: —
```

## Configuration (`product-harness.yml`)

```yaml
version: 2
memory_language: English   # language the memory is written in
main_branch: develop       # optional; only when it is not origin/HEAD, main or master
```

`setup` writes the first two keys. When `where` cannot tell the main branch, it
says the branch is GUESSED, and setting `main_branch` fixes it.
