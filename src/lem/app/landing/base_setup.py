"""`checks.setup` again after `base`'s move, before its record: when the move brings commits of
origin's base into the task's worktree (`model/landing/setup_due.py`), the setup runs there, its
output in `setup.log` of the task's folder, so that the polish pass, a repair builder and the
checks after it run in the environment the new base gives. A move that brings in nothing of the
base (the tip holds it already) runs no setup.

The commands come from the main checkout's settings as the base has them (`world.rules`), so a
task's branch cannot change them. Before the move, the commit of origin's base whose setup the
worktree has goes on the record as the setup that waits (`Landing.setup_due`), and it leaves the
record only once the setup after a move passed: a move that git stops, a setup that fails or is
cut, and every later run of `base` run the setup, whatever the base holds by then, and the step
stays due while it waits (`setup_due.holds`). A feature's sync and a part's merge, which move a
feature's worktree outside its landing, write it too (`app/tasks/setup_mark.py`).

The mark of the tip before a move is written here too (`mark`, `base_kept.marked`): a rebase
writes it before it starts (`base.py`), and a merge of origin's base, which writes none before
it, writes it before its setup, so that the run after a failed setup reads the move as it does
after a rebase.
"""

import dataclasses
from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import setup
from lem.model.landing import base_kept, setup_due
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.model.landing.base import After
    from lem.records.base import Sha


def mark(context: frame.Context) -> frame.Context:
    """Write the tip before the move on record, on the commit it forked from origin's base,
    and give the context with that record."""
    world = context.world
    fork = context.ports.git.merge_base(
        context.worktree, world.tip or world.base, world.base
    )
    marked = partial(base_kept.marked, world=world, fork=fork or world.base)
    return dataclasses.replace(context, record=context.write(context.record, marked))


def forked(context: frame.Context) -> Sha:
    """The commit of origin's base whose setup the worktree has: the commit the tip before
    the move forked from."""
    landing = context.record.landing or Landing()
    git, where, onto = context.ports.git, context.worktree, context.world.base
    start = setup_due.start(landing, context.world)
    return git.merge_base(where, start, onto) or onto


def waiting(context: frame.Context, fork: Sha | None) -> frame.Context:
    """The context with `fork` on record as the setup that waits, or none."""
    change = partial(setup_due.waits, fork=fork)
    return dataclasses.replace(context, record=context.write(context.record, change))


def due(context: frame.Context) -> frame.Context:
    """Before the move: the context with the setup that waits on record, when the settings
    name a setup and the tip before the move does not hold origin's base, so that the move
    brings commits of it in."""
    landing = context.record.landing or Landing()
    if not context.world.rules.setup or landing.setup_due is not None:
        return context
    fork = forked(context)
    return context if fork == context.world.base else waiting(context, fork)


def ran(context: frame.Context) -> None:
    """Run `checks.setup` in the worktree; refused at the first command that fails."""
    commands = context.world.rules.setup
    one = setup.failed(setup.ran_all(commands, context.worktree, context.folder))
    if one is not None:
        said = setup_due.Failed(
            command=one.command,
            exit=one.exit,
            log=str(context.folder / setup.LOG),
            where=str(context.worktree),
        )
        raise setup_due.failed(context.record, context.world, said)


def settled(context: frame.Context, after: After) -> frame.Context:
    """Run `checks.setup` in the worktree when a setup waits, whatever the move brought in,
    and give the context after it, with no setup that waits; refused at the first command
    that fails, with the setup still waiting."""
    landing = context.record.landing or Landing()
    if landing.setup_due is None:
        return context
    if context.world.rules.setup:
        # A merge wrote no mark before it, as a rebase does.
        if setup_due.unmarked(landing, context.world, after.tip):
            context = mark(context)
        ran(context)
    return waiting(context, None)
