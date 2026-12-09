# Decisions

Decisions that govern what already exists. Each entry passes one filter: *would
I mind if an agent contradicted this without telling me?* Product and technical
decisions both belong here. Memory language: {language}.

Each entry looks like this (field names exactly as shown; `aliases`,
`code (hints)` and `replaces` are optional):

```markdown
### DEC-001 · <title understandable on its own>
- status: active          # or: superseded by DEC-x | partially superseded by DEC-x (which part)
- date: YYYY-MM-DD        # when the owner accepted it
- rule: <one verifiable line>
- why: <the reason, or "not recorded">
- rejected: <alternatives already rejected, or —>
- areas: <words from the list below>
- aliases: <synonyms in Spanish and English>
- code (hints): <paths that implement it; hints, not proof>
- scope: main             # or: branch:<name> when decided in unmerged work
- replaces: <DEC-x>
```

Never edit the text of an active decision: add a new entry with `replaces` and
change only the old entry's `status`. Run `product-harness check` after editing.

## Areas

<!-- The words used in `areas:`, e.g. `offline` · `editor` · `search` -->

---
