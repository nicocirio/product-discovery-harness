# Reliability

## Expectations

`check` returns non-zero with `file:line` errors. Re-running `setup` changes
nothing, and it never writes outside its markers. `where` is read-only and never
checks out branches.
