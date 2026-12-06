"""The steps of a look of the Inbox that run before the look and whatever waits, each with a
fault of its own: the weekly digest when it is due (`digest.py`) and the owner's notes on the told
files (`notes.py`). His words in the tasks' threads (`words.py`) run before these, once for every
workspace of the machine (`schedule.py`)."""

from typing import TYPE_CHECKING

from lem.addons.inbox import digest, notes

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
    )
