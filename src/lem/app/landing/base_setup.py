"""`checks.setup` again after `base`'s move, before its record: when what origin's base brought
in since the tip before the move forked from it changed a dependency file
(`model/landing/setup_due.py`), the setup runs in the task's worktree, its output in `setup.log`
of the task's folder, so that the polish pass, a repair builder and the checks after it run in
an environment that matches the new lock file. A move that brought in none runs no setup.

The commands come from the main checkout's settings as the base has them (`world.rules`), so a
task's branch cannot change them. Before the move, the commit of origin's base whose setup the
worktree has goes on the record as the setup that waits (`Landing.setup_due`), and it leaves the
record only once the setup after a move passed: a move that git stops, a setup that fails or is
cut, and a later move onto a base that moved on again all run the setup from that commit.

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
    """The commit of origin's base whose setup the worktree has: the setup that waits on
    record, else the commit the tip before the move forked from."""
    landing = context.record.landing or Landing()
    if landing.setup_due is not None:
        return landing.setup_due
    git, where, onto = context.ports.git, context.worktree, context.world.base
    start = setup_due.start(landing, context.world)
    return git.merge_base(where, start, onto) or onto


def brought_in(context: frame.Context, fork: Sha) -> tuple[str, ...]:
    """The dependency files origin's base changed between `fork` and the base the move goes
    onto."""
    git, where, onto = context.ports.git, context.worktree, context.world.base
    if fork == onto:
        return ()
    return setup_due.brought(git.diff_stat(where, fork, onto).paths)


def waiting(context: frame.Context, fork: Sha | None) -> frame.Context:
    """The context with `fork` on record as the setup that waits, or none."""
    change = partial(setup_due.waits, fork=fork)
    return dataclasses.replace(context, record=context.write(context.record, change))


def due(context: frame.Context) -> frame.Context:
    """Before the move: the context with the setup that waits on record, when the settings
    name a setup and origin's base brought in a changed dependency file since the commit
    whose setup the worktree has."""
    landing = context.record.landing or Landing()
    if not context.world.rules.setup or landing.setup_due is not None:
        return context
    fork = forked(context)
    return waiting(context, fork) if brought_in(context, fork) else context


def ran(context: frame.Context, files: tuple[str, ...]) -> None:
    """Run `checks.setup` in the worktree; refused at the first command that fails, with the
    dependency files `files` the move brought in."""
    commands = context.world.rules.setup
    one = setup.failed(setup.ran_all(commands, context.worktree, context.folder))
    if one is not None:
        said = setup_due.Failed(
            command=one.command,
            exit=one.exit,
            log=str(context.folder / setup.LOG),
            where=str(context.worktree),
        )
        raise setup_due.failed(context.record, context.world, files, said)


def settled(context: frame.Context, after: After) -> frame.Context:
    """Run `checks.setup` in the worktree when a setup waits and the move brought in a changed
    dependency file since it, and give the context after it, with no setup that waits;
    refused at the first command that fails."""
    landing = context.record.landing or Landing()
    fork = landing.setup_due
    if fork is None:
        return context
    files = brought_in(context, fork) if context.world.rules.setup else ()
    if files:
        # A merge wrote no mark before it, as a rebase does.
        if setup_due.unmarked(landing, context.world, after.tip):
            context = mark(context)
        ran(context, files)
    return waiting(context, None)
