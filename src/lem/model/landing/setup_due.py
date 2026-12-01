"""When `base` runs `checks.setup` again in the task's worktree: after each move that brings
commits of origin's base into it, before its record and the checks (`app/landing/base_setup.py`).
No list of files decides it: a setup reads files that no list names for every project. The
release of Lem 0.4.5 changed only the version in `.claude-plugin/plugin.json`, which uv reads
as a cache key, and five of eleven open worktrees then had an installed Lem of 0.4.4 and a red
check until `uv sync --locked` ran by hand (this repository, 2026-12-01). A project's setup is
one that can run again; here one with nothing to do took under two seconds (`uv sync --locked`
and `npm ci`, three runs each in a worktree, 2026-12-01).

What counts is what origin's base brought in since the commit the tip before the move forked
from, never a change of the task's own branch, whose builder runs the setup as he works. That
commit goes on the record (`Landing.setup_due`) before the move, and stays there until a setup
after it passes: a move that git stops on a conflict, a move whose setup fails or is cut, and a
move after it onto a base that moved on again, or back, all find it, so the next `base` runs
the setup again, whatever that base holds.
"""

import shlex
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing.world import Due, Held
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Sha
    from lem.records.record import Record


class Failed(Frozen, frozen=True, kw_only=True):
    """A command of the setup that failed after the move: the command, its exit, the file of
    its output and the worktree it ran in."""

    command: str
    exit: int
    log: str
    where: str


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


def holds(record: Record, _world: World) -> Held | Due:
    """A setup that waits keeps `base` due, after the rows of `base.holds` and whatever the
    base is: a tip that holds origin's base, also one origin's base went back to, does not
    clear it (`landing.md` C)."""
    if (record.landing or Landing()).setup_due is None:
        return Held(why="no setup of the worktree waits")
    return Due(step="base", why="a setup of the worktree waits (`checks.setup`)")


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


def failed(record: Record, world: World, said: Failed) -> Refusal:
    """The refusal of a setup that failed after origin's base came into the worktree: the
    command, its exit and its log, and the way on, which runs the setup again."""
    onto, slug = world.rules.base, record.task.slug
    where = shlex.quote(said.where)
    return Refusal(
        "setup",
        f"origin/{onto} came into the worktree {said.where}, so Lem ran checks.setup there "
        f"again, and `{said.command}` failed (exit {said.exit}; its output is in "
        f"{said.log}): the checks cannot run in the old environment",
        "repair the command in .lem/settings.toml of the main checkout, or the environment "
        f"in the worktree {where}; then run lem land base {slug} again, which runs the "
        "setup again",
    )
