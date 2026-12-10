"""The stop's one line in the session lists each reason the owner's Merge approves
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, criterion 2): his answer typed in the
session (`lem land answer`) approves every reason on the stop's list, as one in the Inbox does,
so the line that the commands which write the stop's hold say names each of them in the words of
the Inbox message, a decision of Lem's with its pick.

The file imports nothing that the change of that plan added, so that its test fails, on the code
before that change, by what that code does, not by an import.
"""

from typing import TYPE_CHECKING

from lem.app.landing import review_stop
from lem.store import tasks
from unit.landing.notes_in_order import SHOWN, stopped_alone
from unit.landing.test_review_stop import LINK, SLUG, WHY
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path


def test_criterion_2_the_session_s_line_lists_each_reason_his_merge_approves(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    record = tasks.create(space.state, stopped_alone())
    hold = record.task.hold
    assert hold is not None

    said = review_stop.said(space.checkout, SLUG, hold.since, LINK)

    assert said == (
        f"The landing of {SLUG} waits for the owner: {WHY}. The other reasons the pull "
        f"request is not green: {SHOWN[0]}; {SHOWN[1]}. Answer in the Inbox ({LINK}), or type "
        "your answer here."
    )
