"""What the owner's Inbox holds of a task's rows of what waits for him (`board_model.inbox_of` on
`main`, its keys): a merge review counts as its merge, and a thing sent under its question's id
(`breaker:SLUG:1:MOMENT`) counts for the row of that question (`breaker:SLUG:1`).

The server's delivery entries hold no ask. So when none of them names a thread of the task, the
thread of the receipt of its newest ask whose questions wait in the Inbox stands in their place:
the moved ask that carried a talk's questions there while the owner was away from the Mac
(`model/asks/moved.py`), or an ask a session sent there itself, a talk's page among them
(`Ask.at_mac`)."""

from typing import TYPE_CHECKING

from lem.board.views.inbox_read import Sent
from lem.model.asks import made

if TYPE_CHECKING:
    from lem.board.views.inbox_read import Inbox
    from lem.board.views.world import World
    from lem.model.owner.looks import Row, Rows
    from lem.records.asks import Ask

IN_INBOX = "inbox"
ASK = "ask"


def sent_of(record: Inbox, slug: str, rows: Rows) -> list[Sent]:
    """What the Inbox holds of the task's rows now: a review counts as its merge, and a
    thing sent under its question's id counts for the row of that question."""
    keys = {key_of(row, slug) for row in rows}
    of_task = (one for one in record.sent if one.task == slug)
    return [one for one in of_task if named(one.key, keys)]


def key_of(row: Row, slug: str) -> str:
    """The key the Inbox holds a row's thing under: a merge review is its merge's."""
    return f"merge:{slug}" if row.kind == "review" else row.key


def named(key: str, keys: set[str]) -> bool:
    """Whether a sent thing's key is one of the rows', or a question's id under one."""
    return key in keys or key.rpartition(":")[0] in keys


def held_of(world: World, record: Inbox, slug: str, rows: Rows) -> list[Sent]:
    """What the Inbox holds of the task's rows (`sent_of`), with the question of its ask that
    the Inbox received when no delivery entry names a thread."""
    sent = sent_of(record, slug, rows)
    if any(one.thread_id for one in sent):
        return sent
    return [*sent, *received(world, slug)]


def received(world: World, slug: str) -> tuple[Sent, ...]:
    """The newest ask of task `slug` whose questions wait in the owner's Inbox, as a question
    there in the task's thread of its receipt; none when the task has no such ask."""
    asks = (
        ask
        for seen in world.tasks
        if seen.record.task.slug == slug
        for ask in seen.record.task.asks
    )
    threads = [ask.receipt.thread_id for ask in asks if ask.receipt and waits(ask)]
    return tuple(asked(slug, thread) for thread in threads[-1:])


def asked(slug: str, thread: str) -> Sent:
    """A question of task `slug` in the thread `thread` of the owner's Inbox."""
    return Sent(key=thread, task=slug, kind=ASK, asks=True, thread_id=thread)


def waits(ask: Ask) -> bool:
    """Whether a question of `ask` waits in the owner's Inbox: the Inbox took it, and it is
    still open. A moved ask's receipt that moved nothing withdrew it whole
    (`model/asks/moved_receipt.py`, `settled`), so an open one moved its questions there."""
    taken = ask.place == IN_INBOX and ask.receipt is not None
    return taken and made.waiting(ask)
