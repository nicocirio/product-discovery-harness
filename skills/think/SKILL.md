---
name: product-think
description: >-
  Capture and develop product ideas and decisions without contradicting past
  ones. Use for: "anotá esta idea", "write this idea down", "tengo una idea…",
  "¿y si…?", "what if…", "pensemos X", "let's rethink X", "cambiemos la decisión
  de…", "change the decision on…", "vamos con X", "decidí que…", "I've decided…",
  comparing options, or when a proposal may clash with an earlier decision. Not
  for "where was I?" (product-resume), building or closing work
  (product-deliver), bugs or small fixes (engineering harness).
effort: high
---

# Product think

Turn loose thoughts into ideas and conscious decisions, and stop the owner
before they undo something they decided with good reasons.

Memory lives in `docs/product-discovery/` (`decisions.md`, `ideas.md`,
`ideas/<slug>.md`). The header of each file describes its format;
`product-harness check` validates it. If the memory does not exist, say so and offer
`product-harness setup`.

## Pick the mode from the request

**Note an idea** ("write this down", "anotá"). The request is the
confirmation.
1. Search `ideas.md` for one that resembles it: same goal, overlapping words
   in either language, or a discarded one.
2. If there is one, name it ("This sounds like **Copy a chord progression**
   (IDEA-014), noted in August. Same idea, or a different one?") and stop.
   Never merge it into the existing idea or rename anything on your own.
3. If there is none, append `### IDEA-<next> · <title>` with `noted` (today)
   and `intent` in the owner's words, in the memory language. Ask nothing.
   Confirm in one line, and mention a related decision only if it would
   constrain the idea.

**Develop an idea** ("pensemos", "let's think about", "what if").
- Converse; ask one question at a time, only when the answer changes the
  idea.
- Flag tensions with active decisions without blocking: this is
  brainstorming.
- Create or extend `ideas/<slug>.md` (Problem, Goal, Rejected, Open
  questions, Decided constraints) and link it with `detail:`. Write when the
  owner agrees with a summary you show; constraints go in only when the owner
  states or confirms them.
- Optional techniques, only if they help: 2–3 alternative experiences with
  trade-offs; a comparison of options against the owner's criteria; a
  thin-slice proposal.

**Decide or change a decision** ("vamos con X", "I've decided", "cambiemos
la decisión de…").
1. Check active decisions and decided constraints for conflicts first (see
   the guard).
2. Propose the entry in plain words: title, rule, why, rejected
   alternatives, areas, scope (`main`, or `branch:<name>` if it was decided
   inside unmerged work).
3. Write only after the owner confirms. When it replaces another decision,
   add `replaces: DEC-x` and change **only** the old entry's `status`, to
   `superseded by DEC-y` or `partially superseded by DEC-y (which part)`.
4. Write only that record. Do not edit:
   - the text of any active decision;
   - ideas or their details;
   - checkpoints;
   - code.

   List knock-on changes ("the share-link idea says guests are online-only;
   update it?") and apply them only if the owner says yes.
5. Run `product-harness check` and fix what it reports in the records you
   wrote.

## The guard

Before a committed recommendation or a consequential change, read the active
decisions in `decisions.md` and the decided constraints of related ideas.
Match them by area, by words in both Spanish and English (ignore accents),
and by code paths. Skip superseded parts.

- **Credible conflict**, or a return to a rejected alternative within its
  original scope: pause only that action and answer:

  > ⚠️ **Careful: this clashes with something you decided.**
  > On <date> you decided that **<decision in plain words>** (DEC-xxx), because <why>. <What was rejected, if relevant.>
  > What you're proposing would <how it conflicts>.
  > What do we do?
  > 1. Keep the decision and adjust the idea.
  > 2. Change the decision (the reason gets recorded).
  > 3. It's a different case (tell me how).

- **Unclear overlap:** one line ("Related: **…** (DEC-x)"), then continue.
- **Already decided the same way:** say so and continue; it is not a
  conflict.
- **No match:** that does not prove there is no conflict. For a large
  change, say that nothing recorded covers it.

## Style

Reply in the owner's language. Write memory in the configured language
(`memory_language` in `product-harness.yml`), keeping quoted reasons
verbatim. Name records in plain words first, ID in parentheses. Ask at most
one question, and only when the answer changes what you do.
