"""The steps of a look of the Inbox that run before the look and whatever waits, each with a
fault of its own: the weekly digest when it is due (`digest.py`), the owner's notes on the told
files (`notes.py`), and his picks on the questions of the repository's review (`picks.py`)."""

from typing import TYPE_CHECKING

from lem.addons.inbox import digest, notes, picks

if TYPE_CHECKING:
    import httpx

    from lem.addons.inbox.week import Local
    from lem.store.places import Workspace


def steps(
    workspace: Workspace,
    local: Local,
    transport: httpx.BaseTransport | None = None,
) -> tuple[str | None, ...]:
    """Run each step in its order: the line of each step's fault, None for one with none."""
    return (
        digest.step(workspace, local, transport),
        notes.step(workspace, local.at.date(), transport),
        picks.step(workspace, local.at.date(), transport),
    )
