"""One rebuild at a stop of `base`'s rebase whose files are all built: each built file of the stop
deleted, so that a command that writes none leaves it missing and never git's conflict marks;
the commands run (`rebuild_run.py`); what they changed read from git before and after; and then
the built files staged, or why the rebuild failed (`model/landing/rebuild.py`).

What changed is each path whose file differs from the index, whose index entry differs from
HEAD's, or that git does not ignore and tracks not, after the commands and not before, or the
other way round. A failed rebuild removes each untracked path the commands made, so that the
worktree after the undo of the rebase is as it was before it.
"""

import dataclasses
import os
from typing import TYPE_CHECKING

from lem.app.landing import rebuild_run
from lem.model.landing import rebuild, rebuild_said

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame
    from lem.ports.git_facts import Pending
    from lem.records.landing.start import Rebuilt


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Run:
    """The commands of one rebuild and what git showed before and after them."""

    ran: tuple[rebuild.Ran, ...]
    before: Pending
    after: Pending

    @property
    def changed(self) -> frozenset[str]:
        """Each path the commands changed in the worktree or the index, or made untracked."""
        was = set(self.before.staged.items())
        entries = was ^ set(self.after.staged.items())
        unstaged = set(self.before.unstaged) ^ set(self.after.unstaged)
        staged = {path for path, _ in entries}
        return frozenset(staged | unstaged | self.made | self.gone)

    @property
    def made(self) -> frozenset[str]:
        """Each untracked path the commands made."""
        return frozenset(self.after.untracked) - frozenset(self.before.untracked)

    @property
    def gone(self) -> frozenset[str]:
        """Each untracked path that is untracked no more after the commands."""
        return frozenset(self.before.untracked) - frozenset(self.after.untracked)


def ran_at(
    context: frame.Context, files: rebuild.Paths, commands: tuple[str, ...]
) -> Run:
    """Delete each built file of the stop, and run its commands, with what git shows before
    and after them."""
    git, where = context.ports.git, context.worktree
    for path in files:
        (where / path).unlink(missing_ok=True)
    before = git.pending(where)
    done = rebuild_run.each(commands, where, context.folder / rebuild_run.LOG)
    return Run(ran=done, before=before, after=git.pending(where))


def absent(where: Path, path: str) -> bool:
    """Whether no file, nor a link, is at `path` in `where`."""
    return not os.path.lexists(where / path)


def may(context: frame.Context, run: Run) -> frozenset[str]:
    """What the rebuild may change: each path the settings name with a command that ran."""
    return rebuild.allowed(context.world.rules.built, (one.command for one in run.ran))


def checked(context: frame.Context, files: rebuild.Paths, run: Run) -> str:
    """Why the rebuild failed, its untracked paths removed; empty when it held."""
    where = context.worktree
    missing = tuple(path for path in files if absent(where, path))
    outside = rebuild.outside(run.changed, may(context, run))
    said = rebuild_said.failure(run.ran, missing, outside, rebuild_run.LIMIT)
    if said:
        for path in run.made:
            (where / path).unlink(missing_ok=True)
    return said


def staged(
    context: frame.Context, files: rebuild.Paths, run: Run
) -> tuple[Rebuilt, ...]:
    """Stage the built files of the stop, and each other path a command that ran may change
    and changed, and give the record of each."""
    where = context.worktree
    others = (run.changed & may(context, run)) - run.gone
    paths = tuple(sorted({*files, *others}))
    context.ports.git.stage(where, paths)
    return rebuild.rebuilt_of(paths, context.world.rules.built, files)
