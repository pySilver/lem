"""The place of the question of an owner's hold on a request or an order, fixed by the write that
puts it (criterion 1 of `docs/plans/2026-12-05-one-question-one-place.md`, "now or later"; task 1):
put in a talk, it waits in the task's session, and the board's server sends no message for it.
A task that runs without the owner puts no such hold (criterion 2 of
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`); one the release before put
keeps its message."""

import json
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.addons.inbox import source
from lem.app.tasks import shape
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.model.task.read import ORDER_WAIT, Queue
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import places, tasks
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Wait
    from lem.store.places import Workspace

SLUG = "gift-note"
SHAPE = Shape(type="fix", why="the note is lost", track="small")
QUESTION = "I read this as a fix for the fast track. Fast track? (y/n)"
EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
TEN = EIGHT + timedelta(hours=2)


def read_with(where: Workspace, queue: Queue) -> OwnerHold:
    """`lem task read` of the task with `queue`, and the owner's hold it put."""
    shape.shaped(where.checkout, SLUG, SHAPE, queue)
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    return hold


def message_of(where: Workspace) -> Wait | None:
    """What the board's server sends for the task's wait at its next look: None for no
    message."""
    look = Look(record=read(where, SLUG))
    later = TEN + timedelta(minutes=5)
    (row,) = waiting.rows((look,), now=later)
    assert row.kind == "held"
    facts = source.RowFacts(row=row, look=look, claude=None, now=later)
    return source.wait_of(facts)


def test_a_request_hold_of_a_talk_makes_no_message(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    hold = read_with(where, Queue(wait="request", question=QUESTION))
    assert (hold.on, hold.place) == ("request", "session")
    assert message_of(where) is None


# The ways a task runs without the owner: the key `--auto`, a night's open, and his "go alone"
# of the release before.
KEYED = {"autonomous": True, "mode": "alone", "mode_since": EIGHT}
NIGHTS = {**KEYED, "night": EIGHT.date()}
WENT_ALONE = {"mode": "alone", "mode_since": TEN}


@pytest.mark.parametrize(
    "way", [KEYED, NIGHTS, WENT_ALONE], ids=["auto", "night", "go-alone"]
)
@pytest.mark.parametrize(
    "queue",
    [Queue(wait="request", question=QUESTION), Queue(order="after the other one")],
    ids=["request", "order"],
)
def test_criterion_2_a_task_without_the_owner_puts_no_request_or_order_hold(
    tmp_path: Path, way: dict[str, object], queue: Queue
) -> None:
    """Criterion 2 of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`: an
    autonomous task asks the owner nothing, so a read with `--wait request`, or with `--order`
    and no `--after`, is refused and puts no hold his Inbox would get (decision 24: an order that
    fits no task is read with no order and logged)."""
    where = workspace(tmp_path)
    before = made(where, SLUG, status="shaping", **way)
    with pytest.raises(Refusal) as caught:
        shape.shaped(where.checkout, SLUG, SHAPE, queue)
    assert caught.value.code == "autonomous"
    assert f"lem decisions log {SLUG} --by lem" in caught.value.fix
    after = read(where, SLUG)
    assert after.task.hold is None
    assert after.revision == before.revision


def test_an_order_with_no_task_is_read_with_no_order_in_an_autonomous_task(
    tmp_path: Path,
) -> None:
    """Decision 24: the read of an autonomous task whose order fits no task takes no order, and
    nothing waits for the owner."""
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping", **KEYED)
    shape.shaped(where.checkout, SLUG, SHAPE, Queue())
    after = read(where, SLUG).task
    assert (after.hold, after.order, after.status) == (None, None, "shaping")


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
