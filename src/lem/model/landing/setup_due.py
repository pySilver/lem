"""When `base` runs `checks.setup` again in the task's worktree: after its move, before its
record and the checks, when what origin's base brought in changed a dependency file
(`app/landing/base_setup.py`). A rebase onto a base that added a package left the worktree's
environment without it, and the checks failed on what the change did not cause (this
repository, 2026-11-30: three tasks failed 13 unit and 2 browser cases on python-multipart until
`uv sync --locked` ran by hand in each worktree).

A file counts by its name, in any folder, from a fixed list of the files the well-known package
managers read (`docs/plans/2026-11-30-rebase-with-new-lock-runs-setup.md`, "Decisions"): a file
the list misses leaves the checks red with the missing package, never green. What counts is what
origin's base brought in since the commit the tip before the move forked from, never a change of
the task's own branch, whose builder runs the setup as he works. That commit goes on the record
(`Landing.setup_due`) before the move, and stays there until the setup after it passes: a move
that git stops on a conflict, a move whose setup fails or is cut, and a move after it onto a
base that moved on again all find it, so the next `base` runs the setup again.
"""

import shlex
from fnmatch import fnmatchcase
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.landing.world import World
    from lem.records.base import Sha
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


def start(landing: Landing, world: World) -> Sha:
    """The tip before the move, read before it: the tip before a conflict a builder rebased
    past by hand, which a resolution that waits keeps; else the tip on record, of a move on
    record or of the mark of one that is not (a rebase a stop cut, or a move whose setup
    failed); else the tip `base` read."""
    waiting = landing.resolution
    if waiting is not None and waiting.after == waiting.before:
        return waiting.before
    if landing.based is not None:
        return landing.based.tip
    return world.tip or world.base


def waits(record: Record, fork: Sha | None) -> Record:
    """The record with `fork`, the commit of origin's base whose setup the worktree has, as
    the setup that waits for a move; None once the setup after the move passed."""
    landing = record.landing or Landing()
    return replace(record, landing=replace(landing, setup_due=fork))


def unmarked(landing: Landing, world: World, tip: Sha) -> bool:
    """Whether this run moved the tip to `tip` and the record does not name the tip before as
    a mark does (`base_kept.marked`): a merge of origin's base, which writes no mark before
    it, as a rebase does."""
    if tip == world.tip:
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
