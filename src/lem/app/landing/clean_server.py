"""The board server's cleanup of a landed task (`board/duties/clean.py`): the same step as `lem
land clean` (`clean.act`), under the same step lock and task lock, with the record saying that
the server took it. A refusal that the owner or the session must answer goes on the record
(`Landing.unclean`), where "Waits for you" shows it, and the server does not try it again; a
cleanup that runs to its end answers it."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import changes, clean, merge_step
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.records.landing.merge import Unclean
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope

# The refusals of the server's cleanup that wait for the owner or the session: a worktree with
# changes of its own, a branch the forge did not merge, a protected branch, and a deletion that
# git or the forge did not make. Any other (the step lock of the session's own cleanup, a step
# that is not due any more, a git or forge fault) is tried again.
KEPT = frozenset(("dirty", "unmerged", "protected", "not-deleted"))


def run(folder: Path, slug: str) -> Envelope:
    """Clean the task `slug` up as `lem land clean` does, for the server."""
    try:
        return merge_step.landed(folder, slug, "clean", partial(clean.act, by="server"))
    except Refusal as refusal:
        if refusal.code in KEPT:
            kept(folder, slug, refusal)
        raise


def kept(folder: Path, slug: str, refusal: Refusal) -> None:
    """Put the refusal of the server's cleanup on the task's record."""
    state = places.workspace(folder).state
    record = tasks.read(state, slug)
    unclean = Unclean(
        code=refusal.code, why=refusal.why, fix=refusal.fix, at=clock.now()
    )
    change = partial(changes.landing, unclean=unclean)
    tasks.update(state, slug, change, record.revision)
