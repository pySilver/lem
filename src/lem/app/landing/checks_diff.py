"""The facts of a change that the polish pass reads and the `Git` port does not give yet: the
paths it added, the paths it changed, and the paths a commit touched (`changed` and
`cmd_polish` on `main`).

A stand-in until the port has them (`notes/land-checks.md`).
"""

from typing import TYPE_CHECKING

from lem.app.landing import checks_git

if TYPE_CHECKING:
    from pathlib import Path

DIFF = "diff"
NAMES = "--name-only"


def added(where: Path, base: str, tip: str) -> tuple[str, ...]:
    """The paths the change adds, a moved file as the path that came."""
    return checks_git.listed(
        where, DIFF, NAMES, "--no-renames", "--diff-filter=A", "-z", base, tip
    )


def paths(where: Path, base: str, tip: str) -> tuple[str, ...]:
    """Every path that differs between two commits; a rename is the path that went and the
    path that came."""
    return checks_git.listed(where, DIFF, NAMES, "--no-renames", "-z", base, tip)


def touched(where: Path, commit: str) -> tuple[str, ...]:
    """The paths one commit changed."""
    return checks_git.listed(
        where,
        "diff-tree",
        "--no-commit-id",
        NAMES,
        "--no-renames",
        "-r",
        "-z",
        commit,
    )
