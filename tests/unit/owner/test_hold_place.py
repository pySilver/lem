"""The place of the question of an owner's hold on a request or an order, fixed by the write that
puts it (criterion 1 of `docs/plans/2026-12-05-one-question-one-place.md`, "now or later"; task 1):
put in a talk, it waits in the task's session, and the board's server sends no message for it,
also after "busy"; put while the task goes alone, its message goes to the Inbox, and a later word
does not take it back."""

import json
import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import source
from lem.app.tasks import shape
from lem.kernel import paths
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.model.task.read import ORDER_WAIT, Queue
from lem.records.busy import Busy
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Wait
    from lem.records.busy import Said
    from lem.store.places import Workspace

SLUG = "gift-note"
SHAPE = Shape(type="fix", why="the note is lost", track="small")
QUESTION = "I read this as a fix for the fast track. Fast track? (y/n)"
EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
NINE = EIGHT + timedelta(hours=1)
TEN = EIGHT + timedelta(hours=2)


def said(word: Said, at: datetime) -> Busy:
    """The owner's `word` on the machine, said at `at`, as `busy.json` keeps it."""
    heard = Busy(word=word, at=at, machine="macbook")
    busy_file.said(paths.home(os.environ), heard)
    return heard


def read_with(where: Workspace, queue: Queue) -> OwnerHold:
    """`lem task read` of the task with `queue`, and the owner's hold it put."""
    shape.shaped(where.checkout, SLUG, SHAPE, queue)
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    return hold


def message_of(where: Workspace, word: Busy | None) -> Wait | None:
    """What the board's server sends for the task's wait at its next look, with the owner's
    word `word` on the machine: None for no message."""
    look = Look(record=read(where, SLUG), busy=word)
    later = TEN + timedelta(minutes=5)
    (row,) = waiting.rows((look,), now=later)
    assert row.kind == "held"
    facts = source.RowFacts(row=row, look=look, claude=None, now=later)
    return source.wait_of(facts)


def test_a_request_hold_of_a_talk_makes_no_message_also_after_busy(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    hold = read_with(where, Queue(wait="request", question=QUESTION))
    assert (hold.on, hold.place) == ("request", "session")
    assert message_of(where, None) is None
    assert message_of(where, said("busy", NINE)) is None


def test_an_order_hold_put_after_go_alone_keeps_its_message(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping", mode="alone", mode_since=EIGHT)
    hold = read_with(where, Queue(order="after the other one"))
    assert (hold.on, hold.line, hold.place) == ("order", ORDER_WAIT, "inbox")
    assert message_of(where, None) is not None


def test_an_order_hold_put_alone_keeps_its_message_after_back_and_busy_again(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    said("busy", EIGHT)
    hold = read_with(where, Queue(order="after the other one"))
    assert hold.place == "inbox"
    back = said("back", NINE)
    assert message_of(where, back) is not None
    again = said("busy", TEN)
    assert message_of(where, again) is not None
    assert read(where, SLUG).task.hold == hold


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
    assert message_of(where, None) is not None
    tasks.update(where.state, SLUG, lambda record: record, read(where, SLUG).revision)
    written = json.loads(path.read_text(encoding="utf-8"))["task"]["hold"]
    assert written == old
    assert msgspec.json.decode(json.dumps(written), type=OwnerHold) == hold
