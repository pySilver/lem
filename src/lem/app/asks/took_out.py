"""What `lem ask took` says of the owner's answers: each answer it recorded, each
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


class Typed(Frozen, frozen=True, kw_only=True):
    """The owner's words as the answer to one question, named `ASK/N`, and the Inbox reply
    they came from, when they came from one."""

    question: str
    words: str
    reply: str | None = None

    @property
    def ask(self) -> str:
        """The id of the ask the question is of."""
        return self.question.rpartition("/")[0]

    @property
    def number(self) -> str:
        """The question's number in the ask."""
        return self.question.rpartition("/")[2]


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
    """The criteria answer, its pick and Approve mark for the session's read of a note. Include
    the approval, whether this call recorded it, what to say and the reply ids to read again
    while the ask waits.
    """

    question: str
    reading: Reading
    pick: str | None = None
    approved: bool = False
    approval: int | None = None
    recorded: bool = False
    say: str
    replies: tuple[str, ...] = ()


class Took(Frozen, frozen=True, kw_only=True):
    """What `lem ask took` gives the session: recorded and earlier answers, notes, open questions
    and unread answers. `held` names words the session must take. Include the criteria answer
    and the line for a moved question. An explainer request leaves questions open to ask again
    with the page.
    """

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
