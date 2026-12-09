## Product memory

Product memory lives in `docs/product-discovery/`: `decisions.md` (decisions the
owner does not want silently undone), `ideas.md` and `ideas/` (feature ideas and
what happened to each), and optional `checkpoint.md` files inside engineering
work items. `docs/product-discovery/archive/` is history, not current state.
Format: run `product-harness check` after editing; it reports what is wrong.

- **Before a committed recommendation or a consequential edit** (including
  technical invariants and scope changes during engineering work), read the
  active decisions in `decisions.md` and the decided constraints of any related
  idea. Match by area, by terms in both English and Spanish (ignore accents),
  and by file paths. Superseded parts of a decision no longer apply.
- **When asked how the product works or what was decided** (who can use X,
  how Y behaves), answer from the active decisions in `decisions.md`, not only
  from code or other docs. If they disagree (a newer decision not built yet,
  or a doc that restates a superseded rule), say both: what is decided and
  what the code or doc still says.
- **On a credible conflict**, or a return to a rejected alternative within its
  original scope, pause only the affected action. Say in plain words what was
  decided, when, why, and what was rejected, then offer: keep it / consciously
  replace it / it is a different case. If the overlap is unclear, mention it in
  one line and continue. While brainstorming, flag the tension without blocking.
- **Record decisions when they happen.** When the owner decides something they
  would not want silently undone, propose a decision entry and write it only
  after confirmation; mark replaced decisions as superseded (fully or in part).
- **Write only the record asked for.** Never edit the text of an active
  decision; only its `status` may change, to superseded. List knock-on changes
  (other decisions, ideas, checkpoints) as proposals and write them only if the
  owner agrees.
- **Ideas.** "Write this down" is enough confirmation to capture an idea. If it
  resembles an existing or discarded idea, name that idea and ask "same or
  different?" before writing; never merge on your own.
- Decisions made on an unmerged branch apply only to that branch.
- **Where was I?** Run `product-harness where` first (read-only, one call) and
  answer from its output; open other files only if something is unclear. Do not
  read all of `decisions.md` for this. A branch listed as already on the main
  branch (cherry-picked or squash-merged) is done. Report separately:
  implemented on a branch / merged = done / pending. No percentages; say
  "unclear" when evidence is missing. Then list open ideas. Read-only: you may
  propose closing ideas, but write only on explicit request.
- **Done** means merged into the main branch; a complete plan on a branch only
  means "implemented on the branch".
- Update the work item's `checkpoint.md` when the next step or a blocker changes.
- Engineering documents link ideas and decisions; they do not copy them.
- Name records in plain words first, ID in parentheses. Reply in the owner's
  language. Ask at most one question, only when the answer changes what you do.

### Response formats

Where was I:

> **Where you left off** (last commit: <date>, branch `<branch>`)
> - 🔨 **<work in plain words>**: <implemented on branch X / review pending / not merged>.
> - ✅ **<work>**: merged into `main` on <date>. Mark it done?
>
> **Pending ideas (N):**
> - 💬 **<idea>** (thought through in <month>, <n> decided constraints): <what's next>.
> - 💡 **<idea>** (noted in <month>): not developed yet.
>
> <one question>

Conflict:

> ⚠️ **Careful: this clashes with something you decided.**
> On <date> you decided that **<decision in plain words>** (DEC-xxx), because <why>. <What was rejected, if relevant.>
> What you're proposing would <how it conflicts>.
> What do we do?
> 1. Keep the decision and adjust the idea.
> 2. Change the decision (the reason gets recorded).
> 3. It's a different case (tell me how).
