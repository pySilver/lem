"""The board server's take of the owner's pick of an answered task's choice, once Lem no longer
counts the task's session as its carrier (`Session.gone`). The server reads the thread of each of
the task's choices through its own port, builds the read `lem ask took --inbox` builds
(`inbox_thread.of_threads`), and records his answers by the same step (`took_inbox.any_step`,
`taking.wrote`). It decides nothing: the task stays answered, and no work starts.

It takes an ask that waits in his Inbox with no criteria and no version of the mockup, and only
when the step leaves no question of it waiting, so his own words that Lem cannot read stay in the
Inbox. Before the write it sends one note in the ask's thread that asks nothing: his answer, his
own words in the replies up to the one that carried it, and the way to start the work. The key
holds the ask's id and the body changes with no later reply, so a retry after a lost receipt or
a failed write gets the first note back (the Inbox refuses one key with another body).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.asks import inbox_thread, taking, took_inbox
from lem.app.tasks import again_file
from lem.app.tasks.investigated import REPORT
from lem.model.asks import made, mockup_end
from lem.ports.plannotator_inbox import Message
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import Note
    from lem.model.asks.answering import Applied, Taken
    from lem.ports.plannotator_messages import Messages
    from lem.ports.plannotator_threads import ThreadMessage
    from lem.records.asks import Ask
    from lem.records.record import Record

# The status of a task whose investigation answered it, the one status the take reads.
ANSWERED = "answered"
ENDED = "The session of {slug} ended, so nothing acts on your answer."
START = "To start the work, type `/lem new` at your Mac with `{report}` and your answer{words}."
WORDS = "Your words with it:"


def takeable(ask: Ask) -> bool:
    """Whether the take may record the owner's answer to `ask`: the Inbox took it, a question
    of it waits there, and it is neither the criteria's ask nor a version of the mockup."""
    inboxed = ask.place == "inbox" and ask.receipt is not None
    plain = ask.criteria is None and not mockup_end.is_version(ask)
    return inboxed and plain and made.waiting(ask)


def waits(record: Record) -> bool:
    """Whether the task of `record` is answered, with a choice in the owner's Inbox that the
    take may record."""
    task = record.task
    return task.status == ANSWERED and any(map(takeable, task.asks))


def took(port: Messages, state: Path, record: Record) -> bool:
    """Read the threads of the task's choices once each, and take each choice the owner
    answered whole: its note, then its write. Whether the take wrote."""
    read = threads_read(port, state, record)
    reading = took_inbox.Reading(unhandled=read.unhandled, taken_at=read.taken_at)
    take = Take(
        port=port, state=state, record=record, reading=reading, notes=read.notes
    )
    # Every choice is taken: `any` over the generator would stop at the first that wrote.
    chosen = (pair for pair in read.messages if takeable(pair[0]))
    wrote = tuple(map(take.one_ask, chosen))
    return any(wrote)


def threads_read(
    port: Messages, state: Path, record: Record
) -> inbox_thread.ThreadsRead:
    """The threads of the task's choices that the take may record, each read once, as `lem ask
    took --inbox` reads the task's threads: with no reply to the start again's questions alone
    (`again_file.questions`)."""
    ids = (
        ask.receipt.thread_id
        for ask in record.task.asks
        if takeable(ask) and ask.receipt
    )
    threads = {one: port.thread(one) for one in dict.fromkeys(ids)}
    again = again_file.questions(state, record.task.slug)
    return inbox_thread.of_threads(record, threads, again)


@dataclass(frozen=True, kw_only=True, slots=True)
class Take:
    """One take of a task's choices: the port, the state folder, the task's record as the look
    read it, the replies of the owner the take read, and his own words in them."""

    port: Messages
    state: Path
    record: Record
    reading: took_inbox.Reading
    notes: tuple[Note, ...]

    def one_ask(self, pair: tuple[Ask, ThreadMessage]) -> bool:
        """Take the owner's answers to the ask of `pair` when they leave no question of it
        waiting: the note first, then the write. Whether it wrote."""
        ask, message = pair
        _, step = took_inbox.any_step(self.reading, ask, message)
        _, done = taking.made(self.record, ask.id, step)
        if not done.recorded or made.waiting(done.ask):
            return False
        slug = self.record.task.slug
        self.port.send(note_of(slug, done, self.words_of(done)))
        taking.wrote(self.state, slug, ask.id, step)
        return True

    def words_of(self, done: Applied) -> tuple[str, ...]:
        """His own words in the replies to the ask of `done`, in their order, up to and
        including the last reply that carried an answer the take records; none of a later
        reply."""
        ask_id = done.ask.id
        replies = [one.id for one in self.reading.unhandled if ask_id in one.asks]
        kept = frozenset(replies[: reach(replies, done)])
        return tuple(note.words for note in self.notes if note.reply in kept)


def reach(replies: list[str], done: Applied) -> int:
    """How many of `replies`, in their order, reach the last one that carried an answer the
    take of `done` records."""
    carried = {one.answer.reply for one in done.recorded if one.answer}
    found = [replies.index(one) for one in carried if one in replies]
    return 1 + max(found, default=-1)


def answer_line(taken: Taken) -> str:
    """One answer the take records, as the note says it."""
    answer = taken.answer
    words = answer.words if answer else ""
    noted = f" Your note: {answer.note}" if answer and answer.note else ""
    return f'Your answer to "{taken.prompt}": {words}.{noted}'


def quoted(words: str) -> str:
    """His words as a quote, each line of them."""
    return "\n".join(f"> {line}".rstrip() for line in words.splitlines())


def start_of(slug: str, words: tuple[str, ...]) -> str:
    """The note's line that says how the owner starts the work, with the task's report."""
    report = (places.task_folder(places.STATE, slug) / REPORT).as_posix()
    return START.format(report=report, words=", and your words above" if words else "")


def note_of(slug: str, done: Applied, words: tuple[str, ...]) -> Message:
    """The one note of the take of the ask of `done` in its thread, which asks nothing."""
    ask = done.ask
    said = (WORDS, *map(quoted, words)) if words else ()
    answers = tuple(map(answer_line, done.recorded))
    ended = ENDED.format(slug=slug)
    parts = (*answers, *said, ended, start_of(slug, words))
    return Message(
        thread=ask.thread,
        body="\n\n".join(parts),
        reply_to=ask.receipt.message_id if ask.receipt else None,
        idempotency_key=f"{ask.idempotency_key}:taken",
    )
