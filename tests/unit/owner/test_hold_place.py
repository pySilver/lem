"""The place of the question of an owner's hold on a request or an order, fixed by the write that
puts it (criterion 1 of `docs/plans/2026-12-05-one-question-one-place.md`, "now or later"; task 1):
put in a talk, it waits in the task's session, and the board's server sends no message for it.
A task that runs without the owner puts no hold on a request, nor a night's task on an order
(criterion 2 of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`); another task
that runs without him holds on his order that names no task Lem has, and that hold's question goes
to his Inbox (criterion 4 of `docs/plans/2026-12-10-after-order-asks-which-task.md`). A hold the
release before put keeps its message."""

import json
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import source
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.model.task.read import ORDER_WAIT
from lem.records.holds import OwnerHold
from lem.store import places, tasks
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Wait
    from lem.store.places import Workspace

SLUG = "gift-note"
EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
TEN = EIGHT + timedelta(hours=2)


def facts_of(where: Workspace) -> source.RowFacts:
    """The task's one wait at the board's next look, beside its task."""
    look = Look(record=read(where, SLUG))
    later = TEN + timedelta(minutes=5)
    (row,) = waiting.rows((look,), now=later)
    assert row.kind == "held"
    return source.RowFacts(row=row, look=look, claude=None, now=later)


def message_of(where: Workspace) -> Wait | None:
    """What the board's server sends for the task's wait at its next look: None for no
    message."""
    return source.wait_of(facts_of(where))


def test_a_hold_of_the_release_before_keeps_its_message_and_each_old_key(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    path = places.task_folder(where.state, SLUG) / tasks.RECORD
    raw = json.loads(path.read_text(encoding="utf-8"))
    old = {
        "kind": "owner",
        "on": "order",
        "line": ORDER_WAIT,
        "since": "2026-12-05T08:00:00Z",
    }
    raw["task"]["hold"] = old
    path.write_text(json.dumps(raw), encoding="utf-8")
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert hold.place == "inbox"
    assert message_of(where) is not None
    tasks.update(where.state, SLUG, lambda record: record, read(where, SLUG).revision)
    written = json.loads(path.read_text(encoding="utf-8"))["task"]["hold"]
    assert written == old
    assert msgspec.json.decode(json.dumps(written), type=OwnerHold) == hold
