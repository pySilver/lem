"""A rebase of `base` that stopped: undone, looked at after the abort, and refused with what
it left; a conflict's files are kept for the builder who resolves them only once the worktree is
as it was (`land.cmd_base`, `land.rebase_left` on `main`). The undo drops the rebuilds noted on
the mark with it; a conflict whose rebuild failed says why, and where the commands' output is."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import base_facts, rebuild_run
from lem.model.landing import base_kept, base_stops, rebuild_said
from lem.ports.faults import Unanswered
from lem.ports.git_facts import Conflict, GitRefused

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.kernel.errors import Refusal
    from lem.model.landing.rebased import Paths
    from lem.model.landing.world import World
    from lem.records.landing.start import Based
    from lem.records.record import Record


def undone(context: frame.Context) -> None:
    """Abort a rebase that stopped in the worktree. An abort that fails is no fault here: what
    it left is looked at next and named, with the command that ends it."""
    git, where = context.ports.git, context.worktree
    if git.rebase_state(where) is None:
        return
    try:
        git.abort(where)
    except Unanswered:
        return


def stopped(
    context: frame.Context,
    made: Conflict | GitRefused,
    kept: Based | None,
    *,
    failed: str | None = None,
) -> Refusal:
    """Undo a rebase that stopped, and give its refusal. Once the worktree is as it was, the
    record goes back to `kept`, what it held before the mark, and a conflict's files are kept
    for the builder who resolves them; while it is not, the mark keeps the tip before.
    `failed` says why a rebuild of the conflict's built files failed."""
    record, world = context.record, context.world
    undone(context)
    aborted = base_facts.aborted(context)
    restored = not base_stops.left(world, aborted)
    if restored:
        context.write(
            record,
            partial(
                back,
                kept=kept,
                world=world,
                files=made.files if isinstance(made, Conflict) else None,
            ),
        )
    if isinstance(made, GitRefused):
        return base_stops.refused(record, world, made.said, aborted)
    return conflict_of(context, made.files, aborted, restored=restored, failed=failed)


def conflict_of(
    context: frame.Context,
    files: Paths,
    aborted: base_stops.Aborted,
    *,
    restored: bool,
    failed: str | None,
) -> Refusal:
    """The refusal of a conflict, with why its rebuild failed and the file of the commands'
    output when it did."""
    world = context.world
    skipped = (
        restored
        and world.tip is not None
        and bool(context.ports.git.left_out(context.worktree, world.base, world.tip))
    )
    refusal = base_stops.conflict(
        context.record, world, files, aborted, reapply=skipped
    )
    if failed is None:
        return refusal
    return rebuild_said.failed(refusal, failed, str(context.folder / rebuild_run.LOG))


def back(
    record: Record, kept: Based | None, world: World, files: Paths | None
) -> Record:
    """The record as it was before the mark, with a conflict's files when there are."""
    unmarked = base_kept.unmarked(record, kept)
    if files is None:
        return unmarked
    return base_kept.conflicted(unmarked, world, files)
