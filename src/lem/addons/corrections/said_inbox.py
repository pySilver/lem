"""The owner's replies in the Inbox threads of the repository's project since a moment, for `lem
corrections said`: every thread of the project, of any session, not only those of Lem's asks,
through the calls Lem already makes (`plannotator_messages.Threads`).

The list gives the threads newest activity first, at most `MOST_ROWS`, and takes no `before`
(`plannotator inbox --help`, `read_thread`, read 2026-12-07); each thread whose owner's last
message is in the window is read whole, and each message of his in the window is one entry:
its body, which holds his answers to the question blocks it sent. When the list is full and its
oldest thread still has activity in the window, older threads may hold replies the list did not
reach, and one line of `problems` says so, so that the miss is never silent. A thread on
another computer the Inbox is linked to cannot be read from here, which a line says too. The
list names no caller (`adapters/plannotator_inbox.py:callerless`), so it holds the project's
threads alone; a row marked `tagged_you` all the same came from a call that named a caller, and
may be a thread of another project that the owner tagged that caller in, so it is not read and
a line says so.
"""

from typing import TYPE_CHECKING

from lem.app.asks.replies import PERSON
from lem.ports.plannotator_list import MOST_ROWS
from lem.ports.said import Heard, Said, answer_text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_messages import Threads
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.base import Moment


def inbox_heard(threads: Threads, since: Moment | None) -> Heard:
    """His replies in the project's threads since `since` (all with None)."""
    rows = threads.listed(MOST_ROWS)
    spoken = [row for row in rows if in_window(row.last_person_at, since)]
    read = [row for row in spoken if not row.machine and not row.tagged_you]
    entries = (
        said
        for row in read
        for said in replies(threads.thread(row.thread_id), row, since)
    )
    far = sum(1 for row in spoken if row.machine and not row.tagged_you)
    return Heard(
        entries=tuple(entries),
        problems=(*problems_of(rows, far, since), *tagged_lines(spoken)),
    )


def tagged_lines(spoken: list[ThreadRow]) -> tuple[str, ...]:
    """A line for the threads of `spoken`, those with his words in the window, that the list
    marked as the caller's tag, though it names no caller."""
    tagged = sum(1 for row in spoken if row.tagged_you)
    if not tagged:
        return ()
    line = (
        f"inbox: {tagged} threads with words of the owner in the window came marked as a tag "
        "of the caller, though the list names none, so their project is not known and they "
        "were not read: Plannotator names the caller by a variable Lem does not clear"
    )
    return (line,)


def in_window(moment: Moment | None, since: Moment | None) -> bool:
    """Whether `moment` is a moment at `since` or after it."""
    return moment is not None and (since is None or moment >= since)


def replies(thread: Thread, row: ThreadRow, since: Moment | None) -> Iterator[Said]:
    """Each message of his in `thread` in the window, with the answers it sent."""
    name = row.thread_name or row.thread_id
    for message in thread.messages:
        if message.author.kind == PERSON and in_window(message.created_at, since):
            yield Said(
                channel="inbox",
                at=message.created_at,
                text=message.body.strip()
                or answer_text(None, (), *answers(thread, message)),
                thread=name,
            )


def answers(thread: Thread, reply: ThreadMessage) -> Iterator[str]:
    """The text of each answer to a question block that his message `reply` sent, for a
    reply with no body: Plannotator writes his answers into the body of the reply that sends
    them ("Answer: ...", read in the owner's Inbox on 2026-12-07)."""
    for message in thread.messages:
        for question in message.questions:
            answer = question.answer
            if answer is None or question.sent_reply_id != reply.id:
                continue
            own = (answer.other, answer.text, answer.note)
            yield answer_text(question.prompt, answer.selected, *own)


def problems_of(
    rows: tuple[ThreadRow, ...], far: int, since: Moment | None
) -> tuple[str, ...]:
    """A line for a full list whose oldest thread is in the window, and one for the threads
    with his words on another computer."""
    found: list[str] = []
    if full(rows, since):
        window = f"since {since.isoformat()}" if since else "with no --since"
        found.append(
            f"inbox: the list gave {len(rows)} threads, the most the Inbox gives, and the "
            f"oldest of them still has activity {window}: older threads may hold replies of "
            "the owner that this read did not reach"
        )
    if far:
        found.append(
            f"inbox: {far} threads with words of the owner in the window are on another "
            "computer the Inbox is linked to, and cannot be read from here"
        )
    return tuple(found)


def full(rows: tuple[ThreadRow, ...], since: Moment | None) -> bool:
    """Whether the list gave the most rows the Inbox gives, and its oldest row still has
    activity in the window."""
    if len(rows) < MOST_ROWS:
        return False
    return since is None or in_window(rows[-1].last_at, since)
