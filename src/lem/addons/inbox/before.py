"""The steps of a look of the Inbox that run before the look and whatever waits, each with a
fault of its own: the weekly digest when it is due (`digest.py`), the owner's notes on the told
files (`notes.py`), and his words in the tasks' threads (`words.py`), which run also when nothing
waits (decision 8 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`)."""

from typing import TYPE_CHECKING

from lem.addons.inbox import digest, notes, words

if TYPE_CHECKING:
    import httpx

    from lem.addons.inbox.week import Local
    from lem.records.base import Moment
    from lem.store.places import Workspace


def steps(
    workspace: Workspace,
    now: Moment,
    local: Local,
    transport: httpx.BaseTransport | None = None,
) -> tuple[str | None, ...]:
    """Run each step in its order: the line of each step's fault, None for one with none."""
    return (
        digest.step(workspace, local, transport),
        notes.step(workspace, local.at.date(), transport),
        words.step(workspace, now, transport),
    )
