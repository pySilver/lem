"""The act in the owner's name that an ask of Lem's put to him, for the proof of his word
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3; criteria 8 and 9,
decision 25): his yes or his No to the criteria that wait for it, and his answer to a question of
a talk.

The act's moment is the moment Lem asked him: the receipt of an ask of his Inbox (the moment the
Inbox took it), and the `asked` of an ask of the session, a page or a line, which has no send.
For the criteria it is the newest ask bound to the wait that stands (`Ask.criteria.question`
equal to the wait's question id); when no ask was put, or none reached him, Lem did not ask him,
and an act in his name is refused with the fix to put the ask first (criterion 8.4). The
approval then keeps the mark of the bytes that ask showed (`CriteriaWait.shown`). For a reply,
the question Lem sent is the ask's message in the task's thread, with the key of its question
block (`Put`). For his answer on a page of the criteria, it is the newest page of that ask that
ended with his answer, which `lem ask page` kept (`Page.said`, decision 40).
"""

from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.criteria import where
from lem.app.owner.word import Act
from lem.app.owner.word_page import Paged
from lem.kernel.errors import Refusal
from lem.model.asks import criteria_asks, moved_criteria, place
from lem.model.criteria import answered
from lem.ports.plannotator_messages import Put
from lem.records.ask_steps import Page, PageWords
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import Typed
    from lem.records.asks import Ask, Question
    from lem.records.base import Moment
    from lem.records.task import Task

# The option of the criteria's question that his yes picks.
APPROVE = "Yes"


class Asked(Frozen, frozen=True, kw_only=True):
    """The act an ask put to the owner, the question Lem sent for it in his Inbox (None for an
    ask of the session), the mark of the bytes a criteria's ask showed, the newest page of a
    criteria's ask that ended with his answer (`Page.said`), and his own words that a page of
    Lem's left on a question of a talk (`Question.page_words`)."""

    act: Act
    put: Put | None = None
    shown: str | None = None
    page: Page | None = None
    words: PageWords | None = None

    def paged(self, quote: str | None) -> Paged:
        """The page's proof of his word for this act: his answer on the newest page, with the
        note of his No that the call quotes (`quote`, None for his yes)."""
        return Paged(page=self.page, quote=quote)


def moment_of(ask: Ask) -> Moment | None:
    """When the ask reached the owner: the `asked` of an ask of the session, the receipt of an
    ask of his Inbox; None for an ask of the Inbox it did not take."""
    if ask.place == place.IN_SESSION:
        return ask.asked
    return ask.receipt.at if ask.receipt else None


def answered_page(ask: Ask) -> Page | None:
    """The newest page of `ask` that ended with the owner's answer, which `lem ask page` kept
    (`Page.said`); None when no page did."""
    kept = [
        page
        for page in ask.pages
        if page.said is not None and page.ended_at is not None
    ]
    return max(kept, key=lambda one: one.ended_at or one.opened, default=None)


def put_of(ask: Ask, question: Question | None) -> Put | None:
    """The message of the ask in the owner's Inbox, with the key of its question `question`;
    None for an ask the Inbox did not take."""
    receipt = ask.receipt
    if receipt is None:
        return None
    key = question.key if question else None
    return Put(thread_id=receipt.thread_id, message_id=receipt.message_id, key=key)


def newest(task: Task) -> Ask:
    """The newest ask bound to the criteria's wait that stands and that reached the owner;
    refused when the criteria wait for nothing, or when no such ask reached him."""
    wait = criteria_asks.standing(task)
    reached = [
        ask
        for ask in task.asks
        if ask.criteria is not None
        and ask.criteria.question == wait
        and moment_of(ask) is not None
    ]
    if not reached:
        raise unasked(task)
    return max(reached, key=lambda one: one.asked)


def criteria(task: Task, *, approves: bool) -> Asked:
    """His yes (`approves`) or his No to the criteria of `task`, as the newest ask bound to the
    wait that stands put it to him (`newest`)."""
    ask = newest(task)
    numbers = moved_criteria.criteria_numbers(task, ask)
    asked_of = next((one for one in ask.questions if one.number in numbers), None)
    said = "yes" if approves else "No"
    act = Act(
        task=task.slug,
        kind="criteria",
        since=moment_of(ask) or ask.asked,
        what=f"the owner's {said} to the criteria of {task.slug}",
        pick=APPROVE if approves else None,
        held=True,
    )
    return Asked(
        act=act,
        put=put_of(ask, asked_of),
        shown=ask.criteria.shown if ask.criteria else None,
        page=answered_page(ask),
    )


def criteria_of(folder: Path, slug: str, *, approves: bool) -> Asked:
    """`criteria` for the task `slug` of the workspace `folder` is in, as its record is now."""
    task = where.acting_of(folder, slug).read().task
    return criteria(task, approves=approves)


def receipt_only(folder: Path, slug: str, question: str | None) -> bool:
    """Whether his yes to the question `question` writes nothing: a question that is not the
    criteria's wait that stands, whose Yes on record the command only prints again
    (`app/criteria/answer_yes.py`, `receipt`), or refuses as one to an older text."""
    if question is None:
        return False
    task = where.acting_of(folder, slug).read().task
    return not answered.standing(task, question)


def question(task: Task, ask: Ask, number: str) -> Asked:
    """His answer to the question `number` of the ask `ask` of `task`, as that ask put it to
    him; refused while the ask has not reached him."""
    key = f"{ask.id}/{number}"
    moment = moment_of(ask)
    if moment is None:
        raise Refusal(
            "owner-word-unasked",
            f"the ask {ask.id} of {task.slug} has not reached the owner's Inbox, so no answer "
            f"of his to {key} can be on record",
            f"lem ask show {task.slug} says where it waits; take his answer after it "
            "reached him",
        )
    numbered = {str(one.number): one for one in ask.questions}
    asked = numbered.get(number)
    act = Act(
        task=task.slug,
        kind="question",
        since=moment,
        what=f"the owner's answer to the question {key} of {task.slug}",
        held=True,
        sender=sender_of(ask),
    )
    return Asked(
        act=act,
        put=put_of(ask, asked),
        words=asked.page_words if asked else None,
    )


def sender_of(ask: Ask) -> str | None:
    """The session that sent `ask` to the owner's Inbox, as its receipt names it
    (`records/asks.py`, `Sender`; the name `model/asks/kept.py:sent_by` compares); None for an
    ask Lem's server sent, one a session sent with no id, and one with no receipt."""
    receipt = ask.receipt
    if receipt is None or receipt.sender.by != "session":
        return None
    return receipt.sender.claude


def question_of(folder: Path, slug: str, typed: Typed) -> Asked:
    """`question` for the question `typed` names (`ASK/N`) of the task `slug` of the workspace
    `folder` is in, as its record is now."""
    record = where.acting_of(folder, slug).read()
    return question(record.task, taking.found(record, typed.ask), typed.number)


def unasked(task: Task) -> Refusal:
    """The refusal of his yes or his No to criteria Lem did not ask him about."""
    return Refusal(
        "owner-word-unasked",
        f"Lem did not ask the owner about the criteria of {task.slug}: no ask of the criteria "
        "that wait reached him, so no yes or No of his to them can be on record",
        f"put the ask first with lem ask put {task.slug} --criteria, then wait for his answer "
        "and give it with --typed or --reply",
    )
