"""tests/test_cli.py.

Tests for cli.py - argument parsing and dispatch.
"""

from pathlib import Path

import pytest
from pytest import MonkeyPatch

from pup_clean.cli import build_parser, main
from pup_clean.commands import clean


def test_build_parser_returns_parser() -> None:
    parser = build_parser()
    assert parser is not None


def test_recursive_defaults_to_false() -> None:
    """Recursive cleanup must be explicitly requested."""
    args = build_parser().parse_args([])

    assert args.generated is False
    assert args.recursive is False
    assert args.delete is False


def test_recursive_dry_run() -> None:
    """Recursive mode must retain the dry-run default."""
    args = build_parser().parse_args(["--recursive"])

    assert args.recursive is True
    assert args.delete is False


def test_recursive_delete() -> None:
    """Recursive deletion requires both flags."""
    args = build_parser().parse_args(["--recursive", "--delete"])

    assert args.recursive is True
    assert args.delete is True


def test_recursive_root_and_paths() -> None:
    """Recursive mode supports an explicit root and target filters."""
    args = build_parser().parse_args(
        ["--recursive", "--root", "repos", ".venv", "site"]
    )

    assert args.recursive is True
    assert args.root == Path("repos")
    assert args.paths == [Path(".venv"), Path("site")]


@pytest.mark.parametrize("generated", [False, True])
def test_recursive_dispatch(monkeypatch: MonkeyPatch, generated: bool) -> None:
    """The CLI must forward recursive arguments and return the exit code."""

    expected_generated = generated

    def fake_run(
        *,
        root: Path | None,
        delete: bool,
        recursive: bool,
        generated: bool,
        paths: tuple[Path, ...],
    ) -> int:
        assert root == Path("repos")
        assert delete is True
        assert generated is expected_generated
        assert recursive is True
        assert paths == (Path(".venv"),)
        return 1

    monkeypatch.setattr(clean, "run", fake_run)

    arguments = ["--recursive", "--delete", "--root", "repos", ".venv"]
    if generated:
        arguments.insert(0, "--generated")
    exit_code = main(arguments)

    assert exit_code == 1


@pytest.mark.parametrize("recursive", [False, True])
def test_generated_retains_dry_run_default(recursive: bool) -> None:
    """Source inspection never authorizes deletion on its own."""
    arguments = ["--generated"]
    if recursive:
        arguments.append("--recursive")
    args = build_parser().parse_args(arguments)
    assert args.generated is True
    assert args.delete is False
    assert args.recursive is recursive
