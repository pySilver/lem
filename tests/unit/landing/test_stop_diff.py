"""The change the owner answers at the review's stop
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 3; criterion 2): the command
that writes the stop's hold writes the diff of the commit its round reviewed against the base
into the task's folder, `lem land stop` when it is not there, and the stop's one line in the
session names that commit and the diff's path, so that an answer typed in the session has the
change before it."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import frame, review_stop, stop_diff
from lem.store import places
from unit.landing.test_review_stop import LINK, SLUG, WHY
from unit.landing.test_stop_merge import landed, ports_of
from unit.landing.worlds import world

if TYPE_CHECKING:
    from pathlib import Path

    from unit.landing.test_stop_merge import Landed

# The diff of the task's one commit against origin's `main`, as the model's git gives it.
DIFF = (
    "diff --git a/login.py b/login.py\n"
    "--- a/login.py\n"
    "+++ b/login.py\n"
    "@@ -1 +1 @@\n"
    "-enabled = True\n"
    "+enabled = False\n"
)


def diff_of(made: Landed) -> Path:
    """Where the diff of round 3 goes in the task's folder."""
    return places.task_folder(made.space.state, SLUG) / "stops" / "round-3.diff"


def line_of(tip: str, path: Path) -> str:
    """The stop's one line that names the commit of round 3 and the path of its diff."""
    return (
        f"The landing of {SLUG} waits for the owner: {WHY}. Round 3 reviewed commit {tip}, "
        f"the change the owner answers: its diff against the base is {path}. Answer in the "
        f"Inbox ({LINK}), or type your answer here."
    )


def test_criterion_2_the_record_of_the_round_that_stops_writes_the_diff_its_line_names(
    tmp_path: Path,
) -> None:
    git, made = landed(tmp_path)
    context = frame.Context(
        ports=ports_of(git),
        workspace=made.space,
        record=made.record,
        world=world(base=git.fetched["main"], tip=made.tip),
    )

    review_stop.diffed(context, made.record)

    path = diff_of(made)
    assert path.read_text() == DIFF
    hold = made.record.task.hold
    assert hold is not None
    said = review_stop.said(made.space.checkout, SLUG, hold.since, LINK)
    assert said == line_of(made.tip, path)


def test_criterion_2_lem_land_stop_writes_the_diff_that_is_not_there_and_names_it(
    tmp_path: Path,
) -> None:
    git, made = landed(tmp_path)

    said = review_stop.run(made.space.checkout, SLUG, LINK, ports_of(git))

    path = diff_of(made)
    assert path.read_text() == DIFF
    assert said.say == line_of(made.tip, path)


def test_lem_land_stop_keeps_the_diff_the_record_of_the_round_wrote(
    tmp_path: Path,
) -> None:
    git, made = landed(tmp_path)
    path = diff_of(made)
    path.parent.mkdir(parents=True)
    path.write_text("the diff as the record of round 3 wrote it\n")

    said = review_stop.run(made.space.checkout, SLUG, LINK, ports_of(git))

    assert path.read_text() == "the diff as the record of round 3 wrote it\n"
    assert said.say == line_of(made.tip, path)


def test_no_diff_and_no_sentence_while_no_stop_s_hold_is_on_the_task(
    tmp_path: Path,
) -> None:
    git, made = landed(tmp_path)
    folder = places.task_folder(made.space.state, SLUG)
    unheld = replace(made.record, task=replace(made.record.task, hold=None))

    stop_diff.written(git, tmp_path, git.fetched["main"], folder, unheld)

    assert not (folder / "stops").exists()
    assert stop_diff.said(folder, unheld) is None
    assert review_stop.line(SLUG, WHY, LINK) == (
        f"The landing of {SLUG} waits for the owner: {WHY}. Answer in the Inbox ({LINK}), "
        "or type your answer here."
    )
