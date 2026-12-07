"""An ask that a session puts in a task that goes alone now, by the owner's word on it or his
"busy" (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 1 and task 2).

Nothing is sent and no ask is recorded: a question never sent has no wait (decision 5 of the
plan). Each question takes its recommended option as a decision of Lem's (what: the question;
chose: the option; why: "the task goes alone"), in one write of the task's record with the
owner's merge mark when the task has none (decision 4), and the picks go back to the session.
A question with no recommended option (one that asks for his words) refuses the whole ask before
any write: the session logs its own guess with `lem decisions log SLUG --by lem`, but never of
what a criterion should say after his No on his change of it, which Lem asks him itself and
"go alone" and "busy" leave open (`change_follow.py`). A night's task
keeps its own path, and the criteria's ask is no such question (`lem criteria approve
--alone`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import alone_picks, made
from lem.model.decisions import log
from lem.model.owner import alone
from lem.model.task import merge_mark
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.asks.reading import Parsed
    from lem.records.asks import Question
    from lem.records.busy import Busy
    from lem.records.record import Record


class Taken(Frozen, frozen=True, kw_only=True):
    """One question Lem took for the owner: its number in the file, its prompt, the option
    taken, and the decision that keeps it."""

    number: int
    prompt: str
    chose: str
    decision: int


def questions_of(parsed: Parsed) -> tuple[Question, ...]:
    """The questions of the ask's parts, each with its recommended option when it has one."""
    return tuple(made.question_of(block) for block in parsed.blocks)


def his_criterion(record: Record) -> str:
    """The part of the fix that keeps a criterion of his from a guess: each ask of a change of
    his that waits asks him itself; empty when none waits."""
    changes = [ask for ask in record.task.asks if ask.change is not None]
    waiting = [ask.id for ask in changes if made.waiting(ask)]
    if not waiting:
        return ""
    listed = ", ".join(waiting)
    return (
        f"; but log no guess of what a criterion of his should say: Lem's ask {listed} asks "
        "him, and it waits for his answer"
    )


def unguessed(record: Record, parsed: Parsed) -> Refusal | None:
    """The refusal of an ask with a question that has no recommended option, or None."""
    lacking = [one.prompt for one in questions_of(parsed) if one.recommended is None]
    if not lacking:
        return None
    slug = record.task.slug
    listed = "; ".join(repr(prompt) for prompt in lacking)
    return Refusal(
        "goes-alone-guess",
        f"{slug} goes alone, and Lem takes a question's recommended option for the owner: "
        f"no option is recommended for {listed}",
        f"log your own guess with lem decisions log {slug} --by lem --what QUESTION --chose "
        f'GUESS --why "{alone_picks.WHY}", take that question out of the file, and put the '
        f"rest again{his_criterion(record)}",
    )


def pick_of(record: Record, question: Question, now: datetime) -> tuple[Record, Taken]:
    """The record with the recommended option of `question` as a decision of Lem's, and its
    pick."""
    chose = question.recommended or ""
    asked = log.Logged(
        what=question.prompt or f"question {question.number}",
        chose=chose,
        why=alone_picks.WHY,
        by="lem",
    )
    record = log.logged(record, asked=asked, now=now)
    pick = Taken(
        number=question.number,
        prompt=question.prompt,
        chose=chose,
        decision=len(record.task.decisions),
    )
    return record, pick


def checked(record: Record, parsed: Parsed, busy: Busy | None) -> None:
    """Refuse the picks when the task does not go alone now (his "with me" came first) or a
    question has no recommended option."""
    slug = record.task.slug
    if not alone.takes_options(record.task, busy):
        raise Refusal(
            "not-alone",
            f"{slug} does not go alone now: its questions go to the owner",
            f"lem ask put {slug} --file FILE again sends the ask",
        )
    refusal = unguessed(record, parsed)
    if refusal is not None:
        raise refusal


def taken(
    record: Record, parsed: Parsed, busy: Busy | None, now: datetime
) -> tuple[Record, tuple[Taken, ...]]:
    """The record with each question's recommended option as a decision of Lem's and the
    owner's merge mark when it has none, and the picks; refused when the task does not go
    alone now (his "with me" came first) or a question has no recommended option."""
    checked(record, parsed, busy)
    picks: list[Taken] = []
    for question in questions_of(parsed):
        record, pick = pick_of(record, question, now)
        picks.append(pick)
    return merge_mark.acted(record, busy, now), tuple(picks)
