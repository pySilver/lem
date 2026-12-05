"""The owner's words in a task's threads: a reply of his whose whole text is one of his five words
(`model/owner/words.py`) and that no take of a word took yet (`Task.heard`) is heard, with the
moment the Inbox took it (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3).
Such a reply is his word, and never a reply to an ask (`replies.py`)."""

from typing import TYPE_CHECKING

from lem.model.owner import words
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.record import Record

PERSON = "person"


class Heard(Frozen, frozen=True, kw_only=True):
    """One word of the owner's in a reply: the reply, its thread, the word, and the moment the
    Inbox took it."""

    reply: str
    thread: str
    word: words.Spoken
    at: Moment


class WordTaken(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What a take of one word did: the reply, the word, the line for the owner (or why the
    word waits for the next take), and whether the reply is taken for good."""

    reply: str
    word: words.Spoken
    said: str
    took: bool


def answering(message: ThreadMessage) -> bool:
    """Whether `message` is the owner's and no word of his: a reply that may answer an ask."""
    return message.author.kind == PERSON and words.word_of(message.body) is None


def heard_of(record: Record, thread: Thread) -> list[Heard]:
    """Each word of the owner's in `thread` that no take took."""
    found: list[Heard] = []
    for message in thread.messages:
        if message.author.kind != PERSON or message.id in record.task.heard:
            continue
        word = words.word_of(message.body)
        if word is not None:
            at = message.created_at
            found.append(
                Heard(reply=message.id, thread=thread.thread_id, word=word, at=at)
            )
    return found


def heard_in(record: Record, threads: Iterable[Thread]) -> tuple[Heard, ...]:
    """Each word of the owner's in the task's `threads` that no take took, by the moment the
    Inbox took it."""
    found = [one for thread in threads for one in heard_of(record, thread)]
    return tuple(sorted(found, key=lambda one: one.at))
