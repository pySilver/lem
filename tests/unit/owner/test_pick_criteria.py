"""A pick by time of the criteria page (`model/owner/pick_criteria.py`, `criteria_page.py`):
which card is the page that the owner's rule may approve, when it is due, the line of the
criteria's row, and the line of the approval it made. The waiter's own checks (his quiet, the
claim, the read of `criteria.md`) are `tests/unit/ask/test_pick_criteria_page.py`."""

from datetime import date, timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.owner import criteria_page, pick_criteria
from lem.model.owner.looks import Look, Session
from lem.model.owner.pick import Rule
from lem.records.approvals import Approval, PersonaRead
from lem.records.criteria import Criteria
from lem.records.holds import OwnerHold
from lem.records.questions import Answer, Question

if TYPE_CHECKING:
    from lem.records.record import Record

ON = Rule(minutes=30)
READ = PersonaRead(
    by="lem",
    started=MOMENT,
    ended=MOMENT + timedelta(minutes=5),
    asked=2,
    answered=2,
    families=("opus",),
    criteria=2,
    digest="d1",
)
ASKED = MOMENT + timedelta(minutes=6)
PAGE = Question(
    id="card:P1",
    topic="card",
    question="Approve the criteria?",
    options=(),
    asked=ASKED,
)
WAITS = "the criteria wait for the owner"


def waiting(**task: object) -> Record:
    """A task whose criteria wait for his yes after a read that passed, with its page up."""
    hold = OwnerHold(on="criteria", line=WAITS, since=MOMENT)
    fields: dict[str, object] = {
        "status": "shaping",
        "hold": hold,
        "criteria": Criteria(reads=(READ,)),
        "questions": (PAGE,),
    }
    return record("keep-a-dash", **{**fields, **task})


def read_with(**read: object) -> Record:
    """The task, with its read changed as `read` says."""
    return waiting(criteria=Criteria(reads=(replace(READ, **read),)))


@pytest.mark.parametrize(
    ("why", "found"),
    [
        ("the page waits after a read that passed", waiting()),
        ("a night's task approves its own", waiting(night=date(2026, 11, 25))),
        ("the read flagged a criterion", read_with(flagged=1)),
        ("the families split", read_with(split=True)),
        ("nobody answered the read", read_with(answered=0, families=())),
        ("the read still runs", read_with(ended=None)),
        ("no read", waiting(criteria=Criteria())),
        (
            "his change came after the read",
            waiting(criteria=Criteria(reads=(READ,), changed=(ASKED,))),
        ),
        (
            "the page was asked before the read ended",
            waiting(questions=(replace(PAGE, asked=MOMENT),)),
        ),
        ("the criteria wait for nothing", waiting(hold=None, status="building")),
        (
            "his No is on record",
            waiting(
                questions=(
                    PAGE,
                    Question(
                        id="criterion:keep-a-dash:20261125T100000Z",
                        topic="criterion",
                        question="Approve the criteria?",
                        options=("yes", "no"),
                        asked=MOMENT,
                        answer=Answer(
                            option="no", label="No", source="session", at=ASKED
                        ),
                    ),
                )
            ),
        ),
        (
            "a card past his yes",
            waiting(questions=(replace(PAGE, meanwhile="The whole task waits."),)),
        ),
    ],
)
def test_only_the_open_criteria_page_after_a_read_that_passed_may_be_approved(
    why: str, found: Record
) -> None:
    page = found.task.questions[0]
    expected = why == "the page waits after a read that passed"
    assert criteria_page.page(found, page) is expected, why


def test_it_is_due_only_with_the_rule_on_and_after_its_minutes() -> None:
    found = waiting()
    late = ASKED + timedelta(minutes=30)
    assert not pick_criteria.due(Rule(), found, PAGE, MOMENT, late)
    assert not pick_criteria.due(ON, found, PAGE, MOMENT, late - timedelta(seconds=1))
    assert pick_criteria.due(ON, found, PAGE, MOMENT, late)
    # the minutes count from the later of the asking and the settings file's time
    written = ASKED + timedelta(minutes=10)
    assert not pick_criteria.due(ON, found, PAGE, written, late)
    assert pick_criteria.due(ON, found, PAGE, written, late + timedelta(minutes=10))


def look(found: Record, rule: Rule, *, live: bool = True) -> Look:
    session = Session(live=live, since=MOMENT, cards=frozenset({PAGE.id}))
    return Look(record=found, session=session, pick=rule)


def test_the_criteria_row_says_the_rule_where_it_may_act() -> None:
    found = waiting()
    assert pick_criteria.line(look(found, ON)) == (
        "With no answer, Lem approves the criteria without the owner after 30 minutes, "
        "with no message and no input from the owner: the pull request is then not "
        "green, and its merge is the owner's."
    )
    test = Rule(minutes=1, while_active=True)
    said = pick_criteria.line(look(found, test))
    assert said is not None
    assert "after 1 minute, also while the owner is active:" in said
    assert pick_criteria.line(look(found, Rule())) is None
    assert pick_criteria.line(look(found, ON, live=False)) is None
    assert pick_criteria.line(look(read_with(flagged=1), ON)) is None


def test_the_approval_of_the_page_is_the_one_of_its_moment_and_its_line_says_it() -> (
    None
):
    at = ASKED + timedelta(minutes=31)
    approval = Approval(
        number=1, at=at, by="alone", size="full", why="a word", digest="d", criteria=()
    )
    task = replace(
        waiting().task, criteria=Criteria(reads=(READ,), approvals=(approval,))
    )
    closed = Answer(option="closed", label="The answer", source="session", at=at)
    assert pick_criteria.approval_of(task, closed) == approval
    assert pick_criteria.approval_of(task, replace(closed, at=ASKED)) is None
    assert pick_criteria.said(approval, PAGE) == (
        "Lem approved the criteria without the owner at 2026-11-25 10:37 UTC (approval "
        "1): their page waited 31 minutes with no answer of the owner. The pull request "
        "is not green for it, and its merge is the owner's."
    )
