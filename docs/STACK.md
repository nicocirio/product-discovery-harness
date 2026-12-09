# Stack

## Languages

Python 3.10+ for the CLI, validation, and tests; POSIX-compatible Bash for
installer entrypoints; Markdown and YAML for durable memory.

## Frameworks

The runtime is deliberately framework-free. PyYAML is the only runtime
dependency; pytest is used for automated tests.

## Storage

Target repositories store product memory as versioned Markdown files; git is
the source of truth for progress. No database,
service, secret, or remote API is required.
