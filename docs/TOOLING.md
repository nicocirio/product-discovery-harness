# Tooling

## Commands

- `make test` — run pytest.
- `make validate` — run the memory, setup and where suites.
- `python -m product_discovery_harness.cli setup <target>` — install product
  memory and its rule in a target repository (idempotent; `--dry-run`).
- `python -m product_discovery_harness.cli where <target>` — read-only
  "where was I?" snapshot.
- `python -m product_discovery_harness.cli check <target>` — validate a
  target's product memory.

## Required Gates

Run formatting-free unit tests, target validation, and the applicable
Engineering Harness work-item validator before a release.
