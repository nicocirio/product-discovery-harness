"""Command line entrypoint: `product-harness setup | where | check`."""
from __future__ import annotations

import argparse

from . import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="product-harness",
        description="Product memory for projects you return to after weeks: decisions, ideas and where you left off.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    setup = sub.add_parser("setup", help="Install product memory and its agent rule in a project")
    setup.add_argument("target", nargs="?", default=".")
    setup.add_argument("--language", help="Language the memory is written in (default: English)")
    setup.add_argument("--dry-run", action="store_true", help="Show what would change without writing")

    where = sub.add_parser("where", help="Read-only snapshot for 'where was I?'")
    where.add_argument("target", nargs="?", default=".")
    where.add_argument("--json", action="store_true")

    check = sub.add_parser("check", help="Validate product memory (decisions and ideas)")
    check.add_argument("target", nargs="?", default=".")

    args = parser.parse_args(argv)

    if args.command == "setup":
        from .setup import format_report, setup_target

        report = setup_target(args.target, args.language, args.dry_run)
        print(format_report(report, args.dry_run))
        return 1 if report.blocked else 0

    if args.command == "where":
        from .where import NotARepository, collect, render, to_json

        try:
            snapshot = collect(args.target)
        except NotARepository as error:
            print(f"error: {error}")
            return 1
        print(to_json(snapshot) if args.json else render(snapshot))
        return 0

    from .memory import check_memory, format_check

    memory = check_memory(args.target)
    print(format_check(memory))
    return 1 if memory.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
