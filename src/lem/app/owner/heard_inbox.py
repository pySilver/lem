"""A session's take of the owner's words in its task's threads, at `lem ask show` and `lem ask
took --inbox`, before it reads his answers
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3; `heard.py`)."""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_heard, inbox_words
from lem.app.owner import heard
from lem.app.tasks import release

if TYPE_CHECKING:
    from lem.app.owner.busy_heard import Machine
    from lem.app.tasks.alone_reach import Reach


def from_inbox(reach: Reach, machine: Machine, slug: str) -> heard.Taken:
    """Take the owner's words in the task's threads: none when the Inbox does not run, as
    nothing of his can be read there."""
    inbox = reach.inbox
    if not inbox.status().running:
        return ()
    state = reach.here.where.state
    record = release.checked(state, slug)
    threads = inbox_words.threads_of(state, record, inbox).values()
    return heard.taken(reach, machine, slug, inbox_heard.heard_in(record, threads))
