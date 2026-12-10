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
from lem.app.sessions import opening
from lem.app.sessions.here import Here
from lem.app.tasks import shape, start
from lem.board.duties import queue
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.model.task.read import Queue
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
