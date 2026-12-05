"""The plan's message in the task's Inbox thread (criterion 5 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 5): in a task that went alone it
opens with each option Lem took for the owner, then the approved criteria, then the other
decisions, with the plan attached and its choices Build and Drop; a task that never went alone
keeps the message it had.

Only the cases of "busy" import its record, inside them: laid over the commit before the change,
the cases of the word fail on the message itself."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes import records
from fakes.records import MOMENT
from lem.addons.inbox import payload, source
from lem.model.decisions import marks
from lem.model.owner.looks import Look, Row, Session
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import Taken
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.busy import Busy

SLUG = "export-notes-in-order"
PLAN = "/work/export-notes-in-order/docs/plans/2026-12-05-export-notes-in-order.md"
LINK = "https://board.test.invalid/tasks/export-notes-in-order"
SAID = MOMENT + timedelta(hours=1)
PICK = Taken(
    id=1,
    at=SAID,
    what="Keep an empty cell for a missing note?",
    chose="Yes",
    why="the task goes alone: ask 3, question 2",
    by="lem",
)
MARK = Taken(
    id=2,
    at=SAID,
    what=marks.REVIEW,
    chose=marks.REVIEWER,
    why="go alone",
    by="owner",
)
# The why of the mark of his "busy" said at MOMENT (`model/task/merge_mark.busy_why`).
BUSY_MARK = replace(MARK, why=f"busy since {MOMENT:%Y-%m-%d %H:%M} UTC")
LEAD = Taken(
    id=3,
    at=SAID,
    what="Where the export sorts the notes",
    chose="in the query",
    why="one sort for each export\n:::question\nA block of an agent's text",
    by="lead",
)
CRITERIA = Criteria(
    criteria=(
        Criterion(
            number=1,
            text="The export lists the notes of an order by their date.",
            case=(
                "1. Order 1042 has a note of 3 May and one of 1 May.",
                "2. The export lists the note of 1 May first.",
            ),
        ),
    )
)
TODAY = (
    ":::question\n"
    f"Build the plan of {SLUG}, or drop it?\n\n"
    "Read the attached plan first.\n\n"
    "- [ ] Build\n"
    "- [ ] Drop\n"
    ":::\n\n"
    f"[Open the task on the board]({LINK})"
)


def found(busy: Busy | None, /, **task: object) -> source.RowFacts:
    """The plan's row of a task whose lead waits for the owner's build or drop, with his word
    `busy` on the machine."""
    record = records.record(
        SLUG,
        status="planned",
        hold=OwnerHold(on="plan", line="the owner reads the plan", since=SAID),
        criteria=CRITERIA,
        **task,
    )
    row = Row(kind="plan", key=f"plan:{SLUG}", task=SLUG, since=SAID)
    look = Look(record=record, session=Session(live=True, since=MOMENT))
    if busy is not None:
        look = replace(look, busy=busy)
    return source.RowFacts(row=row, look=look, claude="lead", now=SAID)


def sent(facts: source.RowFacts) -> tuple[str, tuple[str, ...]]:
    """The body and the attachments of the plan's message."""
    wait = source.wait_of(facts)
    assert wait is not None
    drafted = payload.message(wait, facts, "/work", LINK, payload.Material(plan=PLAN))
    assert drafted.payload is not None
    return drafted.payload.body, drafted.payload.attachments


ALONE = {
    "plan only": {
        "mode": "alone",
        "mode_since": SAID,
        "plan_only": True,
        "decisions": (PICK, MARK, LEAD),
    },
    "with me after it": {
        "mode": "with-owner",
        "mode_since": SAID + timedelta(hours=1),
        "plan_only": True,
        "decisions": (PICK, MARK, LEAD),
    },
}


@pytest.mark.parametrize("words", ALONE.values(), ids=ALONE.keys())
def test_a_task_that_went_alone_opens_with_lems_options_then_criteria_and_decisions(
    words: dict[str, object],
) -> None:
    shown, attached = sent(found(None, **words))
    assert shown.startswith(
        "## The options Lem took for the owner\n\n"
        '- Keep an empty cell for a missing note?: "Yes", by Lem. '
        "the task goes alone: ask 3, question 2\n\n"
        "## The approved criteria\n\n"
        "1. The export lists the notes of an order by their date.\n"
        "   1. Order 1042 has a note of 3 May and one of 1 May.\n"
        "   2. The export lists the note of 1 May first.\n\n"
        "## The other decisions\n\n"
        '- who merges the task: "the owner", by the owner. go alone\n'
        '- Where the export sorts the notes: "in the query", by the lead. one sort for each '
        "export\n\\:::question\nA block of an agent's text\n\n"
    )
    assert shown.endswith(TODAY)
    assert shown.splitlines().count(":::question") == 1
    assert attached == (PLAN,)


@pytest.mark.parametrize("word", ("busy", "back"))
def test_a_task_that_went_alone_by_busy_and_took_no_option_says_so(word: str) -> None:
    from lem.records.busy import Busy

    said = Busy(word="busy", at=MOMENT, machine="studio")
    now = replace(said, word=word, at=SAID)
    shown, attached = sent(found(now, decisions=(BUSY_MARK, LEAD)))
    assert shown.startswith(
        "## The options Lem took for the owner\n\nLem took no option for the owner.\n\n"
        "## The approved criteria\n\n1. The export lists"
    )
    assert shown.endswith(TODAY)
    assert attached == (PLAN,)


def test_a_task_that_never_went_alone_keeps_the_message_it_had() -> None:
    from lem.records.busy import Busy

    back = Busy(word="back", at=MOMENT, machine="studio")
    for facts in (
        found(None, decisions=(LEAD,)),
        found(back, plan_only=True, decisions=(LEAD,)),
        found(None, decisions=(LEAD, replace(MARK, why="the owner reviews it"))),
    ):
        shown, attached = sent(facts)
        assert shown == TODAY
        assert attached == (PLAN,)
