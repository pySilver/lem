"""The board server's cleanup of a landed task (`board/duties/clean.py`): which tasks it takes,
and the same step as `lem land clean` (`clean.act`), under the same step lock and task lock,
with the record saying that the server took it.

The server takes a landed task with no hold, no tracker ticket, and that is no feature and no
part of one, while its record says the cleanup is due, with or without its worktree: the step
finds done what git no longer holds. A refusal that needs a person or the network goes on the
record (`Landing.unclean`, written again only when its code or its reason changes), where "Waits
for you" shows it, and the server tries again after its retry's wait; a cleanup that runs to its
end clears it.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import changes, clean, merge_step
from lem.app.tasks import parts, where
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import phases
from lem.records.landing.merge import Unclean
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.record import Record

# The refusals of the server's cleanup that wait for a person or the network: a worktree with
# changes of its own, or in use, a branch the forge did not merge, a protected branch, and a
# deletion that git or the forge did not make. Any other (the step lock of the session's own
# cleanup, a step that is not due any more, a git or forge fault) is only tried again.
KEPT = frozenset(("dirty", "in-use", "unmerged", "protected", "not-deleted"))


def takes(state: Path, record: Record) -> bool:
    """Whether the server takes the task's cleanup, done or due: a landed task with no hold,
    no ticket, and no feature or part of one."""
    task = record.task
    if task.status != "landed" or task.hold is not None or record.landing is None:
        return False
    if task.ticket is not None or task.part_of:
        return False
    return not parts.named(state, task)


def due(state: Path, record: Record) -> bool:
    """Whether the server takes the task's cleanup and the record says it is due."""
    settled = phases.settled(record)
    return settled is not None and settled.step == "clean" and takes(state, record)


def run(folder: Path, slug: str) -> Envelope:
    """Clean the task `slug` up as `lem land clean` does, for the server."""
    try:
        return merge_step.landed(folder, slug, "clean", partial(clean.act, by="server"))
    except Refusal as refusal:
        if refusal.code in KEPT:
            kept(folder, slug, refusal)
        raise


def kept(folder: Path, slug: str, refusal: Refusal) -> None:
    """Put the refusal of the server's cleanup on the task's record, unless it is there
    already with the same code and reason."""
    workspace = places.workspace(folder)
    record = tasks.read(workspace.state, slug)
    if same(record, refusal):
        return
    unclean = unclean_of(where.worktree(workspace, slug), slug, refusal)
    change = partial(changes.landing, unclean=unclean)
    tasks.update(workspace.state, slug, change, record.revision)


def same(record: Record, refusal: Refusal) -> bool:
    """Whether the record holds the refusal already, with its code and its reason."""
    before = record.landing.unclean if record.landing else None
    return (
        before is not None and before.code == refusal.code and before.why == refusal.why
    )


def unclean_of(path: Path, slug: str, refusal: Refusal) -> Unclean:
    """The refusal as the record keeps it: why, and the way on, with the worktree's path,
    that Lem tries again by itself, and the command that runs it now."""
    fix = (
        f"{refusal.fix}. The worktree is {path}. Lem tries the cleanup again by itself in a "
        f"few minutes; lem land clean {slug} runs it now."
    )
    now = clock.now()
    return Unclean(code=refusal.code, why=refusal.why, fix=fix, at=now)
