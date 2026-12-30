"""Clean known disposable and source-generated repository artifacts.

--recursive option requirements include:

- Discover Git repositories at arbitrary directory depths.
- Process each repository independently using the existing cleanup logic.
- Stop descending once a repository is discovered.
- Never traverse symbolic links or directory junctions.
- Never treat ordinary organizational folders as repositories.
- Process repositories in deterministic alphabetical order.
- Report invalid roots, inaccessible directories, and missing repositories clearly.
- Continue processing other repositories if an individual repository fails.
- Print an aggregate summary of repositories processed, cleanup targets, and failures.
- Return a nonzero exit code if any repository fails.
"""

from importlib import resources
import os
from pathlib import Path
import shutil
import sys
import tomllib
from typing import Any

from pup_core.base.errors import PupCoreError
from pup_core.inspect.detect import detect_repository
from pup_core.paths.safe import safe_repo_path

from pup_clean.base.types import CleanupTarget
from pup_clean.delete_terminal import print_cleanup_plan
from pup_clean.inspect_generated import discover_generated_paths

__all__ = ["run"]


def _load_defaults() -> dict[str, Any]:
    """Load explicit cleanup defaults from packaged TOML data."""
    defaults_file = resources.files("pup_clean").joinpath(
        "data",
        "cleanup_defaults.toml",
    )

    return tomllib.loads(defaults_file.read_text(encoding="utf-8"))


_DEFAULTS = _load_defaults()

_CLEANUP_FILES = tuple(_DEFAULTS["files"])
_CLEANUP_DIRECTORIES = tuple(_DEFAULTS["directories"])


def run(
    *,
    root: Path | None = None,
    delete: bool = False,
    recursive: bool = False,
    generated: bool = False,
    paths: tuple[Path, ...] = (),
) -> int:
    """Preview or remove known disposable and generated repository artifacts.

    Args:
        root: Repository root or recursive search root.
            If None, detect the current repository root in single-repository
            mode or use the current directory in recursive mode.
        delete: Whether to delete detected cleanup targets.
            False means dry-run only.
        generated: Whether to include source-discovered artifacts, which may
            contain valuable data. False skips source inspection entirely.
        recursive: Whether to discover and clean repositories recursively.
        paths: Optional repository-relative cleanup targets.
            When provided, operate only on detected targets matching these
            paths within each repository.

    Returns:
        Process exit code.
    """
    try:
        if recursive:
            return _clean_recursive(
                root=root if root is not None else Path.cwd(),
                delete=delete,
                generated=generated,
                paths=paths,
            )

        _clean_repository(
            root=root,
            delete=delete,
            generated=generated,
            paths=paths,
        )

    except (PupCoreError, OSError, ValueError, RuntimeError) as exc:
        print(f"[pup-clean] ERROR: {exc}", file=sys.stderr)
        return 1

    return 0


def _clean_repository(
    *,
    root: Path | None,
    delete: bool,
    generated: bool,
    paths: tuple[Path, ...],
) -> int:
    """Clean one repository and return its cleanup target count."""
    repository = detect_repository(root)
    targets = _detect_cleanup_targets(repository.root, generated=generated)

    if paths:
        selected_paths = set(paths)
        targets = tuple(target for target in targets if target.path in selected_paths)

        # WHY: A mistyped path should not look like a repository that is already clean.
        matched = {target.path for target in targets}
        for path in sorted(selected_paths - matched):
            print(
                f"[pup-clean] NOTE: no cleanup target matches: {path}",
                file=sys.stderr,
            )

    if delete:
        _delete_cleanup_targets(repository.root, targets)

    print_cleanup_plan(
        repository,
        targets,
        delete=delete,
        generated=generated,
    )

    return len(targets)


def _clean_recursive(
    *,
    root: Path,
    delete: bool,
    generated: bool,
    paths: tuple[Path, ...],
) -> int:
    """Discover and clean repositories independently."""
    root = root.absolute()

    if not root.exists():
        print(f"[pup-clean] ERROR: root does not exist: {root}", file=sys.stderr)
        return 1

    if not root.is_dir():
        print(f"[pup-clean] ERROR: root is not a directory: {root}", file=sys.stderr)
        return 1

    # Reject linked search roots, including linked ancestors.
    for directory in (root, *root.parents):
        if directory.is_symlink() or directory.is_junction():
            print(
                f"[pup-clean] ERROR: linked directory is not supported: {directory}",
                file=sys.stderr,
            )
            return 1

    mode = "DELETE" if delete else "DRY RUN"

    print(f"[pup-clean] RECURSIVE {mode}")
    print(f"[pup-clean] search root: {root}")
    print()

    repositories, discovery_errors = _discover_repositories(root)

    for error in discovery_errors:
        print(f"[pup-clean] ERROR: {error}", file=sys.stderr)

    if not repositories:
        print(
            f"[pup-clean] ERROR: no Git repositories found under {root}",
            file=sys.stderr,
        )
        return 1

    print(f"[pup-clean] repositories found: {len(repositories)}")
    print()

    succeeded = 0
    failed = 0
    total_targets = 0

    for index, repository_root in enumerate(repositories, start=1):
        print(
            f"[pup-clean] repository {index}/{len(repositories)}: "
            f"{repository_root.relative_to(root)}"
        )

        try:
            total_targets += _clean_repository(
                root=repository_root,
                delete=delete,
                generated=generated,
                paths=paths,
            )
            succeeded += 1

        except (PupCoreError, OSError, ValueError, RuntimeError) as exc:
            failed += 1
            print(
                f"[pup-clean] ERROR: {repository_root}: {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )

        print()

    print(f"[pup-clean] RECURSIVE {mode} SUMMARY")
    print(f"[pup-clean] search root: {root}")
    print(f"[pup-clean] repositories found: {len(repositories)}")
    print(f"[pup-clean] repositories processed: {succeeded + failed}")
    print(f"[pup-clean] repositories succeeded: {succeeded}")
    print(f"[pup-clean] repositories failed: {failed}")
    print(f"[pup-clean] discovery errors: {len(discovery_errors)}")
    print(f"[pup-clean] cleanup targets (successful repositories): {total_targets}")

    if not delete:
        print(
            "[pup-clean] nothing deleted; "
            f"rerun with --recursive{' --generated' if generated else ''} "
            "--delete to apply cleanup"
        )
    elif failed:
        print(
            "[pup-clean] WARNING: failed repositories may be partially cleaned",
            file=sys.stderr,
        )

    return 1 if failed or discovery_errors else 0


def _discover_repositories(
    root: Path,
) -> tuple[tuple[Path, ...], tuple[str, ...]]:
    """Discover Git repositories without traversing linked directories.

    Stop descending when a repository is found.

    Returns:
        Discovered repository roots and discovery errors.
    """
    repositories: list[Path] = []
    errors: list[str] = []

    def on_error(exc: OSError) -> None:
        """Record a directory traversal error."""
        errors.append(str(exc))

    for directory, subdirectories, filenames in os.walk(
        root,
        topdown=True,
        onerror=on_error,
        followlinks=False,
    ):
        current = Path(directory)

        # Recognize conventional repositories and Git worktrees.
        if ".git" in subdirectories or ".git" in filenames:
            marker = current / ".git"

            if marker.is_symlink() or marker.is_junction():
                errors.append(f"Linked Git metadata is not supported: {marker}")
                subdirectories.clear()
                continue

            if marker.is_dir() or marker.is_file():
                repositories.append(current)
                subdirectories.clear()
                continue

        # Prune linked directories before os.walk descends into them.
        allowed: list[str] = []

        for name in sorted(subdirectories, key=str.casefold):
            if name == ".git":
                continue

            candidate = current / name

            try:
                if candidate.is_symlink() or candidate.is_junction():
                    continue

                allowed.append(name)

            except OSError as exc:
                errors.append(f"Cannot inspect directory {candidate}: {exc}")

        subdirectories[:] = allowed

    return (
        tuple(
            sorted(
                repositories,
                key=lambda path: (
                    path.as_posix().casefold(),
                    path.as_posix(),
                ),
            )
        ),
        tuple(errors),
    )


def _detect_cleanup_targets(
    root: Path, *, generated: bool = False
) -> tuple[CleanupTarget, ...]:
    """Detect explicit and source-generated cleanup targets."""
    targets: dict[Path, CleanupTarget] = {}

    # Explicit universal cleanup targets.
    for relative_path in _CLEANUP_FILES:
        absolute_path = safe_repo_path(root, relative_path)

        if absolute_path.is_file():
            path = Path(relative_path)
            targets[path] = CleanupTarget(
                path=path,
                kind="file",
            )

    for relative_path in _CLEANUP_DIRECTORIES:
        absolute_path = safe_repo_path(root, relative_path)

        if absolute_path.is_dir():
            path = Path(relative_path)
            targets[path] = CleanupTarget(
                path=path,
                kind="directory",
            )

    # WHY: Source-discovered artifacts may contain valuable persistent data.
    if generated:
        # Project-specific artifacts discovered by inspecting src/**/*.py.
        for relative_path in discover_generated_paths(root):
            absolute_path = safe_repo_path(root, relative_path)

            if absolute_path.is_file():
                targets[relative_path] = CleanupTarget(
                    path=relative_path,
                    kind="file",
                )

    return tuple(
        targets[path]
        for path in sorted(
            targets,
            key=lambda path: path.as_posix(),
        )
    )


def _delete_cleanup_targets(
    root: Path,
    targets: tuple[CleanupTarget, ...],
) -> None:
    """Delete detected cleanup targets."""
    for target in targets:
        absolute_path = safe_repo_path(root, target.path)

        if target.kind == "directory":
            if absolute_path.is_dir():
                shutil.rmtree(absolute_path)

        elif absolute_path.is_file():
            absolute_path.unlink()
