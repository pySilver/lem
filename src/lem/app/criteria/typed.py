"""`lem criteria change --typed` and `--unchanged`: the owner's No to the criteria that wait for
his yes, typed in the task's session, and a new wait of the same text when his note changes no
criterion (`criteria.cmd_typed` and `cmd_unchanged` on `main`).

His typed No is the answer to the wait that stands before the session writes a word of the new
text; an answer of the board that came first refuses it, and says which. In the same write each
criteria's ask of that wait is answered, as with `--question` (`answer_asks.with_asks`), so its
page that runs closes; then what those asks owe runs
(`docs/plans/2026-12-05-one-question-one-place.md`, task 2). After his No whose note is a
direction or a question, the same `criteria.md` waits for his yes again under a new question,
since his No refuses every yes to the one he answered.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import inbox_first
from lem.app.criteria import answer_asks, stopped, texts, where
from lem.app.decisions.writing import Change, written
from lem.kernel import clock, errors
from lem.model.criteria import change, digest, waits
from lem.model.decisions.words import spaced
from lem.model.owner.sentences import sentences
from lem.records.base import Frozen
from lem.records.questions import Answer

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.records.record import Record


def parts(message: str) -> list[str]:
    """Keep the sentences and the spaces between them as the owner typed them.
    The proof alone ignores case, spacing and end marks."""
    pieces: list[str] = []
    end = 0
    for sentence in sentences(message):
        start = message.index(sentence, end)
        pieces.extend((message[end:start], sentence))
        end = start + len(sentence)
    pieces.append(message[end:])
    return pieces


class Note(Frozen, frozen=True, kw_only=True):
    """The quote that proves his No and the messages that hold it, newest first."""

    quote: str
    messages: tuple[str, ...] = ()

    def context(self) -> str | None:
        """Keep one actual message. Each other match must repeat its sentences in
        order, possibly leaving some out. Only the proof takes a folded comparison."""
        if not self.messages:
            return None
        if len(self.messages) == 1:
            return self.messages[0]
        matches = {message: parts(message) for message in self.messages}
        full = max(matches, key=len)
        for repeat in matches.values():
            remaining = iter(matches[full])
            if not all(piece in remaining for piece in repeat):
                raise errors.Refusal(
                    "owner-word-ambiguous",
                    "the quote matches different notes from the owner on the criteria",
                    "confirm any conflict with the owner and quote a sentence unique to "
                    "the full correction. If none exists, ask the owner to restate the "
                    "whole correction in one new sentence and give it to --words",
                )
        return full


def checked(words: str | Note) -> Note:
    """The quote as the record and the withdrawal take it. Keep the context apart."""
    note = Note(quote=words) if isinstance(words, str) else words
    quote = spaced(note.quote)
    if not quote:
        raise errors.Refusal(
            "no-words",
            "--typed needs --words",
            "--words: his note, what the criteria say",
        )
    return replace(note, quote=quote)


class Answered(Frozen, frozen=True, kw_only=True):
    """The answer on record for the wait: the task, the question, whether this call wrote it,
    and the answer."""

    task: str
    question: str
    recorded: bool
    answer: Answer | None = None


class Again(Frozen, frozen=True, kw_only=True):
    """A new wait of the criteria: the task, his note, the new question, the file and the mark
    of its bytes that the page shows."""

    task: str
    words: str | None = None
    question: str
    path: str
    shown: str


def no_of(here: where.Here, note: Note, record: Record) -> Record:
    """`record` with his typed No and his note on its task; refused as
    `change.changeable` refuses it, by the size the task's `criteria.md` says."""
    size = None
    if here.sheet.is_file():
        size = texts.sheet_at(here.sheet, "the criteria").size
    refusal = change.changeable(record.task, "small" if size == "small" else None)
    if refusal is not None:
        raise refusal
    now = clock.now()
    context = None if waits.said_no(record.task) else note.context()
    task = change.typed(record.task, now, note.quote, context=context)
    return replace(record, task=task)


def answering(
    here: where.Here, note: Note, record: Record, *, bound: bool = False
) -> tuple[Change, Answered]:
    """His typed No, as the answer to the wait of `record`; `bound` when the command names no
    question, so that each criteria's ask of that wait is answered in the same write."""
    after = no_of(here, note, record).task
    question = waits.question_of(after)
    if question is None:
        raise errors.Refusal(
            "not-waiting", "the criteria wait for nothing", "read the task"
        )
    answered = Answered(
        task=here.slug,
        question=question.id,
        recorded=after is not record.task,
        answer=question.answer,
    )
    made = partial(replace, task=after)
    if bound and answered.recorded:
        given = (question.id, "typed", f"No: {note.quote}")
        return partial(answer_asks.with_asks, made, given), answered
    return made, answered


def typed(
    folder: Path, slug: str, words: str | Note, plannotator: Plannotator | None = None
) -> Answered:
    """`lem criteria change SLUG --typed --words NOTE`; with `plannotator`, his No waits for
    his earlier answer in the Inbox (`app/asks/inbox_first.py`), and what the criteria's asks
    owe (the stop of their page) runs after the write, and else stays due."""
    note = checked(words)
    here = where.acting_of(folder, slug)
    if plannotator is not None:
        inbox_first.criteria_checked(here.read().task, None, plannotator)
    with here.held():
        made = partial(answering, here, note, bound=True)
        said = written(here.workspace.state, slug, made)
    if plannotator is not None:
        on_record = "the owner's No is on record"
        answer_asks.ran(here.workspace.state, slug, plannotator, on_record)
    return said


def asking(here: where.Here, record: Record) -> tuple[Change, Again]:
    """The same criteria asked again, for the wait of `record`."""
    raw = texts.bytes_of(here.sheet, "the criteria that wait")
    stopped.unmoved(here, record, raw, here.sheet)
    said = waits.said_no(record.task)
    after = change.unchanged(record.task, clock.now(), digest.shown(raw))
    again = Again(
        task=here.slug,
        words=said.note if said else None,
        question=after.questions[-1].id,
        path=str(here.sheet),
        shown=digest.shown(raw),
    )
    return lambda current: replace(current, task=after), again


def unchanged(folder: Path, slug: str) -> Again:
    """`lem criteria change SLUG --unchanged`."""
    here = where.acting_of(folder, slug)
    with here.held():
        return written(here.workspace.state, slug, partial(asking, here))
