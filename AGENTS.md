# AGENTS

This repository ships the Product Discovery Harness: product memory for target
repositories (decisions, ideas, "where was I?"), three agent skills and a small
CLI. Product memory belongs in a *target* repository, never in this one unless
it concerns this harness itself.

Read `ARCHITECTURE.md`, `docs/MEMORY_FORMAT.md` and `harness.yml` before changing
behaviour. Work-item records are under `docs/exec-plans/current/`.

Primary commands:

- `make test` runs the automated suite.
- `make validate` runs the memory, setup and where suites.
- `python -m product_discovery_harness.cli --help` lists the supported commands.
