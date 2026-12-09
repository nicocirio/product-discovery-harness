# Ideas

Everything the owner wants to do, and what happened to each thing. Memory
language: {language}.

Each entry looks like this (`detail`, `engineering` and `closure` only when they
apply; `closure` is written only after the owner confirms):

```markdown
### IDEA-001 · <title>
- noted: YYYY-MM-DD
- intent: <the owner's words>
- detail: ideas/<slug>.md          # Problem, Goal, Rejected, Open questions, Decided constraints
- engineering: docs/exec-plans/current/<work-item>
- closure: done YYYY-MM-DD (merged <sha>)   # or: paused: <reason> | discarded: <reason>
```

States are **derived**, never typed by hand:

| State | How it is known |
|---|---|
| 💡 noted | Only a title and an intent |
| 💬 thought | Has a `detail:` file (`ideas/<slug>.md`) |
| 🔨 in engineering | Has an `engineering:` work-item link |
| ✅ done | `closure: done` confirmed by the owner, with the merge to the main branch as evidence |
| ⏸️ paused · ❌ discarded | `closure: paused: …` / `closure: discarded: …`, confirmed by the owner |

---
