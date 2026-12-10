"""The review's stop in the Inbox shows each reason and the change the owner answers
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 3; criteria 2 and 4).

The case is export-notes-in-order: an autonomous task, its criteria approved without the owner,
decision 3 taken by the dialectic, and round 3 the third in a row with a must-fix. Under the open
must-fix, the message lists the other reasons on the list its round wrote, a decision as
"decision N, taken by WHO: PICK". The Merge choice says that the answer merges the pull
request, also in an autonomous task, and when the merge question still comes. The commit and the
diff under them are the cases of `test_stop_diff_message.py`.

The file imports nothing that the change of that plan added, so that each criterion's test fails,
on the code before that change, by the message that code writes, not by an import.
"""

from typing import TYPE_CHECKING

from fakes.forge import LocalForge
from lem.addons.inbox import body, prepare, source
from lem.app.sessions.here import Here
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Session
from unit.landing.notes_in_order import SHOWN, alone, stopped_alone
from unit.landing.test_review_stop import at
from unit.landing.test_stop_merge import TIP, landed, ports_of, stopped

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Entry
    from lem.records.record import Record

BOARD = "https://board.test.invalid"
MERGE = (
    "Merge — with the findings filed: each open must-fix is written as an item in "
    "docs/backlog/, and this answer merges the pull request in the owner's name, not green, "
    "with the reasons listed below, also in an autonomous task; a reason not listed below (a "
    "new one after this answer, or a call of the merge agent) brings the merge question to "
    "the owner"
)
QUESTION = (
    ":::question\nRepair, Merge or Drop?\n\n"
    "- [ ] Repair — once more: one builder fixes the open must-fix, and one more review "
    f"round runs\n- [ ] {MERGE}\n"
    "- [ ] Drop — the task ends, and its pull request stays open for the owner to close\n:::"
)
STOPPED = (
    "The review stopped the task at round 3: its rounds keep leaving a must-fix, and no "
    "builder or review round runs before the owner answers.\n\n"
    "3 rounds in a row: 11, 9, 2\n\n"
    "The open must-fix of round 3:\n\n"
    "- `src/lem/model/landing/green.py:changed` — an open change ask does not stop a green "
    "pull request\n"
    "- `src/lem/app/asks/change_ask.py:stored_ask` — the change ask and the question after "
    "his No resolve pictures from the wrong folder"
)
OTHERS = (
    "The other reasons the pull request is not green at round 3:\n\n"
    f"- {SHOWN[0]}\n- {SHOWN[1]}"
)


def facts_of(record: Record) -> source.RowFacts:
    """The row of the task's stop, as the list of waits gives it, beside its live session."""
    look = Look(record=record, session=Session(live=True, since=at(0)))
    row = next(one for one in waiting.rows((look,), now=at(5)) if one.kind == "blocked")
    return source.RowFacts(row=row, look=look, claude="first", now=at(5))


def called_of(tmp_path: Path) -> Here:
    """The call of the board's server for the task of `record`, in a checkout whose task's
    branch is one commit over origin's `main`."""
    git, made = landed(tmp_path)
    return Here(where=made.space, ports=ports_of(git, LocalForge(remote=git)))


def sent(called: Here, record: Record) -> Entry:
    """The message the server prepares for the stop of `record`."""
    found = facts_of(record)
    wait = source.wait_of(found)
    assert wait is not None
    return prepare.prepare(called, BOARD, (found,), wait)


def test_criterion_2_the_stop_lists_each_reason_each_decision_with_its_pick(
    tmp_path: Path,
) -> None:
    record = stopped_alone()

    entry = sent(called_of(tmp_path), record)

    assert entry.payload is not None
    said = entry.payload.body
    assert f"{STOPPED}\n\n{OTHERS}\n\n" in said
    assert "the review left 2 must-fix" not in said


def test_criterion_4_the_merge_choice_says_his_answer_merges_and_when_a_question_follows() -> (
    None
):
    record = alone(stopped(TIP))
    asked = body.question(facts_of(record))
    assert f"- [ ] {MERGE}\n" in asked
    assert body.FILED == MERGE
