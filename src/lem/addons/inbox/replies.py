"""His reply in the Inbox to a question whose session no longer runs the task.

Plannotator brings a reply into the session the question went as. When that session no longer
runs the task, the look reads the question's thread before it replaces or drops the question,
and wakes the live session once with `lem: SLUG inbox`, which reads the thread itself. The wake
names the session it went to (`Entry.woke_to`): when that session stops before it acts, the next
live session is woken once more, also after the question was replaced (`Delivery.carried`).
Such a reply counts as his message for a pick by time: the wake touches `heard`, as the prompt
hook does for a reply that a live session takes (`hooks/heard.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox.effects import attempt, due
from lem.app.sessions.waking import wake as wake_task
from lem.hooks import heard

if TYPE_CHECKING:
    from lem.addons.inbox.delivery import Delivery
    from lem.addons.inbox.messages import Message, Read
    from lem.addons.inbox.records import Entry
    from lem.app.sessions.here import Here
    from lem.records.base import Moment

type ReplyIds = tuple[str, ...]


def replies(delivery: Delivery, live: dict[str, str]) -> None:
    """Read the thread of each question whose session no longer runs the task while another
    one does, and wake that one for his replies."""
    for entry in delivery.saved.entries:
        current = live.get(entry.wait.task)
        if current and gone(entry, current) and due(delivery):
            attempt(delivery.problem, partial(reply, delivery, current), entry)


def gone(entry: Entry, current: str) -> bool:
    """Whether a sent question asked as a session other than the live one."""
    asked = entry.wait.session
    return entry.sent is not None and asked is not None and asked != current


def reply(delivery: Delivery, current: str, entry: Entry) -> None:
    """Wake `current` for his replies it has not heard: each one after the question, and the
    ones a session that stopped heard before it."""
    if entry.sent is None:
        return
    message = entry.sent.message_id
    fresh = replies_after(delivery.service.read(message), message, entry.woke)
    heard = () if entry.woke_to == current else entry.woke
    if (fresh or heard) and delivery.wake(entry.wait.task):
        woke = msgspec.structs.replace(
            entry, woke=(*entry.woke, *fresh), woke_to=current
        )
        delivery.update(entry, woke)


def replies_after(found: Read, message: str, woke: ReplyIds) -> ReplyIds:
    """Read only the owner's messages after the question that was sent."""
    messages = found.thread.messages
    ids = tuple(entry.id for entry in messages)
    if message not in ids:
        return ()
    begin = ids.index(message) + 1
    following = messages[begin:]
    return tuple(entry.id for entry in following if is_new(entry, woke))


def is_new(entry: Message, woke: ReplyIds) -> bool:
    """One owner reply the workspace did not send to the new session yet."""
    return entry.author.kind == "person" and entry.id not in woke


def wake(called: Here, now: Moment, slug: str) -> bool:
    """Tell a live session to read its Inbox for his replies, and note them as his message in
    Lem's home folder, which the server's binding always names."""
    if called.home is not None:
        heard.touch(str(called.home))
    return wake_task(called, slug, "inbox", None, now).woke
