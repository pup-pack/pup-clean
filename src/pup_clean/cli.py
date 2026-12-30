"""Command-line interface.

This module parses arguments and
dispatches repository cleanup behavior.

Commands:
uv run pup-clean
uv run pup-clean --delete
uv run pup-clean --recursive
uv run pup-clean --recursive --delete

Equivalent uvx usage after release:
uvx pup-clean
uvx pup-clean@latest
uvx pup-clean --delete
uvx pup-clean --recursive
uvx pup-clean --recursive --delete
"""

import argparse
from collections.abc import Sequence
from importlib.metadata import version
from pathlib import Path
import sys

from pup_core.base.errors import PupCoreError

from pup_clean.commands import clean

__all__ = ["build_parser", "main"]


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="pup-clean",
        description="Identify and remove known disposable repository artifacts.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {version('pup-clean')}",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help=(
            "Repository root to clean. Defaults to the nearest parent "
            "directory containing .git, or the current directory. "
            "With --recursive, specifies the directory in which to "
            "search for Git repositories. Defaults to the current directory."
        ),
    )

    parser.add_argument(
        "--delete",
        action="store_true",
        help=(
            "Delete detected cleanup targets. Without this flag, "
            "pup-clean performs a dry run only."
        ),
    )

    parser.add_argument(
        "--generated",
        action="store_true",
        help=(
            "Include source-discovered artifacts. These may contain valuable "
            "data; review the dry run before deletion with --delete."
        ),
    )

    parser.add_argument(
        "--recursive",
        action="store_true",
        help=(
            "Search for Git repositories beneath the specified root "
            "or current directory and clean each repository independently."
        ),
    )

    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help=(
            "Optional repository-relative cleanup targets. "
            "When provided, operate only on detected targets matching these paths."
        ),
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface.

    Args:
        argv: Optional command-line arguments. If None, uses sys.argv.

    Returns:
        Exit code from the clean command.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # WHY: A mistake such as a wrong path should give one clear line, not a traceback.
    try:
        return clean.run(
            root=args.root,
            delete=args.delete,
            recursive=args.recursive,
            generated=args.generated,
            paths=tuple(args.paths),
        )
    except (PupCoreError, OSError, ValueError, RuntimeError) as exc:
        print(f"[pup-clean] ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
