"""When `base` runs `checks.setup` again in the task's worktree: after its move, before its
record and the checks, when what origin's base brought in changed a dependency file
(`app/landing/base_setup.py`). A rebase onto a base that added a package left the worktree's
environment without it, and the checks failed on what the change did not cause (this
repository, 2026-11-30: three tasks failed 13 unit and 2 browser cases on python-multipart until
`uv sync --locked` ran by hand in each worktree).

A file counts by its name, in any folder, from a fixed list of the files the well-known package
managers read (`docs/plans/2026-11-30-rebase-with-new-lock-runs-setup.md`, "Decisions"): a file
the list misses leaves the checks red with the missing package, never green. What counts is what
origin's base brought in since the tip before the move forked from it, never a change of the
task's own branch, whose builder runs the setup as he works. A move whose setup failed or was
cut is not on record, so the next `base` finds the same tip before and runs the setup again.
"""

import shlex
from fnmatch import fnmatchcase
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.landing.base import After
    from lem.model.landing.world import World
    from lem.records.base import Sha
    from lem.records.landing.record import Landing
    from lem.records.record import Record

# The files of the well-known package managers and of the tools that pin a runtime's version.
FILES = frozenset(
    (
        "uv.lock",
        "pyproject.toml",
        "poetry.lock",
        "Pipfile",
        "Pipfile.lock",
        "package.json",
        "package-lock.json",
        "npm-shrinkwrap.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "bun.lockb",
        "bun.lock",
        "Gemfile",
        "Gemfile.lock",
        "Cargo.toml",
        "Cargo.lock",
        "go.mod",
        "go.sum",
        "composer.json",
        "composer.lock",
        "mix.lock",
        ".python-version",
        ".nvmrc",
        ".node-version",
        ".tool-versions",
    )
)
# The names that count by their shape: pip's requirements files.
SHAPES = ("requirements*.txt",)


class Failed(Frozen, frozen=True, kw_only=True):
    """A command of the setup that failed after the move: the command, its exit, the file of
    its output and the worktree it ran in."""

    command: str
    exit: int
    log: str
    where: str


def dependency(path: str) -> bool:
    """Whether the file at `path` is one a setup reads, by its name in any folder."""
    name = PurePosixPath(path).name
    return name in FILES or any(fnmatchcase(name, shape) for shape in SHAPES)


def brought(paths: Iterable[str]) -> tuple[str, ...]:
    """The dependency files among `paths`, in their order."""
    return tuple(path for path in paths if dependency(path))


def start(landing: Landing, world: World, after: After) -> Sha:
    """The tip before the move: the tip before a rebase a stop cut before its record; else the
    tip before a conflict a builder rebased past by hand, which a resolution that waits keeps;
    else, when this run moved nothing, the tip on record while the base on record is not
    origin's base (a move whose setup failed or was cut, or a builder's own rebase); else the
    tip `base` read."""
    if after.before is not None:
        return after.before
    waiting = landing.resolution
    if waiting is not None and waiting.after == waiting.before:
        return waiting.before
    based = landing.based
    if based is None or after.tip != world.tip:
        return world.tip or after.tip
    return after.tip if based.base == world.base else based.tip


def unmarked(landing: Landing, world: World, after: After) -> bool:
    """Whether this run moved the tip and the record does not name the tip before as a mark
    does (`base_kept.marked`): a merge of origin's base, which writes no mark before it, as a
    rebase does."""
    if after.tip == world.tip:
        return False
    based = landing.based
    if based is None:
        return True
    return based.tip != world.tip or based.before != based.tip


def failed(
    record: Record, world: World, files: tuple[str, ...], said: Failed
) -> Refusal:
    """The refusal of a setup that failed after the move brought in the dependency files
    `files`: the command, its exit and its log, and the way on, which runs the setup again."""
    onto, slug = world.rules.base, record.task.slug
    named, where = ", ".join(files), shlex.quote(said.where)
    return Refusal(
        "setup",
        f"origin/{onto} brought in changed dependency file(s) ({named}), so Lem ran "
        f"checks.setup again in the worktree {said.where}, and `{said.command}` failed (exit "
        f"{said.exit}; its output is in {said.log}): the checks cannot run in the old "
        "environment",
        "repair the command in .lem/settings.toml of the main checkout, or the environment "
        f"in the worktree {where}; then lem land base {slug} runs again, and runs the setup "
        "again",
    )
