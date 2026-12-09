#!/bin/sh
# Prototype of a read-only "where was I" snapshot: one command, all git evidence.
D=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#origin/##'); [ -z "$D" ] && { git show-ref -q refs/heads/main && D=main || D=master; }
echo "## Default branch: $D — last commit: $(git log -1 --format='%ad %s' --date=short $D)"
echo "## Uncommitted changes (current checkout $(git branch --show-current)):"; git status --porcelain | sed 's/^/  /'
echo "## Worktrees:"; git worktree list | sed 's/^/  /'
echo "## Branches not merged into $D (newest first):"
for b in $(git for-each-ref --sort=-committerdate --format='%(refname:short)' refs/heads); do
  [ "$b" = "$D" ] && continue
  ahead=$(git rev-list --count $D..$b); [ "$ahead" = 0 ] && continue
  unique=$(git cherry $D $b | grep -c '^+'); 
  contained=""; for o in $(git for-each-ref --format='%(refname:short)' refs/heads); do [ "$o" != "$b" ] && [ "$o" != "$D" ] && git merge-base --is-ancestor $b $o && contained=" (contained in $o)"; done
  echo "- $b: last $(git log -1 --format=%ad --date=short $b), $ahead commits ahead, $unique not yet on $D by patch$contained"
  [ "$unique" = 0 ] && echo "    → all its changes are already on $D (cherry-picked/squashed): leftover branch"
  [ -n "$contained" ] && continue
  git diff --name-only $D...$b -- 'docs/exec-plans/current/*' | grep -E '(plan|checkpoint)\.md$' | while read f; do
    open=$(git show $b:$f 2>/dev/null | grep -c '^\s*- \[ \]'); done_=$(git show $b:$f 2>/dev/null | grep -c '^\s*- \[x\]')
    echo "    plan $f: $done_ done, $open open"; git show $b:$f | grep '^\s*- \[ \]' | head -3 | sed 's/^/      /'
  done
done
echo "## Plans with uncommitted/untracked changes:"; git status --porcelain -- 'docs/exec-plans' | sed 's/^/  /'
echo "## Open ideas (derived from docs/product-discovery/ideas.md; closed ones omitted):"
awk '
function out(){ if(t!="" && c==""){ st=e!=""?"🔨 in engineering":(d!=""?"💬 thought":"💡 noted"); print "- " st " | " t " | noted " n (d!=""?" | detail " d:"") (e!=""?" | eng " e:"") } }
/^### /{ out(); t=substr($0,5); n=d=e=c="" }
/^- noted:/{ n=$3 } /^- detail:/{ d=$3 } /^- engineering:/{ e=$3 } /^- closure:/{ c=$3 }
END{ out() }' docs/product-discovery/ideas.md
