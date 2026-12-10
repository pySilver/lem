"""The review's stop in the task's Inbox thread, as the board's server writes it
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 3; criteria 4 and 5).

The message opens with "Repair, Merge or Drop?" and its three choices, each with what happens
next; then one line of why the task stopped, which names the round, the run's counts and each open
must-fix of the newest round with its place in the code. No choice is recommended, and an
autonomous task gets the same question and no pick. The case is the task
of PR 242: rounds with 11 and 9 must-fix, a start-over, and round 3 with 2, whose two must-fix are
those of its review (`reviews/landing-2/review-1.md` of decision-pages-put-the-decision-first).
"""

from datetime import timedelta
from typing import TYPE_CHECKING, get_args

import msgspec
import pytest
from msgspec.structs import replace

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import body, payload, prepare, source, stops
from lem.app.landing import review_answer
from lem.app.sessions.here import Here
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Row, Session
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Finding, Reviewed
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record

SLUG = "decision-pages-put-the-decision-first"
MOMENT = records.MOMENT
LINK = f"https://board.test.invalid/tasks/{SLUG}"
GREEN = Finding(
    id="m1.1",
    level="must-fix",
    where="src/lem/model/landing/green.py:changed",
    title="an open change ask does not stop a green pull request",
    what="changed leaves out every change for which owners_change is true",
    against="over",
)
FOLDER = Finding(
    id="m1.2",
    level="must-fix",
    where="src/lem/app/asks/change_ask.py:stored_ask",
    title=(
        "the change ask and the question after his No resolve pictures from the wrong "
        "folder"
    ),
    what="stored.sources resolves each picture against the folder above the task's",
    against="over",
)
CHOICES = (
    "- [ ] Repair — once more: one builder fixes the open must-fix, and one more review "
    "round runs\n"
    "- [ ] Merge — with the findings filed: each open must-fix is written as an item in "
    "docs/backlog/, and this answer merges the pull request in the owner's name, not green, "
    "with the reasons listed below, also in an autonomous task; a reason not listed below (a "
    "new one after this answer, or a call of the merge agent) brings the merge question to "
    "the owner\n"
    "- [ ] Drop — the task ends, and its pull request stays open for the owner to close"
)
QUESTION = f":::question\nRepair, Merge or Drop?\n\n{CHOICES}\n:::"
WHY = (
    "The review stopped the task at round 3: its rounds keep leaving a must-fix, and no "
    "builder or review round runs before the owner answers."
)
COUNTS = "3 rounds in a row: 11, 9, 2"
OPEN = (
    "The open must-fix of round 3:\n\n"
    "- `src/lem/model/landing/green.py:changed` — an open change ask does not stop a green "
    "pull request\n"
    "- `src/lem/app/asks/change_ask.py:stored_ask` — the change ask and the question after "
    "his No resolve pictures from the wrong folder"
)
BOARD = f"[Open the task on the board]({LINK})"
# The commit round 3 reviewed and the line of its diff, which a message the server prepares
# with no diff in the task's folder names as missing.
CHANGE = (
    f"Round 3 reviewed commit {'1' * 40}: the change the owner answers.\n"
    "Missing: the diff of that commit against the base, `stops/round-3.diff`, because it is "
    "not in the task's folder."
)


def at(minute: int) -> Moment:
    """The moment `minute` minutes after the fixtures' moment."""
    return MOMENT + timedelta(minutes=minute)


def attempt(
    number: int, must_fix: int, minute: int, must: tuple[Finding, ...] = ()
) -> Reviewed:
    """Review attempt `number` of its landing, recorded at `minute`, that left `must_fix`
    with the list `must` (none in a review of the release before)."""
    # Read the finding list from the record, as the Inbox does. The earlier reader can
    # still load this input and read past the new list before it writes its question.
    return msgspec.convert(
        {
            "attempt": number,
            "tip": "1" * 40,
            "of": "change",
            "scope": "whole",
            "floor": "round",
            "kind": "round",
            "careful": False,
            "answered": ("claude",),
            "counts": Counts(must_fix=must_fix),
            "must": must,
            "bar_listed": True,
            "at": at(minute),
        },
        type=Reviewed,
    )


THIRD = attempt(1, 2, 3, (GREEN, FOLDER))


def stopped(
    archived: tuple[Reviewed, ...] = (attempt(1, 11, 1), attempt(2, 9, 2)),
    reviews: tuple[Reviewed, ...] = (THIRD,),
    **task: object,
) -> Record:
    """The task of PR 242 in its landing with the reviews `archived` and `reviews`, and the
    stop's hold that the record of its newest round put."""
    newest = max((*archived, *reviews), key=lambda one: one.at)
    hold = Blocked(
        why=(
            "the review stopped the task at round 3, after 3 rounds in a row "
            "with a must-fix: 11, 9, 2"
        ),
        fix="ask the owner",
        since=newest.at,
    )
    made = records.record(SLUG, status="landing", hold=hold, **task)
    return replace(made, landing=Landing(archived=archived, reviews=reviews))


def held(record: Record) -> Blocked:
    """The stop's hold on the task."""
    hold = record.task.hold
    assert isinstance(hold, Blocked)
    return hold


def facts_of(record: Record) -> source.RowFacts:
    """The row of the task's stop, as the list of waits gives it, beside its live session."""
    look = Look(record=record, session=Session(live=True, since=MOMENT))
    rows = waiting.rows((look,), now=at(4))
    row = next(one for one in rows if one.kind == "blocked")
    return source.RowFacts(row=row, look=look, claude="first", now=at(4))


def sent(found: source.RowFacts) -> str:
    """The body of the message the server sends for the stop's row, to its live session."""
    wait = source.wait_of(found)
    assert wait is not None
    assert wait.asks
    assert wait.session == "first"
    entry = payload.message(wait, found, "/repo", LINK, payload.Material())
    assert entry.payload is not None
    assert entry.payload.thread == SLUG
    return entry.payload.body


def test_criterion_5_pr_242_puts_the_decision_first_then_why_the_counts_and_each_must_fix() -> (
    None
):
    said = sent(facts_of(stopped()))
    assert said == f"{QUESTION}\n\n{WHY}\n\n{COUNTS}\n\n{OPEN}\n\n{BOARD}"


def test_criterion_5_each_choice_gives_back_the_answer_word_of_lem_land_answer() -> (
    None
):
    from lem.records.landing.record import StopWord

    asked = body.question(facts_of(stopped()))
    choices = [line for line in asked.splitlines() if line.startswith("- [ ] ")]
    labels = [line.removeprefix("- [ ] ").split(" — ")[0] for line in choices]
    assert [label.lower() for label in labels] == list(get_args(StopWord.__value__))


@pytest.mark.parametrize("with_report", [True, False])
def test_criterion_5_a_round_of_the_release_before_reports_its_count_and_file(
    tmp_path: Path, *, with_report: bool
) -> None:
    where = workspace(tmp_path)
    git = ModelGit(checkout=where.checkout)
    called = Here(where=where, ports=fake_ports(git, LocalForge(remote=git)))
    folder = called.folder(SLUG)
    reviews = folder / "reviews"
    reviews.mkdir(parents=True)
    answer = b'{"attempt":1,"must_fix":2}'
    cite = review_answer.published(folder, answer)
    (reviews / "review-1.json").write_bytes(answer)
    if with_report:
        (reviews / "review-1.md").write_text("The open must-fix.\n")
    old = replace(attempt(1, 2, 3), review=cite)
    found = facts_of(stopped(reviews=(old,)))
    wait = source.wait_of(found)
    assert wait is not None

    entry = prepare.prepare(called, "https://board.test.invalid", (found,), wait)

    assert entry.payload is not None
    said = entry.payload.body
    assert "The open must-fix" not in said
    path = (
        "Find them in reviews/review-1.md of the task's folder."
        if with_report
        else "Lem could not identify the review report."
    )
    assert said.endswith(
        "Round 3 left 2 must-fix, which the release of Lem before this one recorded with "
        f"no place in the code. {path} The answer Merge cannot file them.\n\n{CHANGE}\n\n"
        f"{BOARD}"
    )
    assert said.startswith(f"{QUESTION}\n\n{WHY}\n\n{COUNTS}\n\n")


def test_criterion_5_a_round_of_an_earlier_landing_names_the_file_in_its_archive(
    tmp_path: Path,
) -> None:
    # A landing that wrote a brief and no answer also occupies an archive folder.
    where = workspace(tmp_path)
    git = ModelGit(checkout=where.checkout)
    called = Here(where=where, ports=fake_ports(git, LocalForge(remote=git)))
    folder = called.folder(SLUG)
    earlier = folder / "reviews" / "landing-2"
    earlier.mkdir(parents=True)
    (earlier / "read-1-other.json").write_bytes(b"{}")
    body = b'{"attempt":1,"must_fix":2}'
    cite = review_answer.published(folder, body)
    target = folder / "reviews" / "landing-3"
    target.mkdir()
    (target / "review-1.json").write_bytes(body)
    (target / "review-1.md").write_text("The open must-fix.\n")
    round_three = replace(attempt(1, 2, 3), review=cite)
    archived = (attempt(1, 11, 1), attempt(2, 9, 2), round_three)
    found = facts_of(stopped(archived=archived, reviews=()))
    wait = source.wait_of(found)
    assert wait is not None

    entry = prepare.prepare(called, None, (found,), wait)

    assert entry.payload is not None
    assert (
        "Find them in reviews/landing-3/review-1.md of the task's folder."
        in entry.payload.body
    )


def test_criterion_5_a_hold_written_again_with_a_refusal_shows_its_words_under_why() -> (
    None
):
    record = stopped()
    hold = held(record)
    refused = (
        f"{hold.why}; the push of the items was refused: ! [rejected] (stale info)"
    )
    task = replace(record.task, hold=replace(hold, why=refused, since=at(5)))
    said = sent(facts_of(replace(record, task=task)))
    assert said.startswith(
        f"{QUESTION}\n\n{WHY}\n\nThe review stopped the task at round 3,"
    )
    assert "the push of the items was refused: ! [rejected] (stale info)\n\n" in said
    assert said.endswith(f"{COUNTS}\n\n{OPEN}\n\n{BOARD}")


@pytest.mark.parametrize(
    "autonomous", [True, False], ids=["autonomous", "legacy-alone"]
)
def test_criterion_4_no_choice_is_recommended_or_picked_without_the_owner(
    *, autonomous: bool
) -> None:
    said = sent(facts_of(stopped()))
    assert "recommend" not in said.lower()
    record = stopped(autonomous=autonomous, mode="alone", mode_since=at(0))
    asked = sent(facts_of(record))
    assert asked.startswith(f"{QUESTION}\n\n")
    assert asked == said
    assert record.landing is not None
    assert record.landing.answers == ()
    assert record.task.asks == ()


def test_criterion_4_the_stop_of_another_kind_of_block_keeps_the_words_of_a_block() -> (
    None
):
    record = stopped()
    task = replace(record.task, hold=replace(held(record), why="The export is blocked"))
    found = facts_of(replace(record, task=task))
    said = sent(found)
    assert said.startswith(":::question-text\nWhat should the session of")
    assert "Repair" not in said
    assert stops.kind_of(found) == "blocked"


def test_a_row_that_is_not_blocked_is_never_the_stop() -> None:
    found = facts_of(stopped())
    held = replace(
        found, row=Row(kind="held", key=f"held:{SLUG}", task=SLUG, since=at(3))
    )
    assert stops.kind_of(held) == "held"
