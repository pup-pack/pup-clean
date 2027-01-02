"""Tests for the clean command."""

import os
from pathlib import Path
import subprocess

import pytest
from pytest import CaptureFixture, MonkeyPatch

from pup_clean.commands import clean


def test_clean_command_dry_run(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Dry run should report cleanup targets without deleting them."""
    (tmp_path / "project.log").write_text("Log content", encoding="utf-8")
    (tmp_path / ".coverage").write_text("Coverage data", encoding="utf-8")
    (tmp_path / ".mypy_cache").mkdir()
    (tmp_path / ".pytest_cache").mkdir()
    (tmp_path / ".ruff_cache").mkdir()
    (tmp_path / "build").mkdir()
    (tmp_path / "dist").mkdir()
    (tmp_path / "htmlcov").mkdir()
    (tmp_path / "site").mkdir()

    # Documentation source must be preserved.
    docs_images = tmp_path / "docs" / "images"
    docs_images.mkdir(parents=True)
    (docs_images / "example.png").write_text("keep", encoding="utf-8")

    exit_code = clean.run(root=tmp_path, delete=False)

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "[pup-clean] DRY RUN" in captured.out

    assert "project.log" not in captured.out
    assert "WOULD DELETE  .coverage" in captured.out
    assert "WOULD DELETE  .mypy_cache/" in captured.out
    assert "WOULD DELETE  .pytest_cache/" in captured.out
    assert "WOULD DELETE  .ruff_cache/" in captured.out
    assert "WOULD DELETE  build/" in captured.out
    assert "WOULD DELETE  dist/" in captured.out
    assert "WOULD DELETE  htmlcov/" in captured.out
    assert "WOULD DELETE  site/" in captured.out

    # The authored documentation file is not a cleanup target.
    assert "docs/images/example.png" not in captured.out

    # Dry run must not delete anything.
    assert (tmp_path / "project.log").exists()
    assert (tmp_path / ".coverage").exists()
    assert (tmp_path / ".mypy_cache").exists()
    assert (tmp_path / ".pytest_cache").exists()
    assert (tmp_path / ".ruff_cache").exists()
    assert (tmp_path / "build").exists()
    assert (tmp_path / "dist").exists()
    assert (tmp_path / "htmlcov").exists()
    assert (tmp_path / "site").exists()

    # Documentation source must remain untouched.
    assert (docs_images / "example.png").exists()


def test_clean_command_write(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Write mode should delete only detected cleanup targets."""
    (tmp_path / "project.log").write_text("Log content", encoding="utf-8")
    (tmp_path / ".coverage").write_text("Coverage data", encoding="utf-8")
    (tmp_path / ".mypy_cache").mkdir()
    (tmp_path / ".pytest_cache").mkdir()
    (tmp_path / ".ruff_cache").mkdir()
    (tmp_path / "build").mkdir()
    (tmp_path / "dist").mkdir()
    (tmp_path / "htmlcov").mkdir()
    (tmp_path / "site").mkdir()

    # Documentation source must be preserved.
    docs_images = tmp_path / "docs" / "images"
    docs_images.mkdir(parents=True)
    (docs_images / "example.png").write_text("keep", encoding="utf-8")

    exit_code = clean.run(root=tmp_path, delete=True)

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "[pup-clean] DELETE" in captured.out

    assert "project.log" not in captured.out
    assert "DELETED       .coverage" in captured.out
    assert "DELETED       .mypy_cache/" in captured.out
    assert "DELETED       .pytest_cache/" in captured.out
    assert "DELETED       .ruff_cache/" in captured.out
    assert "DELETED       build/" in captured.out
    assert "DELETED       dist/" in captured.out
    assert "DELETED       htmlcov/" in captured.out
    assert "DELETED       site/" in captured.out

    # A log may be important and cannot be recreated.
    assert (tmp_path / "project.log").read_text(encoding="utf-8") == "Log content"

    assert not (tmp_path / ".coverage").exists()
    assert not (tmp_path / ".mypy_cache").exists()
    assert not (tmp_path / ".pytest_cache").exists()
    assert not (tmp_path / ".ruff_cache").exists()
    assert not (tmp_path / "build").exists()
    assert not (tmp_path / "dist").exists()
    assert not (tmp_path / "htmlcov").exists()
    assert not (tmp_path / "site").exists()

    # Documentation source must remain untouched.
    assert (docs_images / "example.png").exists()


def test_clean_command_with_no_targets(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """A clean repository should succeed without deleting anything."""
    exit_code = clean.run(root=tmp_path, delete=False)

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "[pup-clean] no cleanup targets found" in captured.out


def test_log_is_preserved_when_named(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Naming a log must not make it a cleanup target."""
    log = tmp_path / "project.log"
    log.write_text("Log content", encoding="utf-8")

    exit_code = clean.run(root=tmp_path, delete=True, paths=(Path("project.log"),))

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "no cleanup target matches: project.log" in captured.err
    assert log.read_text(encoding="utf-8") == "Log content"


def _create_repository(root: Path) -> Path:
    """Create a temporary repository with disposable and authored files."""
    root.mkdir(parents=True)
    (root / ".git").mkdir()
    (root / ".venv").mkdir()
    (root / "site").mkdir()
    (root / "project.log").write_text("Log content", encoding="utf-8")
    (root / "README.md").write_text("Preserve me", encoding="utf-8")

    return root


def test_recursive_dry_run(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Discover repositories at multiple depths without deleting anything."""
    repo_b = _create_repository(tmp_path / "org-b" / "repo-b")
    repo_a = _create_repository(tmp_path / "org-a" / "repo-a")

    exit_code = clean.run(root=tmp_path, recursive=True)

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "[pup-clean] RECURSIVE DRY RUN" in captured.out
    assert "[pup-clean] repositories found: 2" in captured.out
    assert "[pup-clean] repositories succeeded: 2" in captured.out
    assert "[pup-clean] repositories failed: 0" in captured.out
    assert "cleanup targets (successful repositories): 4" in captured.out

    # Repositories must be processed in alphabetical order.
    assert captured.out.index("[pup-clean] repo: repo-a") < (
        captured.out.index("[pup-clean] repo: repo-b")
    )

    for repo in (repo_a, repo_b):
        assert (repo / ".venv").is_dir()
        assert (repo / "site").is_dir()
        assert (repo / "project.log").is_file()
        assert (repo / "README.md").is_file()


def test_recursive_delete(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Delete disposable artifacts while preserving authored content."""
    repo_a = _create_repository(tmp_path / "repo-a")
    repo_b = _create_repository(tmp_path / "repo-b")

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "[pup-clean] RECURSIVE DELETE SUMMARY" in captured.out
    assert "[pup-clean] repositories succeeded: 2" in captured.out
    assert "cleanup targets (successful repositories): 4" in captured.out

    for repo in (repo_a, repo_b):
        assert not (repo / ".venv").exists()
        assert not (repo / "site").exists()
        assert (repo / "project.log").is_file()
        assert (repo / "README.md").is_file()
        assert (repo / ".git").is_dir()


def test_recursive_preserves_non_repository_directories(
    tmp_path: Path,
) -> None:
    """Ordinary directories must never become recursive cleanup targets."""
    repo = _create_repository(tmp_path / "repo-a")

    ordinary = tmp_path / "ordinary-directory"
    ordinary.mkdir()
    (ordinary / ".venv").mkdir()
    (ordinary / "site").mkdir()
    (ordinary / "project.log").write_text("Preserve me", encoding="utf-8")

    # The organizational root must also remain untouched.
    (tmp_path / ".venv").mkdir()
    (tmp_path / "site").mkdir()

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
    )

    assert exit_code == 0
    assert not (repo / ".venv").exists()

    assert (ordinary / ".venv").is_dir()
    assert (ordinary / "site").is_dir()
    assert (ordinary / "project.log").is_file()

    assert (tmp_path / ".venv").is_dir()
    assert (tmp_path / "site").is_dir()


def test_recursive_stops_at_repository_boundary(
    tmp_path: Path,
) -> None:
    """Nested repositories must not be independently processed."""
    outer = _create_repository(tmp_path / "outer")
    inner = _create_repository(outer / "nested" / "inner")

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
    )

    assert exit_code == 0
    assert not (outer / ".venv").exists()

    assert (inner / ".venv").is_dir()
    assert (inner / "site").is_dir()
    assert (inner / "project.log").is_file()


def test_recursive_root_is_repository(
    tmp_path: Path,
) -> None:
    """The search root itself may be a repository."""
    repo = _create_repository(tmp_path / "repo-a")

    exit_code = clean.run(
        root=repo,
        recursive=True,
        delete=True,
    )

    assert exit_code == 0
    assert not (repo / ".venv").exists()
    assert (repo / ".git").is_dir()
    assert (repo / "README.md").is_file()


def test_recursive_defaults_to_current_directory(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    """Recursive mode without an explicit root uses the current directory."""
    repo = _create_repository(tmp_path / "repo-a")
    monkeypatch.chdir(tmp_path)

    exit_code = clean.run(recursive=True, delete=True)

    assert exit_code == 0
    assert not (repo / ".venv").exists()


def test_recursive_filters_cleanup_targets(
    tmp_path: Path,
) -> None:
    """Explicit cleanup targets apply independently to each repository."""
    repo_a = _create_repository(tmp_path / "repo-a")
    repo_b = _create_repository(tmp_path / "repo-b")

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
        paths=(Path(".venv"),),
    )

    assert exit_code == 0

    for repo in (repo_a, repo_b):
        assert not (repo / ".venv").exists()
        assert (repo / "site").is_dir()
        assert (repo / "project.log").is_file()
        assert (repo / "README.md").is_file()


def test_recursive_no_repositories(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Report an error when no repositories are discovered."""
    (tmp_path / ".venv").mkdir()

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
    )

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "no Git repositories found" in captured.err
    assert (tmp_path / ".venv").is_dir()


def test_recursive_missing_root(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Report a nonexistent search root."""
    exit_code = clean.run(
        root=tmp_path / "nonexistent",
        recursive=True,
    )

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "root does not exist" in captured.err


def test_recursive_root_is_file(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Reject a file supplied as the search root."""
    root = tmp_path / "example.txt"
    root.write_text("Not a directory", encoding="utf-8")

    exit_code = clean.run(root=root, recursive=True)

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "root is not a directory" in captured.err


def test_recursive_continues_after_repository_failure(
    tmp_path: Path,
    capsys: CaptureFixture[str],
    monkeypatch: MonkeyPatch,
) -> None:
    """One repository failure must not prevent subsequent cleanup."""
    repo_a = _create_repository(tmp_path / "repo-a")
    repo_b = _create_repository(tmp_path / "repo-b")

    original = clean._clean_repository

    def fail_first(
        *,
        root: Path | None,
        delete: bool,
        generated: bool,
        paths: tuple[Path, ...],
    ) -> int:
        if root == repo_a:
            raise PermissionError("Simulated repository failure")

        return original(root=root, delete=delete, generated=generated, paths=paths)

    monkeypatch.setattr(clean, "_clean_repository", fail_first)

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
    )

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Simulated repository failure" in captured.err
    assert "[pup-clean] repositories processed: 2" in captured.out
    assert "[pup-clean] repositories succeeded: 1" in captured.out
    assert "[pup-clean] repositories failed: 1" in captured.out
    assert "cleanup targets (successful repositories): 2" in captured.out

    assert (repo_a / ".venv").is_dir()
    assert not (repo_b / ".venv").exists()


def test_recursive_skips_symbolic_links(
    tmp_path: Path,
) -> None:
    """Recursive discovery must not follow directory symbolic links."""
    search_root = tmp_path / "search"
    repo = _create_repository(search_root / "repo-a")
    external = _create_repository(tmp_path / "external")

    link = search_root / "linked-repository"

    try:
        link.symlink_to(external, target_is_directory=True)
    except OSError, NotImplementedError:
        pytest.skip("Directory symbolic links are unavailable")

    exit_code = clean.run(
        root=search_root,
        recursive=True,
        delete=True,
    )

    assert exit_code == 0
    assert not (repo / ".venv").exists()

    assert (external / ".venv").is_dir()
    assert (external / "site").is_dir()
    assert (external / "project.log").is_file()


def test_recursive_rejects_linked_root(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """An explicit symbolic-link search root must be rejected."""
    external = _create_repository(tmp_path / "external")
    link = tmp_path / "linked-root"

    try:
        link.symlink_to(external, target_is_directory=True)
    except OSError, NotImplementedError:
        pytest.skip("Directory symbolic links are unavailable")

    exit_code = clean.run(
        root=link,
        recursive=True,
        delete=True,
    )

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "linked directory is not supported" in captured.err
    assert (external / ".venv").is_dir()


@pytest.mark.skipif(
    os.name != "nt",
    reason="Directory junctions are Windows-specific",
)
def test_recursive_skips_windows_junctions(
    tmp_path: Path,
) -> None:
    """Recursive discovery must not follow Windows directory junctions."""
    search_root = tmp_path / "search"
    repo = _create_repository(search_root / "repo-a")
    external = _create_repository(tmp_path / "external")

    junction = search_root / "junction"

    result = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(junction), str(external)],
        capture_output=True,
        check=False,
    )

    if result.returncode != 0:
        pytest.skip("Directory junction creation is unavailable")

    try:
        exit_code = clean.run(
            root=search_root,
            recursive=True,
            delete=True,
        )

        assert exit_code == 0
        assert not (repo / ".venv").exists()

        assert (external / ".venv").is_dir()
        assert (external / "site").is_dir()
        assert (external / "project.log").is_file()

    finally:
        # Remove the junction itself, never its destination.
        junction.rmdir()


def test_recursive_discovers_git_file(
    tmp_path: Path,
) -> None:
    """Discovery must recognize Git worktree-style metadata files."""
    repo = tmp_path / "worktree"
    repo.mkdir()

    (repo / ".git").write_text(
        "gitdir: ../git-metadata",
        encoding="utf-8",
    )

    repositories, errors = clean._discover_repositories(tmp_path)

    assert repositories == (repo,)
    assert errors == ()


def test_recursive_reports_discovery_error(
    tmp_path: Path,
    capsys: CaptureFixture[str],
    monkeypatch: MonkeyPatch,
) -> None:
    """Discovery errors must be reported without losing accessible repositories."""
    repo = _create_repository(tmp_path / "repo-a")

    def partial_discovery(
        root: Path,
    ) -> tuple[tuple[Path, ...], tuple[str, ...]]:
        assert root == tmp_path
        return (repo,), ("Permission denied: inaccessible-directory",)

    monkeypatch.setattr(
        clean,
        "_discover_repositories",
        partial_discovery,
    )

    exit_code = clean.run(
        root=tmp_path,
        recursive=True,
        delete=True,
    )

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Permission denied" in captured.err
    assert "[pup-clean] discovery errors: 1" in captured.out
    assert "[pup-clean] repositories succeeded: 1" in captured.out
    assert not (repo / ".venv").exists()


@pytest.mark.parametrize("recursive", [False, True])
@pytest.mark.parametrize("delete", [False, True])
@pytest.mark.parametrize("generated", [False, True])
@pytest.mark.parametrize("filtered", [False, True])
def test_generated_cleanup_opt_in(
    tmp_path: Path,
    capsys: CaptureFixture[str],
    monkeypatch: MonkeyPatch,
    recursive: bool,
    delete: bool,
    generated: bool,
    filtered: bool,
) -> None:
    """Opt-in and eligibility apply before filtering in every cleanup mode."""
    repositories = [_create_repository(tmp_path / "repo-a")]
    if recursive:
        repositories.append(_create_repository(tmp_path / "org" / "repo-b"))
    outputs = ("data/results.csv", "data/sales.sqlite", "docs/images/chart.png")
    preserved = ("data/input.csv", "docs/images/authored.png", "notes.txt")
    for repo in repositories:
        (repo / "src").mkdir()
        (repo / "src" / "main.py").write_text(
            'df.to_csv("data/results.csv")\n'
            'sqlite3.connect("data/sales.sqlite")\n'
            'fig.savefig("docs/images/chart.png")\n'
            'pd.read_csv("data/input.csv")\n'
            'df.to_csv("notes.txt")\n',
            encoding="utf-8",
        )
        for name in (*outputs, *preserved):
            target = repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("valuable content", encoding="utf-8")

    if not generated:

        def unexpected_inspection(root: Path) -> tuple[Path, ...]:
            pytest.fail(f"Source inspection must be opt-in: {root}")

        monkeypatch.setattr(clean, "discover_generated_paths", unexpected_inspection)

    paths = tuple(Path(name) for name in (*outputs, *preserved)) if filtered else ()
    assert (
        clean.run(
            root=tmp_path if recursive else repositories[0],
            recursive=recursive,
            delete=delete,
            generated=generated,
            paths=paths,
        )
        == 0
    )
    output = capsys.readouterr().out
    scope = "included (--generated)" if generated else "excluded (use --generated)"
    assert f"source-discovered artifacts: {scope}" in output
    for repo in repositories:
        for name in outputs:
            assert (repo / name).exists() is not (generated and delete)
            assert (name in output) is generated
        for name in (*preserved, "README.md", "src/main.py"):
            assert (repo / name).is_file()
            assert name not in output
        assert (repo / "site").exists() is (not delete or filtered)
        assert (repo / "project.log").is_file()
