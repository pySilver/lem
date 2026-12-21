"""His reply in the Inbox to a question whose session no longer runs the task.

Plannotator brings a reply into the session the question went as. When that session no longer
runs the task, or a review stop question went with no session, the look reads the thread
and wakes the live session once with `lem: SLUG inbox`, which reads the thread itself. The live
session is the task's own (`live.session_of`), never a reviewer that ran under the task. The
server keeps each session it woke for the replies it gave (`Entry.woke_sessions`, beside
`woke_to`): when that session stops before it acts, the next live session is woken once more,
also after the question was replaced (`Delivery.carried`), and a session already woken for them
is never woken again, also after a clear to another session and a resume back. A new reply
starts the set again with the session it wakes, since no other session heard it. His reply that
answers the questions of a start again alone wakes nobody here: its own wake carries it
(`again_wakes.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox.effects import attempt, due
from lem.app.asks.replies import NO_AGAIN, picks_on
from lem.app.sessions.waking import wake as wake_task
from lem.app.tasks import again_file

if TYPE_CHECKING:
    from lem.addons.inbox.delivery import Delivery
    from lem.addons.inbox.messages import Message, Read
    from lem.addons.inbox.records import Entry
    from lem.app.asks.replies import Again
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
    """Whether a sent question needs the live session to read its replies."""
    asked = entry.wait.session
    question = asked is not None or entry.wait.stop_round is not None
    return entry.sent is not None and question and asked != current


def reply(delivery: Delivery, current: str, entry: Entry) -> None:
    """Wake `current` for his replies it has not heard: each one after the question, and the
    ones another session heard before it, unless a wake reached `current` for them already."""
    if entry.sent is None:
        return
    message = entry.sent.message_id
    again = again_file.questions(delivery.state, entry.wait.task)
    fresh = replies_after(delivery.service.read(message), message, entry.woke, again)
    if fresh:
        sessions: tuple[str, ...] = (current,)
    elif entry.woke and current not in reached(entry):
        sessions = (*reached(entry), current)
    else:
        return
    if delivery.wake(entry.wait.task):
        woke = msgspec.structs.replace(
            entry, woke=(*entry.woke, *fresh), woke_to=current, woke_sessions=sessions
        )
        delivery.update(entry, woke)


def reached(entry: Entry) -> tuple[str, ...]:
    """Each session a wake reached for the replies of `entry`: its `woke_sessions`, and its
    `woke_to`, the one key an entry that the release before wrote again still holds."""
    named = (*entry.woke_sessions, entry.woke_to)
    return tuple(dict.fromkeys(one for one in named if one is not None))


def replies_after(
    found: Read, message: str, woke: ReplyIds, again: Again = NO_AGAIN
) -> ReplyIds:
    """Read only the owner's messages after the question that was sent, but his replies to the
    questions of the start again alone (`again`, their messages), whose own wake carries them."""
    messages = found.thread.messages
    ids = tuple(entry.id for entry in messages)
    if message not in ids:
        return ()
    skipped = picks_on(messages, again)
    following = messages[ids.index(message) + 1 :]
    return tuple(
        entry.id
        for entry in following
        if is_new(entry, woke) and entry.id not in skipped
    )


def is_new(entry: Message, woke: ReplyIds) -> bool:
    """One owner reply the workspace did not send to the new session yet."""
    return entry.author.kind == "person" and entry.id not in woke


def wake(called: Here, now: Moment, slug: str) -> bool:
    """Tell a live session to read its Inbox for his replies."""
    return wake_task(called, slug, "inbox", None, now).woke
