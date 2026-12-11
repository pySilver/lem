"""Where the board's address of a task's thread in the owner's Inbox goes (`board/thread.py`): the
thread at the address the viewer reaches, found by the task alone in the server's record of the
Inbox (any message of the task with a thread, whether a row of the task waits or not), else in
the receipt of its ask whose questions wait there (the moved ask of a talk, `panel/inbox_sent.py`),
or why there is none: the message is on its way while a wait of the owner's is on the task,
nothing of the task waits for him once none is (the server withdrew the last question, which
drops its entry), or the Inbox has no address the viewer reaches, in the words of the task's page
(`panel/inbox.py`).

A read that a joined board relays gets the thread as a page's button, never as a redirect: the
relay keeps a `Location` only on its own origin (`addons/peers/requests.py:location`), and the
thread's tailnet address is off it."""

from typing import TYPE_CHECKING, NamedTuple

from lem.board.views import owed
from lem.board.views.panel import inbox, inbox_sent, inbox_words

if TYPE_CHECKING:
    from lem.board.views.inbox_read import Inbox
    from lem.board.views.world import World

ON_ITS_WAY = "The message is on its way"
NOTHING = "Nothing waits for the owner"
CLOSED = "The Inbox does not open from here"
UNREACHED = "The Inbox has no address this page can open."
RELAYED = "The thread opens in the Inbox"


class Why(NamedTuple):
    """Why the address does not go to the thread now: the page's title, what it says, and the
    thread's address when the page shows it as a button."""

    title: str
    said: str
    thread: str | None = None


def linked(world: World, slug: str) -> str | Why:
    """The address of the thread of task `slug` that this page's viewer reaches, or why
    there is none; for a read a joined board relays, the page that shows the thread's
    address as its button."""
    record = world.inbox
    found = thread_of(world, slug)
    if record is None or found is None:
        return unsent(world, slug)
    here = world.viewer.local and not world.viewer.relayed
    origin = record.url if here else record.tailnet_url
    link = None
    if record.running and origin:
        link = inbox.thread_link(origin, found)
    if link is None:
        return Why(CLOSED, closed_why(record, here=here))
    if world.viewer.relayed:
        return Why(RELAYED, relayed_said(slug), link)
    return link


def relayed_said(slug: str) -> str:
    """What the page of a relayed read says: the board that relays it opens no address of
    another site, so the owner opens the thread with the button."""
    return (
        f"A joined board shows this page, and it opens no address of another site. Open "
        f"the thread of {slug} in the owner’s Inbox at its tailnet address."
    )


def closed_why(record: Inbox, *, here: bool) -> str:
    """Why the viewer reaches no address of the Inbox: in the words of the task's page, else
    that it has no tailnet address (through the door) or none this page can open."""
    closed = inbox.closed(record, there=True)
    if closed is not None and closed.why:
        return closed.why
    return UNREACHED if here else inbox_words.NO_ADDRESS


def thread_of(world: World, slug: str) -> str | None:
    """The thread of any message of task `slug` that the Inbox received, by the server's
    record, else by the receipt of the task's ask whose questions wait there, or None."""
    record = world.inbox
    sent = () if record is None else record.sent
    held = [one for one in sent if one.task == slug]
    held.extend(inbox_sent.received(world, slug))
    return next((one.thread_id for one in held if one.thread_id), None)


def unsent(world: World, slug: str) -> Why:
    """Why with no thread yet: the message is on its way while a wait of the owner's is on
    the task, else nothing of it waits for him now."""
    if owed.of_task(world, slug):
        return Why(
            ON_ITS_WAY,
            f"The board’s server sends the question of {slug} to the owner’s Inbox at its "
            "next look. Reload this page in a moment.",
        )
    return Why(
        NOTHING,
        f"Nothing of {slug} waits for the owner now: no question of it is in the Inbox.",
    )
