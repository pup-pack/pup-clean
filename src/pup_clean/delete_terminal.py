"""Terminal reporting."""

from collections.abc import Sequence

from pup_core.base.types import RepositoryContext

from pup_clean.base.types import CleanupTarget

__all__ = ["print_cleanup_plan"]


def print_cleanup_plan(
    context: RepositoryContext,
    targets: Sequence[CleanupTarget],
    *,
    delete: bool,
    generated: bool = False,
) -> None:
    """Print the repository cleanup plan.

    Args:
        context (RepositoryContext): The repository context.
        targets (Sequence[CleanupTarget]): The list of cleanup targets.
        delete (bool): Whether to actually delete the targets or just perform a dry run.
        generated (bool): Whether source-discovered artifacts are included.

    Returns:
        None
    """
    mode = "DELETE" if delete else "DRY RUN"

    print(f"[pup-clean] {mode}")
    print(f"[pup-clean] repo: {context.repo_name}")
    print(f"[pup-clean] root: {context.root}")
    scope = "included (--generated)" if generated else "excluded (use --generated)"
    print(f"[pup-clean] source-discovered artifacts: {scope}")
    print()

    if not targets:
        print("[pup-clean] no cleanup targets found")
        return

    label = "DELETED" if delete else "WOULD DELETE"

    for target in targets:
        suffix = "/" if target.kind == "directory" else ""
        print(f"{label:13} {target.path.as_posix()}{suffix}")

    print()
    print(f"[pup-clean] summary: {len(targets)} cleanup target(s)")

    if not delete:
        flags = "--generated --delete" if generated else "--delete"
        print(f"[pup-clean] nothing deleted; rerun with {flags} to apply cleanup")
