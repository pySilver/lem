"""The review's stop in the Inbox shows each reason and the change the owner answers
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 3; criteria 2 and 4).

The case is export-notes-in-order: an autonomous task, its criteria approved without the owner,
decision 3 taken by the dialectic, and round 3 the third in a row with a must-fix. Under the open
must-fix, the message lists the other reasons on the list its round wrote, a decision as
"decision N, taken by WHO: PICK"; then it names the commit round 3 reviewed and attaches its
diff, whose line turns into a `Missing:` line when the Inbox refuses the file. The Merge choice
says that the answer merges the pull request, also in an autonomous task, and when the merge
question still comes.
"""

from typing import TYPE_CHECKING

from fakes.forge import LocalForge
from lem.addons.inbox import body, prepare, refused, source
from lem.app.landing import stop_diff
from lem.app.sessions.here import Here
from lem.app.tasks import where
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Session
from unit.landing.test_review_stop import SLUG, at
from unit.landing.test_stop_list import stopped_alone
from unit.landing.test_stop_merge import landed, ports_of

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
    "- the owner did not approve the criteria: they were approved on "
    f"{at(0).date().isoformat()} while the task ran without the owner\n"
    "- decision 3, taken by the dialectic: keep the notes in the order of their dates"
)
REFUSAL = "validation_error: attachments[0]: the file changed while the Inbox read it"


def facts_of(record: Record) -> source.RowFacts:
    """The row of the task's stop, as the list of waits gives it, beside its live session."""
    look = Look(record=record, session=Session(live=True, since=at(0)))
    row = next(one for one in waiting.rows((look,), now=at(5)) if one.kind == "blocked")
    return source.RowFacts(row=row, look=look, claude="first", now=at(5))


def sent(tmp_path: Path) -> tuple[Entry, str, str]:
    """The message the server prepares for the stop of export-notes-in-order, with the diff of
    round 3 that the record of that round wrote; the reviewed commit and the diff's path."""
    git, made = landed(tmp_path)
    record = stopped_alone(made.tip)
    called = Here(where=made.space, ports=ports_of(git, LocalForge(remote=git)))
    folder = called.folder(SLUG)
    worktree = where.worktree(made.space, SLUG)
    stop_diff.written(git, worktree, git.fetched["main"], folder, record)
    found = facts_of(record)
    wait = source.wait_of(found)
    assert wait is not None
    entry = prepare.prepare(called, BOARD, (found,), wait)
    path = (folder / "stops" / "round-3.diff").resolve()
    return entry, made.tip, str(path)


def test_criterion_2_the_stop_lists_each_reason_each_decision_with_its_pick_and_the_change(
    tmp_path: Path,
) -> None:
    entry, tip, path = sent(tmp_path)

    assert entry.payload is not None
    assert entry.payload.body == (
        f"{QUESTION}\n\n{STOPPED}\n\n{OTHERS}\n\n"
        f"Round 3 reviewed commit {tip}: the change the owner answers.\n"
        "Attached: the diff of that commit against the base, `stops/round-3.diff`.\n\n"
        f"[Open the task on the board]({BOARD}/tasks/{SLUG})"
    )
    assert entry.payload.attachments == (path,)
    assert "the review left 2 must-fix" not in entry.payload.body


def test_criterion_2_a_refused_diff_goes_as_missing_and_the_question_still_goes(
    tmp_path: Path,
) -> None:
    entry, tip, _ = sent(tmp_path)

    again = refused.without(entry, REFUSAL)

    assert again is not None
    assert again.payload is not None
    assert again.payload.attachments == ()
    said = again.payload.body
    assert (
        f"Round 3 reviewed commit {tip}: the change the owner answers.\n"
        "Missing: the diff of that commit against the base, `stops/round-3.diff`, because "
        "the owner's Inbox refused it: the file changed while the Inbox read it.\n\n"
    ) in said
    assert said.startswith(f"{QUESTION}\n\n{STOPPED}\n\n{OTHERS}\n\n")


def test_criterion_4_the_merge_choice_says_his_answer_merges_and_when_a_question_follows() -> (
    None
):
    record = stopped_alone()
    asked = body.question(facts_of(record))
    assert f"- [ ] {MERGE}\n" in asked
    assert body.FILED == MERGE
