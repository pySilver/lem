"""The `Notes` port on Plannotator: the owner's notes on a repository's documents, his reply on a
page of Plannotator's, one of the four things Lem takes from it (`docs/rulings/rulings.md`).

Plannotator has no command that lists them (`plannotator --help`, read 2026-12-07); it keeps each
page's end as one line of `feedback/PROJECT/index.jsonl` in the folder `plannotator data-dir`
prints: `ts`, `target` (the `documents` of a bundle by their `path`, or the `filePath` of one
document) and `annotations`, each with its `type`, his words (`text`), the document's words it
marks (`originalText`) and, in a bundle, its `documentPath` (the owner's folder of Plannotator
0.29, read 2026-12-07). Every project's index is read, and a note counts only when its document
is in the repository, so the name Plannotator gives a project does not matter.

A note keeps its kind and the document's words as `quote`, and its `text` holds only his words:
a `DELETION` has none, and its quote is the text he would remove. An answer on Lem's own question
page (a note with a `questionAnswer` on a page in a task's folder) that the page takes, a pick or
his words for a question in words, is the task's record's, which holds it, and is left out here,
but for the note on his answer to the criteria's question (`criteria_text.question_of`): the
criteria's wait keeps no note of its page (`said_pages.of_wait`), so that note is listed here,
with only his note as its words. A note with no pick, and his words with no pick on a choice
question, the page takes into no record (`model/asks/page_read.py`), so each is listed here with
his words and his note: one of the owner's notes on 2026-12-07 has `"selected": []` and a note.
A note of a page on an agent's message names no document, and reaches the session pasted into a
message the owner types.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Self

import msgspec

from lem.adapters.plannotator_run import PROGRAM, PlannotatorRun, last_words
from lem.adapters.said_reach import Window, Within
from lem.model.asks.criteria_text import question_of
from lem.ports.faults import Unanswered
from lem.ports.said import Heard, Said
from lem.store.places import STATE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.records.base import Moment

# Where Lem's own question pages are, in the main checkout.
TASKS = (STATE / "tasks").as_posix()
ASKS = f"{TASKS}/"
# The kind of a question in words, as a note's answer names it.
TEXT = "text"


class Answered(msgspec.Struct, frozen=True, kw_only=True):
    """The answer to a question that a note carries on a question page: the question's words,
    its kind (`single`, `multi`, `text`), the labels he picked, his words in the answer's box,
    and his note on his answer."""

    prompt: str | None = None
    kind: str | None = None
    selected: tuple[str, ...] = ()
    words: str | None = msgspec.field(default=None, name="text")
    note: str | None = None

    def taken(self) -> bool:
        """Whether Lem's page takes an answer from it into the task's record: a pick, or his
        words for a question in words (`model/asks/page_read.py`); a note with no pick, or his
        words with no pick on a choice question, it takes into none."""
        worded = self.kind == TEXT and bool(self.words)
        return bool(self.selected) or worded

    def untaken(self) -> str | None:
        """His words and his note on an answer that Lem's page takes into no record, each on
        its line; None when he wrote neither."""
        return "\n".join(filter(None, (self.words, self.note))) or None


class Mark(msgspec.Struct, frozen=True, kw_only=True):
    """One note: its kind, his words, the words it marks, its document, and the answer to a
    question it carries on a question page."""

    kind: str = msgspec.field(default="", name="type")
    text: str | None = None
    quote: str | None = msgspec.field(default=None, name="originalText")
    document: str | None = msgspec.field(default=None, name="documentPath")
    answered: Answered | None = msgspec.field(default=None, name="questionAnswer")

    def words_on(self, named: str) -> str | None:
        """His words in the note on the document `named`, empty for a note with none; on Lem's
        own page, None for an answer the task's record holds, but his note on his answer to the
        criteria's question, and his words on an answer the page takes into no record."""
        answered = self.answered
        if answered is None or not named.startswith(ASKS):
            return self.text or ""
        if not answered.taken():
            return answered.untaken()
        slug = named.removeprefix(ASKS).split("/", 1)[0]
        criteria = answered.prompt == question_of(slug)
        return answered.note if criteria and answered.note else None


class Document(msgspec.Struct, frozen=True, kw_only=True):
    """A document of a bundle."""

    path: str


class Target(msgspec.Struct, frozen=True, kw_only=True):
    """What a page showed: a bundle's documents, or one document."""

    documents: tuple[Document, ...] = ()
    path: str | None = msgspec.field(default=None, name="filePath")

    def single(self) -> str | None:
        """The one document of the page, when it showed one."""
        if self.path:
            return self.path
        return self.documents[0].path if len(self.documents) == 1 else None


class Bundle(msgspec.Struct, frozen=True, kw_only=True):
    """The end of one page: when, what it showed, and its notes."""

    ts: str
    target: Target = msgspec.field(default_factory=Target)
    annotations: tuple[Mark, ...] = ()

    @classmethod
    def read(cls, line: bytes) -> Self | None:
        """The page's end of one line of an index, or None for one that does not read."""
        try:
            return msgspec.json.decode(line, type=cls)
        except msgspec.DecodeError:
            return None

    def notes(self, window: Window, within: Within) -> Iterator[Said]:
        """Each of his notes on a document of the repository, in the window."""
        at = window.kept(self.ts)
        for mark in self.annotations if at else ():
            named = self.document_of(mark, within)
            words = None if named is None else mark.words_on(named)
            if words is not None and at is not None:
                yield Said(
                    channel="notes",
                    at=at,
                    text=words,
                    document=named,
                    kind=mark.kind,
                    quote=mark.quote,
                )

    def document_of(self, mark: Mark, within: Within) -> str | None:
        """The document of the note `mark` by its path in the checkout; None for a note on no
        document of the repository."""
        document = mark.document or self.target.single()
        if document is None or not within.holds(document):
            return None
        return within.named(document)


class PlannotatorNotes(PlannotatorRun):
    """The owner's notes on the documents of the checkout."""

    def notes(self, since: Moment | None) -> Heard:
        """His notes since `since`, index by index, in the order of each index."""
        window = Window(since=since)
        within = Within(checkout=self.checkout)
        indexes = sorted((self.data_folder() / "feedback").glob("*/index.jsonl"))
        heard = [index_heard(index, window, within) for index in indexes]
        return Heard(
            entries=tuple(said for one in heard for said in one.entries),
            problems=tuple(line for one in heard for line in one.problems),
        )

    def data_folder(self) -> Path:
        """The folder `plannotator data-dir` prints."""
        ran = self.ran("data-dir")
        named = ran.stdout.strip()
        if ran.returncode or not named:
            raise Unanswered(
                PROGRAM, f"plannotator data-dir printed no folder: {last_words(ran)}"
            )
        return Path(named)


def index_heard(index: Path, window: Window, within: Within) -> Heard:
    """His notes in the index `index`, and a line for an index or lines that do not read."""
    try:
        lines = index.read_bytes().splitlines()
    except OSError as error:
        return Heard(problems=(f"notes: {index} does not read: {error.strerror}",))
    bundles = [Bundle.read(line) for line in lines if line.strip()]
    unread = bundles.count(None)
    notes = (
        note for one in filter(None, bundles) for note in one.notes(window, within)
    )
    problems = (f"notes: {unread} lines of {index} do not read",) if unread else ()
    return Heard(entries=tuple(notes), problems=problems)
