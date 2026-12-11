"""The lines of a bare `/lem`, which `lem waiting` says
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, criterion 1 and task 3): one line
for each thing that waits, in the board's order, with the task, what waits and where the owner
acts; the lines of what Lem cannot see after them; and with nothing that waits, whether the
list is whole."""

from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.command import lem
from fakes.records import MOMENT
from lem.app.owner import listing, said
from lem.app.owner.listed import ForgeSeen, Known
from lem.app.owner.scope import Scope
from lem.model.owner import waiting
from lem.records.holds import BreakerHold, OwnerHold
from lem.store import places, tasks
from unit.owner.looked import gone, look, opened, seen
from unit.task.spaces import said as said_line
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.owner.looks import Look
    from lem.records.holds import HoldPlace, OwnerWait

NOW = MOMENT + timedelta(hours=1)
GIFT = "gift-note-in-export"
DATES = "export-dates"
PULL = "https://github.com/o/r/pull/44"
BOARD = "http://mac.local:4537/mac/shop/inbox"
UNKNOWN = "agterm did not answer, so Lem does not know the task sessions"
FORGE = "Lem could not read the forge facts in serve/forge.json: it is not JSON"


def held(on: OwnerWait, line: str, place: HoldPlace = "session") -> OwnerHold:
    return OwnerHold(on=on, line=line, since=MOMENT, place=place)


def lines(*looks: Look, unseen: tuple[str, ...] = (), board: bool = False) -> list[str]:
    """The lines a bare `/lem` says of `looks`, with the board's address of each thread when
    `board`."""
    rows = waiting.rows(looks, now=NOW)
    found = {one.record.task.slug: one for one in looks}
    scope = Scope(rows=rows, slug=None, looks=found)
    link = (lambda slug: f"{BOARD}/{slug}") if board else None
    return said.said(scope, unseen, link).split("\n")


def test_two_tasks_that_wait_are_two_lines_with_the_task_what_waits_and_where() -> None:
    criteria = look(GIFT, status="shaping", hold=held("criteria", "the criteria wait"))
    assert lines(opened(DATES), criteria) == [
        f"{GIFT}: Approve the criteria. In the session of {GIFT}.",
        f"{DATES}: Merge the pull request #44. At {PULL}.",
    ]


def test_with_nothing_that_waits_he_reads_that_nothing_waits() -> None:
    assert lines(look(GIFT, status="building")) == ["Nothing waits for you."]


def test_with_nothing_that_waits_and_a_fact_unknown_the_line_says_what_lem_cannot_see() -> (
    None
):
    building = look(GIFT, status="building")
    assert lines(building, unseen=(UNKNOWN,)) == [
        "Nothing that Lem can see waits for you.",
        UNKNOWN,
    ]
    assert lines(opened(DATES), unseen=(UNKNOWN, FORGE)) == [
        f"{DATES}: Merge the pull request #44. At {PULL}.",
        UNKNOWN,
        FORGE,
    ]


def test_what_lem_cannot_see_is_the_sessions_said_then_the_forges() -> None:
    known = Known(known=True, said=None)
    unknown = Known(known=False, said=UNKNOWN)
    assert said.unseen_of(known, ForgeSeen(looked=MOMENT)) == ()
    assert said.unseen_of(unknown, ForgeSeen(looked=None, said=FORGE)) == (
        UNKNOWN,
        FORGE,
    )


def test_a_breaker_and_a_fact_go_to_the_inbox_thread_and_an_interview_to_the_session() -> (
    None
):
    breaker = look(GIFT, status="building", hold=BreakerHold(number=2, since=MOMENT))
    fact = look(
        DATES,
        status="building",
        hold=held("fact", "Is the bug seen in production?", place="inbox"),
    )
    asking = look(
        "report-dates",
        status="shaping",
        hold=held("interview", "the interview waits for the owner"),
    )
    assert lines(breaker, fact, asking) == [
        f"{GIFT}: Read the breaker of {GIFT}. In the Inbox (the thread of {GIFT}).",
        f"{DATES}: Is the bug seen in production? In the Inbox (the thread of {DATES}).",
        "report-dates: The interview waits for the owner. In the session of report-dates.",
    ]
    assert lines(breaker, board=True) == [
        f"{GIFT}: Read the breaker of {GIFT}. In the Inbox ({BOARD}/{GIFT}).",
    ]


def test_a_task_with_no_session_names_the_command_that_opens_one() -> None:
    lacking = seen(look(GIFT, status="building"), session=gone())
    assert lines(lacking) == [
        (
            f"{GIFT}: No session runs this task. "
            f"Open one with lem session open {GIFT} --why dead."
        ),
    ]


def test_lem_waiting_says_the_lines_beside_its_groups(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    tasks.create(where.state, opened(DATES).record)
    told = listing.told(tmp_path, None, NOW, None)
    assert told.say == f"{DATES}: Merge the pull request #44. At {PULL}."
    assert told.waiting.count == 1


def test_a_task_record_that_does_not_read_is_named_and_the_list_is_not_whole(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    folder = places.task_folder(where.state, GIFT)
    folder.mkdir(parents=True)
    broken = folder / tasks.RECORD
    broken.write_text("{", encoding="utf-8")
    told = listing.told(tmp_path, None, NOW, None)
    line = (
        f"Lem omitted {broken}: the record does not read. The task's own session repairs it; "
        f"for a task with no session, lem session open {GIFT} --why record opens one."
    )
    assert told.say.split("\n") == [said.UNSEEN, line]


def test_the_command_says_the_lines(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    tasks.create(where.state, opened(DATES).record)
    ran = lem("waiting", cwd=where.checkout)
    assert said_line(ran) == f"{DATES}: Merge the pull request #44. At {PULL}."
