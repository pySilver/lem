"""The owner's answer to the criteria's ask as the criteria's rule takes it: the option he picked,
his notes, and whether he pressed Approve, from the page or from the Inbox.

On the page, his notes are those on the text and the note on his pick; a feedback Lem cannot
read as answers is one note, whole, for the session's read, but a feedback of only the lines
Plannotator writes for itself is none, so his Approve with no pick and no note is his yes. In
the Inbox, his pick is the Inbox's record of the ask's question (`MESSAGE/KEY`), and his notes
are the note on it and his own words in each reply of his after the ask's message that no
`took` handled, in their order: a note on the attached copy of the criteria comes back in such
a reply.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import inbox_read, inbox_thread
from lem.app.asks.replies import NO_AGAIN, Again, of_thread
from lem.app.asks.took_out import Note, notes_of, words_of
from lem.model.asks import feedback, page_end, page_read, unread
from lem.ports.plannotator_pages import Approved, Dismissed
from lem.records.ask_steps import PageAnswer
from lem.records.questions import OtherNotes

if TYPE_CHECKING:
    from lem.app.asks.replies import Reply
    from lem.app.asks.took_out import PageEnd
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.asks import Ask
    from lem.records.task import Task

# The option he picked, his notes, and whether he pressed Approve.
type Read = tuple[str | None, tuple[Note, ...], bool]
type Said = tuple[str | None, tuple[str, ...]]
type Noted = tuple[str | None, tuple[Note, ...]]


def said_on(read: page_read.PageRead) -> Said:
    """His pick on the page and his notes, the note on his pick last."""
    pick = read.picks[0] if read.picks else None
    if pick is None:
        return None, read.notes
    return pick.picked[0], (*read.notes, pick.note or "")


def of_page(ask: Ask, asked: PageEnd) -> Read:
    """His pick, his notes, and whether he pressed Approve, on the criteria's page; nothing of
    a page he closed."""
    end = asked.end
    if isinstance(end, Dismissed):
        return None, (), False
    text = feedback.said(end.feedback)
    read = page_read.read_page(text, page_end.keys_of(ask, asked.page), ask)
    if not text or read.faults:
        return None, notes_of((text,), page=asked.page), isinstance(end, Approved)
    pick, words = said_on(read)
    return pick, notes_of(words, page=asked.page), isinstance(end, Approved)


def kept_of(read: Read) -> PageAnswer:
    """His answer on the criteria's page as the page's record keeps it (`Page.said`): his pick,
    the words of his notes, and whether he pressed Approve."""
    pick, notes, approved = read
    return PageAnswer(pick=pick, notes=words_of(notes), approved=approved)


def answer_of(ask: Ask, message: ThreadMessage) -> Noted:
    """His pick of the ask's question in the Inbox, and the note on it; an answer Lem cannot
    read is a note for the session's read."""
    found = inbox_read.sent(message, ask.questions[0])
    if found is None or found.answer is None:
        return None, ()
    said = inbox_read.said_of(found.answer)
    fault = unread.fault_of(ask.questions[0], said)
    notes = notes_of((fault, said.note), reply=found.sent_reply_id)
    return (None if fault or not said.picks else said.picks[0]), notes


def reply_notes(ask: Ask, replies: tuple[Reply, ...]) -> tuple[Note, ...]:
    """His words in the replies to this ask, one note per message."""
    mine = (reply for reply in replies if ask.id in reply.asks)
    return tuple(note for reply in mine for note in inbox_thread.reply_notes(reply))


def of_inbox(ask: Ask, message: ThreadMessage, replies: tuple[Reply, ...]) -> Read:
    """His pick and his notes in the Inbox, with his own words in each reply after the ask's
    message that no `took` handled."""
    pick, noted = answer_of(ask, message)
    return pick, (*noted, *reply_notes(ask, replies)), False


def on_question(
    message: str, replies: tuple[Reply, ...], proof: str
) -> tuple[Reply, ...]:
    """Keep free notes and replies on this question or its replies. A reply
    addressed to an older message can arrive after this question."""
    targets = {None, message, proof}
    kept = []
    for reply in replies:
        if reply.id == proof or reply.reply_to in targets:
            kept.append(reply)
            targets.add(reply.id)
    return tuple(kept)


def around(
    task: Task, ask: Ask, thread: Thread, proof: str, again: Again = NO_AGAIN
) -> OtherNotes | None:
    """The notes for the rewrite, apart from the reply that proved his No and his replies to the
    questions of the start again alone (`again`). A sibling's answer can mark every reply
    handled on a moved ask while the criteria still wait. Read those replies again for the
    criteria alone."""
    receipt = ask.receipt
    if receipt is None:
        return None
    if ask.moved_from and len(ask.questions) > 1:
        ask = replace(ask, handled=())
    replies = on_question(
        receipt.message_id, of_thread(thread, (ask,), task.heard, again), proof
    )
    ids = [reply.id for reply in replies]
    if proof not in ids:
        return None
    index = ids.index(proof)
    return OtherNotes(
        before=words_of(reply_notes(ask, replies[:index])),
        after=words_of(reply_notes(ask, replies[index + 1 :])),
    )
