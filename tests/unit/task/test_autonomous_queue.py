"""A task that runs without the owner, queued after a task he drops and a task that still runs:
its start waits first for the task that runs
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 2; review 1 of its
second landing, must-fix 1). An order of his that fits no task holds it for his answer, and his
answer that names a task queues it after that task and keeps his order
(`docs/plans/2026-12-10-after-order-asks-which-task.md`, criterion 4)."""

from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT
from lem.app.sessions import first_line as other_session
from lem.app.tasks import shape, start
from lem.kernel.errors import Refusal
from lem.model.task.read import Queue
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path


SLUG = "export-the-notes-in-order"
BEFORE = "gift-note-in-export"
SHAPE = Shape(type="feat", why="the notes in order", track="full", then="interview")
# The recorded word of a task on Lem 0.4.26.
AUTONOMOUS = {"mode": "alone", "mode_since": MOMENT}


def test_it_waits_first_for_a_task_before_it_that_still_runs(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, BEFORE, status="dropped")
    made(where, "gift-note-on-invoice", status="building")
    made(where, SLUG, after=(BEFORE, "gift-note-on-invoice"), **AUTONOMOUS)
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert refused.value.code == "queued"


# The owner's order of criteria 1 to 4 of `docs/plans/2026-12-10-after-order-asks-which-task.md`,
# whose name fits no task Lem has.
ORDER = "after export-notes lands"


def test_an_order_that_fits_no_task_holds_the_task_for_the_owners_answer(
    tmp_path: Path,
) -> None:
    """Criterion 4: the read with `--order` and no `--after` holds a task that runs without the
    owner for his answer in his Inbox, and moves it nowhere past `shaping`."""
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping", **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(order=ORDER))
    task = read(where, SLUG).task
    assert isinstance(task.hold, OwnerHold)
    assert (task.hold.on, task.hold.place) == ("order", "inbox")
    assert (task.status, task.after, task.order) == ("shaping", (), ORDER)


def test_his_answer_that_names_a_task_queues_it_and_keeps_his_order(
    tmp_path: Path,
) -> None:
    """Criterion 4, his reply that names a task: the read again with `--after` the task he
    named, and the same `--order`, lifts the hold, queues the task after that task and keeps
    his order; his first line in the session where he typed the request names that task."""
    where = workspace(tmp_path)
    made(where, BEFORE, status="building")
    made(where, SLUG, status="shaping", **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(order=ORDER))
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(after=(BEFORE,), order=ORDER))
    task = read(where, SLUG).task
    assert (task.status, task.after, task.order, task.hold) == (
        "queued",
        (BEFORE,),
        ORDER,
        None,
    )
    line = other_session.line_of(task)
    assert f"It waits for {BEFORE}, and starts when that task lands" in line
