# Operations

## Observability

`setup` reports every write (or, with `--dry-run`, every planned write).
`check` reports `file:line` errors and exits non-zero. No telemetry leaves a
target repository.

## Performance

`where` runs a handful of git commands per local branch and finishes in about a
second on a project with ~10 branches. `check` is linear in the memory files.

## Rollout

Skills are globally symlinked into collision-safe namespaces. `stable` selects
the newest tag and `latest` selects the default branch. Updates repair links
and remove links to skills that the installed version no longer ships.

## Releases

Releases are maintainer-owned and manual. Update `version.json`,
`pyproject.toml`, and `CHANGELOG.md`; run `make test`, `make validate`, and
`git diff --check`; then commit and push an annotated `vX.Y.Z` tag with
`git push origin main --follow-tags`. Never tag a revision with a failing gate.
