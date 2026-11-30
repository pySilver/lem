"""`checks.setup` again after `base`'s move, before its record: when what origin's base brought
in since the tip before the move changed a dependency file (`model/landing/setup_due.py`), the
setup runs in the task's worktree, its output in `setup.log` of the task's folder, so that the
polish pass, a repair builder and the checks after it run in an environment that matches the
new lock file. A move that brought in none runs no setup.

The commands come from the main checkout's settings as the base has them (`world.rules`), so a
task's branch cannot change them. A command that fails is refused before the move is on record,
so the next `base` runs the setup again: a rebase is marked on record before it starts
(`base_kept.marked`), and a merge of origin's base is marked here, before the setup.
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


def brought_in(context: frame.Context, after: After) -> tuple[str, ...]:
    """The dependency files origin's base changed between the commit the tip before the move
    forked from and the base the move went onto."""
    git, where, onto = context.ports.git, context.worktree, context.world.base
    start = setup_due.start(context.record.landing or Landing(), context.world, after)
    fork = git.merge_base(where, start, onto) or onto
    if fork == onto:
        return ()
    return setup_due.brought(git.diff_stat(where, fork, onto).paths)


def marked(context: frame.Context, after: After) -> frame.Context:
    """The context with the tip before the move marked on record, when this run's move wrote
    no mark (a merge), so that a setup that fails or is cut finds that tip again."""
    world = context.world
    if not setup_due.unmarked(context.record.landing or Landing(), world, after):
        return context
    tip = world.tip or world.base
    fork = context.ports.git.merge_base(context.worktree, tip, world.base)
    change = partial(base_kept.marked, world=world, fork=fork or world.base)
    return dataclasses.replace(context, record=context.write(context.record, change))


def settled(context: frame.Context, after: After) -> frame.Context:
    """Run `checks.setup` in the worktree when the move brought in a changed dependency file,
    and give the context after it; refused at the first command that fails."""
    commands = context.world.rules.setup
    files = brought_in(context, after) if commands else ()
    if not files:
        return context
    context = marked(context, after)
    one = setup.failed(setup.ran_all(commands, context.worktree, context.folder))
    if one is not None:
        said = setup_due.Failed(
            command=one.command,
            exit=one.exit,
            log=str(context.folder / setup.LOG),
            where=str(context.worktree),
        )
        raise setup_due.failed(context.record, context.world, files, said)
    return context
