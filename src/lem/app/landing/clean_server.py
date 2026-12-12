"""The board server's cleanup of a landed task (`board/duties/clean.py`; which tasks it takes is
`clean_taken.py`): the worktree's own refusals first, from this machine's git alone
(`clean_local.py`), then the same step as `lem land clean` (`clean.act`), under the same step
lock and task lock, with the record saying that the server took it; the step finds done what git
no longer holds.

A refusal that needs a person or the network goes on the record (`Landing.unclean`, written again
only when its code or its reason changes), where "Waits for you" shows it, and the server tries
again after its retry's wait; a cleanup that runs to its end clears it.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import changes, clean, clean_local, merge_step
from lem.app.tasks import where
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.records.landing.merge import Unclean
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.record import Record

# The refusals of the server's cleanup that wait for a person or the network: a worktree with
# changes of its own, in use, or that git still registers elsewhere, a branch the forge did not
# merge, a protected branch, and a
# deletion that git or the forge did not make; and a probe of the task that a process holds or
# git did not remove (`app/tasks/probes_gone.py`), which waits for a person like a worktree in
# use: on the record, "Waits for you" shows it with its processes and its fix at once, where a
# retry alone would reach only the server's log. Any other (the step lock of the session's own
# cleanup, a step that is not due any more, a git or forge fault) is only tried again.
KEPT = frozenset(
    ("dirty", "in-use", "registered", "unmerged", "protected", "not-deleted", "probe")
)


def run(folder: Path, slug: str) -> Envelope:
    """Clean the task `slug` up as `lem land clean` does, for the server; a refusal of the
    worktree itself first, from this machine's git alone, so that one that stays costs no
    fetch."""
    try:
        return taken(folder, slug)
    except Refusal as refusal:
        if refusal.code in KEPT:
            kept(folder, slug, refusal)
        raise


def taken(folder: Path, slug: str) -> Envelope:
    """The worktree's own refusal, read locally, else the step of `lem land clean`."""
    clean_local.held(folder, slug)
    return merge_step.landed(folder, slug, "clean", partial(clean.act, by="server"))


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
