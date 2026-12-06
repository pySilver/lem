"""A handoff's close waits for the next session of its task (`closing.py`).

A session that hands its task over closes only once a session of the task opened after it, or
while the task waits in the queue, where the board's server opens the next one at its turn. A
close started beside a `lem session next` that refused would leave the task with nobody on it:
go-alone-and-the-count-of-waits, 2026-12-05, sat `ready` with no session for 40 minutes. "After"
is the order of the lines in `session-acts.jsonl`, not their time: a moment has whole seconds,
and the next open may come in the second the close started.
"""

from typing import TYPE_CHECKING

from lem.app.sessions.acts import Act, Open
from lem.kernel.errors import Refusal
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.sessions.here import Here


def checked(here: Here, slug: str, acts: tuple[Act, ...], session: str) -> None:
    """Refuse the handoff's close of `session` while no session of the task `slug` opened after
    it and the task does not wait in the queue."""
    if handed_on(acts, session):
        return
    if tasks.read(here.where.state, slug).task.status == "queued":
        return
    raise Refusal(
        "no-next-session",
        f"no session of {slug} opened after {session}: nobody takes {slug} on, so "
        f"{session} stays open",
        f"do what the refusal of `lem session next {slug}` said first and run it again; "
        "once it printed ok, run the close it prints",
    )


def handed_on(acts: tuple[Act, ...], session: str) -> bool:
    """Whether another session of the task opened after the first open of `session`, which
    Lem opened for the task; ids in no regard to case, as agterm prints them."""
    opens = [act.session.upper() for act in acts if isinstance(act, Open)]
    mine = session.upper()
    after = opens[opens.index(mine) + 1 :]
    return any(one != mine for one in after)
