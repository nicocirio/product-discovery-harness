---
name: product-deliver
description: >-
  Move an idea into engineering, close it when its work is merged, and check
  code against recorded decisions. Use for: "construyamos X", "build it",
  "pasalo a ingeniería", "send it to engineering", "ya lo terminé", "it's
  merged", "marcalo como hecho", "mark it done", "pausala", "descartala",
  "¿el código respeta lo que decidimos?", "audit the code against our
  decisions". Not for capturing or rethinking ideas (product-think), "where
  was I?" (product-resume), or bugs (engineering harness fixbug).
effort: high
---

# Product deliver

Connect product memory with the engineering harness without copying it, and
close ideas only on evidence.

## Send to engineering

1. Find the idea in `docs/product-discovery/ideas.md`. If it has
   important open questions, say which and offer to settle them first
   (product-think). Do not block on minor ones.
2. Check its decided constraints and related active decisions with the guard
   (product-think). They travel as fixed inputs, not open questions.
3. Give the owner the exact next command, pointing at the idea detail
   instead of copying it:
   - substantial feature: `$harness-analyze <work-item> from docs/product-discovery/ideas/<slug>.md`;
   - bounded change: `$harness-work <short description> (idea: IDEA-x)`.

   The engineering harness owns the PRD, requirements and plans. Its
   documents link the idea and decisions.
4. After the owner confirms the work-item name, add
   `engineering: docs/exec-plans/current/<work-item>` to the idea. Write
   nothing else.

## Close an idea

"Done" means merged into the default branch.
1. Run `product-harness where`. Done means one of:
   - the work item's branch is merged;
   - the branch is listed as already on the main branch (cherry-pick or
     squash).

   A complete plan on an unmerged branch is only "implemented on the
   branch": say so and offer to close it after the merge. Never write
   `done` without that evidence, even if the owner says it is finished.
2. With evidence, propose in one message:
   - `closure: done <date> (merged <sha>)` (or `cherry-picked <sha>`);
   - which decided constraints of the idea become active entries in
     `decisions.md` (each one listed in plain words);
   - leftover branches that can be deleted.
3. Write after the owner confirms, then run `product-harness check`.

Pausing or discarding: write `closure: paused: <reason>` or
`closure: discarded: <reason>` in the owner's words, after they confirm.
Their decided constraints stop applying.

## Alignment check (on request or when offered)

A bounded check that the code still follows recorded decisions.
1. Scope: the active decisions whose `code (hints)` paths changed since the
   last reviewed commit. Without a record of one, ask which areas to
   check, or take the decisions touched by the last ~30 commits.
2. For each decision, read the hinted code and classify it:
   - ✅ aligned;
   - ⚠️ the code drifted;
   - 📝 the memory is outdated;
   - ❓ something important has no recorded decision;
   - 💡→✅ an idea looks done;
   - not enough evidence.
3. Report in plain words, and write nothing. For each 📝 or ⚠️, propose the
   decision change (product-think) or a code fix (engineering harness). For
   rules the code can enforce, suggest a regression test.

## Style

Reply in the owner's language. Name records in plain words first, ID in
parentheses. Ask at most one question, and only when the answer changes what
you do.
