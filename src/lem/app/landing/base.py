"""`lem land base`: the task's branch onto origin's base, by the plain rebase when the tip does
not hold it. A stop whose files are all built files of the settings is rebuilt by their commands
and the rebase goes on (`base_rebuild.py`). A rebase that stops on other files, whose rebuild
fails or that git refuses is undone, and nothing of it is kept but the files a builder
resolves; what the rebase kept of the change is judged from git's merges
(`model/landing/base.py`). A feature takes in origin's base by a merge commit, as its sync does
(`base_merge.py`). After the move and before its record, `checks.setup` runs again in the
worktree when the move brought commits of origin's base in (`base_setup.py`); the setup that
waits goes on record before the move and leaves it only when the setup passed, so the next run
after a failed setup sets it up again."""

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


def rebased(context: frame.Context) -> tuple[frame.Context, base.After]:
    """Rebase the worktree onto origin's base by the commit the world read, git's merge of the
    tip before onto it asked first (a git too old for it is refused before the branch moves)
    and the tip before it marked on record with the review that covers it, through each stop
    whose files are all built (`base_rebuild.py`); give the context after the mark and the
    facts after the rebase, the review judged as the mark names it."""
    merged = base_after.merged_of(context, context.world.tip)
    kept = (context.record.landing or Landing()).based
    context, tip, rebuilt = base_rebuild.rebased(base_setup.mark(context), kept)
    return context, base_after.after(
        context, tip, merged, rebuilt, base_after.covered(context)
    )


def stayed(context: frame.Context) -> base.After:
    """The facts of a tip that holds origin's base already; the tip before a rebase a stop
    cut before its record, the rebuilds of that rebase and the review that covered it are
    taken from the record's mark."""
    start = base_after.recovered(context)
    marked = (context.record.landing or Landing()).based
    kept = None if start is None else marked
    after = base_after.after(
        context,
        context.world.tip or context.world.base,
        base_after.merged_of(context, start),
        covered=None if kept is None else kept.reviewed,
    )
    rebuilt = () if kept is None else kept.rebuilt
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
    when the move brought commits of the base in, and record where it is and what the move
    showed of the change."""
    context, after = moved(base_setup.due(context))
    context = base_setup.settled(context, after)
    based = recorded(context, after)
    where = str(context.worktree)
    refused = base_empty.emptied(
        context.record, context.world, based, after.ahead, where
    )
    if refused is not None:
        raise refused
    return based


def run(folder: Path, slug: str, *, server: bool = False) -> Envelope:
    """`lem land base SLUG`; `server` when the board server's process takes it."""
    return step.landed(folder, slug, "base", act, server=server)
