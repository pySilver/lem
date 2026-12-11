"""A task that runs without the owner, queued after a task he drops: no row of his and no note
in his Inbox, the board's server gives it its turn and its session opens, its start names the session's decision and
his word nowhere, and its read again lifts the dropped task
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 2; review 1 of its
second landing, must-fix 1)."""

from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT, record
from lem.app.sessions import first_line as other_session
from lem.app.sessions import opening
from lem.app.sessions.here import Here
from lem.app.tasks import shape, start
from lem.board.duties import queue
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.model.task import first_without
from lem.model.task.read import Queue
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import places
from unit.owner.looked import look
from unit.sessions.terminal import with_caller
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Status

SLUG = "export-the-notes-in-order"
BEFORE = "gift-note-in-export"
SHAPE = Shape(type="feat", why="the notes in order", track="full", then="interview")
# The recorded word of a task on Lem 0.4.26.
AUTONOMOUS = {"mode": "alone", "mode_since": MOMENT}


def test_an_autonomous_task_after_a_dropped_task_is_no_row_of_the_owners() -> None:
    dropped = look(BEFORE, status="dropped")
    alone = look(SLUG, status="queued", after=(BEFORE,), **AUTONOMOUS)
    assert waiting.rows((dropped, alone), now=MOMENT) == ()
    with_him = look(SLUG, status="queued", after=(BEFORE,))
    (row,) = waiting.rows((dropped, with_him), now=MOMENT)
    assert (row.kind, row.after) == ("after_dropped", (BEFORE,))


@pytest.mark.parametrize(
    ("status", "fields", "turn"),
    [
        ("dropped", AUTONOMOUS, True),
        ("dropped", {}, False),
        ("building", AUTONOMOUS, False),
        ("landed", {}, True),
    ],
)
def test_the_board_gives_an_autonomous_task_its_turn_when_the_task_before_it_drops(
    status: Status, fields: dict[str, object], *, turn: bool
) -> None:
    queued = record(SLUG, after=(BEFORE,), **fields)
    assert queue.turn(queued, (record(BEFORE, status=status),)) is turn


def test_its_start_names_the_sessions_decision_and_no_word_of_the_owners(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, BEFORE, status="dropped")
    made(where, SLUG, after=(BEFORE,), **AUTONOMOUS)
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert refused.value.code == "after-dropped-decide"
    assert f"lem decisions log {SLUG} --by lem" in refused.value.fix
    assert f"lem task read {SLUG} again with no --after" in refused.value.fix
    assert "HIS WORDS" not in refused.value.fix
    assert "start" not in refused.value.why


def test_it_waits_first_for_a_task_before_it_that_still_runs(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, BEFORE, status="dropped")
    made(where, "gift-note-on-invoice", status="building")
    made(where, SLUG, after=(BEFORE, "gift-note-on-invoice"), **AUTONOMOUS)
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert refused.value.code == "queued"


@pytest.mark.parametrize("order", [None, "after the gift note in the export"])
def test_its_read_again_lifts_the_dropped_task_with_no_word_of_the_owners(
    tmp_path: Path, order: str | None
) -> None:
    where = workspace(tmp_path)
    made(where, BEFORE, status="dropped")
    made(where, SLUG, after=(BEFORE,), order=order, **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue())
    task = read(where, SLUG).task
    assert (task.status, task.after, task.hold) == ("shaping", (), None)


@pytest.mark.parametrize("old_runs", [False, True])
def test_its_read_again_keeps_the_order_only_for_a_dependency_it_still_covers(
    tmp_path: Path,
    *,
    old_runs: bool,
) -> None:
    where = workspace(tmp_path)
    remaining = "gift-note-on-invoice"
    new = "load-rates"
    made(where, BEFORE, status="dropped")
    made(where, remaining, status="building")
    made(where, new, status="building")
    original = (BEFORE, remaining) if old_runs else (BEFORE,)
    active = (remaining, new) if old_runs else (new,)
    order = "after the gift note work"
    made(where, SLUG, after=original, order=order, **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(after=active))
    assert read(where, SLUG).task.order == (order if old_runs else None)
    if not old_runs:
        shape.shaped(where.checkout, SLUG, SHAPE, Queue())
        assert read(where, SLUG).task.after == ()


def test_an_autonomous_feature_goes_on_after_its_session_decides_a_dropped_part(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, BEFORE, status="dropped", part_of=SLUG)
    made(where, "gift-note-on-invoice", status="landed", part_of=SLUG)
    parts = (BEFORE, "gift-note-on-invoice")
    made(where, SLUG, after=parts, **AUTONOMOUS)
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert refused.value.code == "after-dropped-decide"
    shape.shaped(where.checkout, SLUG, SHAPE, Queue())
    task = read(where, SLUG).task
    assert (task.status, task.after, task.hold) == ("shaping", parts, None)
    assert start.may(tmp_path, SLUG).slug == SLUG


def test_its_session_opens_to_decide_the_dropped_task_it_waited_for(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    git = ModelGit(checkout=tmp_path)
    ports = fake_ports(git, LocalForge(remote=git), with_caller(), None)
    here = Here(where=places.workspace(tmp_path), ports=ports, caller="S-MINE")
    made(where, BEFORE, status="dropped")
    made(where, SLUG, after=(BEFORE,), lead="builder", **AUTONOMOUS)
    assert opening.open_session(here, SLUG, "queue", None, MOMENT).phase == "build"


# The owner's order of criteria 1 to 4 of `docs/plans/2026-12-10-after-order-asks-which-task.md`,
# whose name fits no task Lem has, and the two tasks of criterion 5.
ORDER = "after export-notes lands"
OTHER = "gift-note-on-invoice"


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


def test_the_session_he_typed_in_says_no_line_while_the_order_waits_for_him(
    tmp_path: Path,
) -> None:
    """Criterion 4: while the order waits for the owner, the session where he typed the request
    says no first line, and says why."""
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping", **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(order=ORDER))
    found = other_session.ended(read(where, SLUG).task)
    assert found is not None
    assert found.say is None
    assert found.why is not None
    assert "waits for the owner's order" in found.why


def test_his_answer_at_the_open_queues_the_task_after_the_task_he_named(
    tmp_path: Path,
) -> None:
    """Criterion 2: the task's read with `--after` the task he named at the open, and his
    order, queues it after that task and keeps his order, and each first line names that
    task."""
    where = workspace(tmp_path)
    made(where, BEFORE, status="building")
    made(where, SLUG, status="shaping", **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(after=(BEFORE,), order=ORDER))
    task = read(where, SLUG).task
    assert (task.status, task.after, task.order, task.hold) == (
        "queued",
        (BEFORE,),
        ORDER,
        None,
    )
    assert task.shape is not None
    assert task.shape.first_line is not None
    assert f"It waits for {BEFORE}" in task.shape.first_line
    line = other_session.line_of(task)
    assert f"It waits for {BEFORE}, and starts when that task lands" in line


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


def test_his_no_order_lets_the_task_go_on_with_no_wait(tmp_path: Path) -> None:
    """Criterion 4, his reply "no order": the read again with no `--order`, which lifts the
    hold."""
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping", **AUTONOMOUS)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue(order=ORDER))
    shape.shaped(where.checkout, SLUG, SHAPE, Queue())
    task = read(where, SLUG).task
    assert (task.status, task.after, task.order, task.hold) == (
        "shaping",
        (),
        None,
        None,
    )


def test_the_one_question_of_a_read_stays_refused(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping", **AUTONOMOUS)
    asked = Queue(wait="request", question="A fix for the fast track? (y/n)")
    with pytest.raises(Refusal) as refused:
        shape.shaped(where.checkout, SLUG, SHAPE, asked)
    assert refused.value.code == "autonomous"
    assert read(where, SLUG).task.hold is None


def test_a_read_after_two_tasks_names_both_in_each_first_line(tmp_path: Path) -> None:
    """Criterion 5: a task queued after each task his order fits names both in its own first
    line and in the line of the session where he typed the request."""
    where = workspace(tmp_path)
    made(where, BEFORE, status="building")
    made(where, OTHER, status="building")
    made(where, SLUG, status="shaping", autonomous=True, **AUTONOMOUS)
    both = Queue(after=(BEFORE, OTHER), order=f"after {BEFORE} and {OTHER} land")
    shape.shaped(where.checkout, SLUG, SHAPE, both)
    task = read(where, SLUG).task
    assert task.shape is not None
    assert task.shape.first_line is not None
    named = f"It waits for {BEFORE} and {OTHER}"
    assert named in task.shape.first_line
    line = other_session.line_of(task)
    assert f'{SLUG} · feat: "{task.ask}". Standard track: the notes in order. ' in line
    assert f"{named}, and starts when each of them lands or is answered." in line
    assert line.endswith(first_without.AUTONOMOUS)
