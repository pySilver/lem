"""An answer the board of Lem 0.4.6 took to the question of a hold (a breaker, a plan, the skip of
a read), which no session took yet, on a record that 0.4.6 wrote (`old/`, the bytes of its own
encoder from the sources of v0.4.6): `lem task show` gives it to the task's live session as
`board_answer`, and the list of what waits shows no row for that hold, since his answer is on
record already."""

from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import MOMENT
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Row, Session
from lem.store import places, tasks
from unit.task.spaces import result, workspace

if TYPE_CHECKING:
    from lem.records.record import Record

OLD = Path(__file__).with_name("old")
# Each record's hold, the question's id the board answered, and his pick.
CASES = {
    "breaker": ("breaker:old-breaker:2:20261125T100000Z", "help", "Keep the column."),
    "plan": ("plan:old-plan:20261125T100000Z", "build", None),
    "skip": ("skip:old-skip:20261125T100000Z", "yes", None),
}


@pytest.mark.parametrize("kind", CASES)
def test_a_board_answer_of_0_4_6_reaches_the_live_session_and_no_row_shows_it_again(
    tmp_path: Path, kind: str
) -> None:
    slug = f"old-{kind}"
    where = workspace(tmp_path / "shop")
    folder = places.task_folder(where.state, slug)
    folder.mkdir(parents=True)
    (folder / tasks.RECORD).write_bytes(
        (OLD / f"task-of-lem-0.4.6-{kind}.json").read_bytes()
    )
    shown = result(lem("task", "show", slug, cwd=where.checkout))
    key, option, note = CASES[kind]
    answer = shown["board_answer"]
    assert (answer["key"], answer["option"], answer.get("note")) == (key, option, note)
    assert (answer["source"], answer["via"], answer["device"]) == (
        "board",
        "door",
        "phone",
    )
    record = tasks.read(where.state, slug)
    live = Session(live=True, since=MOMENT, id="session-1")
    assert rows_of(record, live) == []
    unanswered = tuple(replace(one, answer=None) for one in record.task.questions)
    before = replace(record, task=replace(record.task, questions=unanswered))
    assert len(rows_of(before, live)) == 1


def rows_of(record: Record, live: Session) -> list[Row]:
    """The rows of what waits for the owner of the task of `record`."""
    found = waiting.rows(
        (Look(record=record, session=live),),
        away=False,
        now=MOMENT + timedelta(hours=1),
    )
    return [row for row in found if row.task == record.task.slug]
