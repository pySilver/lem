"""`base`'s rebase through each stop whose files are all built files of the settings: Lem runs
their commands, takes what they wrote and goes on, with no builder, as often as the rebase stops
(`rebuild_stop.py`). Each rebuild is noted on the mark of the rebase before it goes on.

A stop with a file that is not built, a rebuild that failed, or a go-on git refuses ends in the
stop of today (`base_stop.py`): the rebase is undone, and a conflict is refused with every file
of its stops, for a builder. So does any stop of a plain rebase that left out a commit of the
change whose patch the base holds: a rebuild would end a rebase that lost that commit, and the
stop of today gives the builder the rebase that reapplies it.
"""

import dataclasses
from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import base_stop, rebuild_stop
from lem.model.landing import base_kept, rebuild
from lem.ports.git_facts import Conflict, GitRefused

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.kernel.errors import Refusal
    from lem.records.base import Sha
    from lem.records.landing.start import Based, Rebuilt


def left_behind(context: frame.Context) -> bool:
    """Whether the plain rebase leaves out a commit of the tip before it whose patch origin's
    base holds."""
    tip = context.world.tip
    if tip is None:
        return False
    return bool(context.ports.git.left_out(context.worktree, context.world.base, tip))


def rebuilt(context: frame.Context, files: rebuild.Paths) -> tuple[Rebuilt, ...] | str:
    """The rebuild of a stop's files: the record of each file it staged, or why it failed;
    empty for a stop with a file that is not built, where no command runs."""
    commands = rebuild.commands_of(files, context.world.rules.built)
    if commands is None:
        return ""
    run = rebuild_stop.ran_at(context, files, commands)
    said = rebuild_stop.checked(context, files, run)
    return said or rebuild_stop.staged(context, files, run)


def noted(context: frame.Context, made: tuple[Rebuilt, ...]) -> frame.Context:
    """The context with the rebuilds `made` noted on the mark of the rebase."""
    change = partial(base_kept.noted, made=made)
    return dataclasses.replace(context, record=context.write(context.record, change))


def stopped(
    context: frame.Context, files: rebuild.Paths, kept: Based | None, said: str
) -> Refusal:
    """The refusal of the stop of today for a conflict on `files`, with why its rebuild
    failed when `said` says."""
    return base_stop.stopped(context, Conflict(files=files), kept, failed=said or None)


def rebased(
    context: frame.Context, kept: Based | None
) -> tuple[frame.Context, Sha, tuple[Rebuilt, ...]]:
    """Rebase the worktree onto origin's base, through each stop whose files are all built,
    when it leaves out no commit of the change: the tip it made, with the context after the
    notes and each rebuild; the refusal of the stop of today otherwise. `kept` is what the
    record held before the mark."""
    files: rebuild.Paths = ()
    done: tuple[Rebuilt, ...] = ()
    made = context.ports.git.rebase(context.worktree, context.world.base, reapply=False)
    if isinstance(made, Conflict) and left_behind(context):
        raise stopped(context, made.files, kept, "")
    while isinstance(made, Conflict):
        files = tuple(sorted({*files, *made.files}))
        said = rebuilt(context, made.files)
        if isinstance(said, str):
            raise stopped(context, files, kept, said)
        done = rebuild.summed(done, said)
        context = noted(context, said)
        made = context.ports.git.go_on(context.worktree)
    if isinstance(made, GitRefused):
        raise base_stop.stopped(context, made, kept)
    return context, made, done
