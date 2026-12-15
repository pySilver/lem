"""What `lem ask took` says of the owner's answers
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from" and
"The criteria answer"): each answer it recorded, each
answer given before with where it came from, which the session says in the thread, the questions
that still wait, the owner's own words for the session's read, and for the criteria how Lem read
his answer and what it recorded.
"""

from lem.model.asks.answering import Taken
from lem.model.asks.criteria_rule import Reading
from lem.ports.plannotator_pages import AnnotateEnd
from lem.records.base import Frozen


def notes_of(
    words: tuple[str | None, ...],
    *,
    page: int | None = None,
    reply: str | None = None,
) -> tuple[Note, ...]:
    """The owner's words, each with no blank, as notes of the page or the reply."""
    kept = [one for one in words if one]
    return tuple(Note(page=page, reply=reply, words=one) for one in kept)


def words_of(notes: tuple[Note, ...]) -> tuple[str, ...]:
    """The words of each note."""
    return tuple(one.words for one in notes)


class Keyed(Frozen, frozen=True, kw_only=True):
    """A question named by its key `ASK/N`."""

    question: str

    @property
    def ask(self) -> str:
        """The id of the ask the question is of."""
        return self.question.rpartition("/")[0]

    @property
    def number(self) -> str:
        """The question's number in the ask."""
        return self.question.rpartition("/")[2]


class Typed(Keyed, frozen=True, kw_only=True):
    """The owner's words as the answer to one question, named `ASK/N`, the Inbox reply they
    came from, when they came from one, and the option the session read in them (`--pick`), on
    a version of the mockup only (`model/asks/mockup_end.py`)."""

    words: str
    reply: str | None = None
    pick: str | None = None


class Read(Keyed, frozen=True, kw_only=True):
    """The session's read of the owner's words with no pick in the Inbox on the version of the
    mockup whose question is named `ASK/N`: the option they plainly pick (`--pick`; "Change it"
    for his notes), or None when they answer nothing (`--no-answer`: a question back, or "change
    it" with nothing to change)."""

    pick: str | None = None


class PageEnd(Frozen, frozen=True, kw_only=True):
    """The end of a page an ask opened: the ask, the page's number in it, and the decision
    the page printed."""

    ask: str
    page: int
    end: AnnotateEnd


class Note(Frozen, frozen=True, kw_only=True):
    """The owner's own words for the session's read: the Inbox reply or the page that carried
    them, and the words."""

    reply: str | None = None
    page: int | None = None
    words: str

    def came_from(self) -> str:
        """Where the words came from: the Inbox reply, the page, or the session where they
        were typed."""
        if self.reply is not None:
            return f"the reply {self.reply}"
        if self.page is not None:
            return f"page {self.page}"
        return "the words typed here"

    def said(self) -> str:
        """The words and where they came from, as a refusal names them."""
        return f"{self.words!r} from {self.came_from()}"


class CriteriaTook(Frozen, frozen=True, kw_only=True):
    """The owner's answer to the criteria as Lem read it: the wait's question, the reading, the
    option he picked (`Yes`, `No` or None) and whether he pressed Approve, which the session's
    read of a note needs, the approval on record when it is his yes, whether this command
    recorded it, the line the session says, and each Inbox reply that carries a note of his on
    the criteria, by its id, which `lem ask took SLUG --inbox REPLY` takes again while the
    criteria's ask waits."""

    question: str
    reading: Reading
    pick: str | None = None
    approved: bool = False
    approval: int | None = None
    recorded: bool = False
    say: str
    replies: tuple[str, ...] = ()


class Took(Frozen, frozen=True, kw_only=True):
    """What `lem ask took` says: the task, each answer it recorded, each answer given before,
    the questions that still wait, the owner's notes, the answers Lem could not read, and of
    them each question, by its key `ASK/N`, whose answer is his own words for the session's take
    (`held`), the criteria's answer, for each answer given before to a moved question, the
    line the session says of the one that stands (`moved_said.py`), and each question, by its
    key, whose answer asks for an explainer of the page and records none
    (`model/asks/explain_asked.py`): the session makes the page, closes the ask and puts its
    open questions again with it."""

    task: str
    recorded: tuple[Taken, ...] = ()
    before: tuple[Taken, ...] = ()
    waiting: tuple[str, ...] = ()
    notes: tuple[Note, ...] = ()
    unread: tuple[str, ...] = ()
    held: tuple[str, ...] = ()
    criteria: CriteriaTook | None = None
    stands: tuple[str, ...] = ()
    explain: tuple[str, ...] = ()

    def noted(self) -> str:
        """The owner's notes, each with where it came from, as the refusal of an effect that
        failed after the take adds them: the take kept his replies as handled, so the refusal
        is the one place that says them. Empty when he wrote none."""
        if not self.notes:
            return ""
        listed = "; ".join(one.said() for one in self.notes)
        return f"; the owner's own words, which the take gives as its notes: {listed}"
