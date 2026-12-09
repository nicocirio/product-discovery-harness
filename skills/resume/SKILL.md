---
name: product-resume
description: >-
  Answer "where was I?" and "what ideas do I have pending?" for a project the
  owner is returning to, from git evidence and product memory. Use for: "¿en qué
  estaba?", "where was I?", "¿dónde quedé?", "¿qué ideas tengo pendientes?",
  "what's in the backlog?", "what's left?", "volví después de un tiempo", or a
  first message after a long break. Read-only. Not for exploring an idea
  (product-think), building or closing work (product-deliver), or bugs.
effort: medium
---

# Product resume

Help the owner understand in a minute where they left off and which ideas are
still open, without contradicting what the evidence says.

## Steps

1. Run `product-harness where` once, from the repository root. It is
   read-only and already lists:
   - the default branch;
   - uncommitted work in every worktree;
   - unmerged branches, with open plan steps and checkpoints;
   - branches already on the default branch by patch;
   - recent plans on the default branch;
   - decisions scoped to a branch;
   - open ideas with derived states.

   If the command is missing, gather the same with `git status`,
   `git worktree list`, `git for-each-ref` and `git cherry <default> <branch>`,
   and read plans with `git show <branch>:<path>`. Never check out branches.
2. Answer from that output. Open other files only when something is unclear,
   such as an idea detail to name its decided constraints. Do not read all of
   `decisions.md` for this.
3. Classify each piece of work, keeping the three levels separate:
   - **implemented on a branch**: the plan is complete or nearly complete on an
     unmerged branch;
   - **done**: merged into the default branch, or listed under "Already on
     <default branch>" (cherry-picked or squash-merged; the branch is leftover
     and can be deleted);
   - **pending**: open steps or checkpoint next step, in the plan's words.

   Uncommitted work comes first: it is usually where the owner was cut off.
   Old branches (months older than the rest) get one line, or none. No
   percentages, no "since your last visit". Say "unclear" when evidence is
   missing. If the default branch is marked GUESSED, say so and ask which branch
   is the main one (it can be set as `main_branch:` in `product-harness.yml`).
4. List open ideas in the format below: most developed first, then the
   rest grouped in one line if there are many.
5. End with one question that picks the next step. Offer, without doing, any
   of these:
   - mark an idea done when its work is merged;
   - delete leftover branches;
   - a decisions-versus-code alignment check (see product-deliver) when the
     last one is old or the code changed a lot.

## Format

Reply in the owner's language. Name everything in plain words first, ID in
parentheses.

> **Where you left off** (last commit: <date>, branch `<branch>`)
> - ✏️ **<uncommitted work>**: <what was half-done, next open step>.
> - 🔨 **<work in plain words>**: implemented on `<branch>`; <what is pending, e.g. review before the PR>. Not merged.
> - ✅ **<work>**: already on `main` (<date>). <Mark it done? / The branch can be deleted.>
>
> **Pending ideas (N):**
> - 💬 **<idea>** (thought through in <month>, <n> decided constraints): <what's next>.
> - 💡 **<idea>** (noted in <month>): not developed yet.
>
> <one question>

## Writing

None. If the owner then confirms a closure or a cleanup, that is a separate
request handled by product-deliver.
