"""`lem land base`: the task's branch onto origin's base, by the plain rebase when the tip does
not hold it. A stop whose files are all built files of the settings is rebuilt by their commands
and the rebase goes on (`base_rebuild.py`). A rebase that stops on other files, whose rebuild
fails or that git refuses is undone, and nothing of it is kept but the files a builder
resolves; what the rebase kept of the change is judged from git's merges
(`model/landing/base.py`). A feature takes in origin's base by a merge commit, as its sync does
(`base_merge.py`). After the move and before its record, `checks.setup` runs again in the
worktree when what origin's base brought in changed a dependency file (`base_setup.py`); a setup
that fails leaves the move off the record, so the next run sets it up again."""

import dataclasses
from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    base_after,
    base_facts,
    base_merge,
    base_polish,
    base_rebuild,
    base_setup,
    frame,
    step,
)
from lem.kernel.errors import Refusal
from lem.model.landing import base, base_empty, base_kept
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.landing.start import Based


def mark(context: frame.Context) -> frame.Context:
    """Write the tip before the rebase on record, and give the context with that record."""
    world = context.world
    fork = context.ports.git.merge_base(
        context.worktree, world.tip or world.base, world.base
    )
    marked = partial(base_kept.marked, world=world, fork=fork or world.base)
    return dataclasses.replace(context, record=context.write(context.record, marked))


def rebased(context: frame.Context) -> tuple[frame.Context, base.After]:
    """Rebase the worktree onto origin's base by the commit the world read, git's merge of the
    tip before onto it asked first (a git too old for it is refused before the branch moves)
    and the tip before it marked on record, through each stop whose files are all built
    (`base_rebuild.py`); give the context after the mark and the facts after the rebase."""
    merged = base_after.merged_of(context, context.world.tip)
    kept = (context.record.landing or Landing()).based
    context, tip, rebuilt = base_rebuild.rebased(mark(context), kept)
    return context, base_after.after(context, tip, merged, rebuilt)


def stayed(context: frame.Context) -> base.After:
    """The facts of a tip that holds origin's base already; the tip before a rebase a stop
    cut before its record, and the rebuilds of that rebase, are taken from the record's
    mark."""
    start = base_after.recovered(context)
    tip = context.world.tip or context.world.base
    after = base_after.after(context, tip, base_after.merged_of(context, start))
    marked = (context.record.landing or Landing()).based
    rebuilt = marked.rebuilt if start is not None and marked is not None else ()
    return msgspec.structs.replace(after, before=start, rebuilt=rebuilt)


def moved(context: frame.Context) -> tuple[frame.Context, base.After]:
    """The facts after the move `base` decides: a rebase onto origin's base, or none; or why
    it may not move now."""
    where = str(context.worktree)
    move = base.decide(context.record, context.world, base_facts.before(context), where)
    if isinstance(move, Refusal):
        raise move
    if move == "rebase":
        return rebased(context)
    if move == "merge":
        return context, base_merge.merged_in(context)
    return context, stayed(context)


def recorded(context: frame.Context, after: base.After) -> Based:
    """Write where the move left the branch, the polish pass, a builder's resolution or Lem's
    rebuild of the built files as the resolution, and the rebuilds of the move."""
    based = base.judged(context.world, after)
    polished = base_polish.polish(context, after.tip, after.before)
    context.write(
        context.record,
        partial(base_kept.kept, based=based, polished=polished, files=after.resolved),
    )
    return based


def act(context: frame.Context) -> Based:
    """Bring the tip onto origin's base when it does not hold it, set the worktree up again
    when the move brought in a changed dependency file, and record where it is and what the
    move showed of the change."""
    context, after = moved(context)
    context = base_setup.settled(context, after)
    based = recorded(context, after)
    where = str(context.worktree)
    refused = base_empty.emptied(
        context.record, context.world, based, after.ahead, where
    )
    if refused is not None:
        raise refused
    return based


def run(folder: Path, slug: str) -> Envelope:
    """`lem land base SLUG`."""
    return step.landed(folder, slug, "base", act)
