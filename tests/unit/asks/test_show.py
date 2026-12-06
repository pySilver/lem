"""`lem ask show`: the owner's replies that no `took` handled, each ask with no receipt sent as the
session that runs it, and the waits that no ask carries, those of the release before among them
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "His reply when the session that asked is
gone" and "A wait from the release before"; the two-release rule of AGENTS.md)."""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import record
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.model.asks import kept
from lem.model.task.release import BEFORE
from lem.records.asks import CriteriaWait
from lem.store import places
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


# The task of `checkout` waits for one more fact of the owner's, no talk, so each ask it puts goes
# to its Inbox thread (`world.inbox_task`); a case of a talk makes its own task.


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def put_line(checkout: Path, fake: FakePlannotator, folder: Path, name: str) -> str:
    """A line ask put by the session: its id."""
    path = world.ask_file(folder, world.LINE_ASK, name)
    return world.put_ask(checkout, fake, path).ask


def test_a_task_with_no_ask_reads_no_inbox_and_lists_the_interview_that_waits(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "talk")
    world.task(checkout)
    shown = world.show_asks(checkout, FakePlannotator(inbox_runs=False))
    assert (shown.asks, shown.sent, shown.replies) == ((), (), ())
    ((wait),) = shown.waits
    assert (wait.kind, wait.words) == ("interview", world.INTERVIEW.line)


def test_the_owners_replies_that_no_took_handled_are_listed_by_their_ids(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    first = put_line(checkout, fake, tmp_path / "session", "first.md")
    asks = world.read(checkout).task.asks
    receipt = asks[0].receipt
    assert receipt is not None
    early = fake.owner_reply(receipt.thread_id, "Yes", reply_to=receipt.message_id)
    second = put_line(checkout, fake, tmp_path / "session", "second.md")
    late = fake.owner_reply(receipt.thread_id, "No, keep it", reply_to=None)
    shown = world.show_asks(checkout, fake)
    assert [(one.id, one.body, one.asks) for one in shown.replies] == [
        (early, "Yes", (first,)),
        (late, "No, keep it", (first, second)),
    ]
    assert shown.waits == ()
    handled = replace(world.read(checkout).task.asks[0], handled=(early, late))
    updated(checkout / places.STATE, world.SLUG, lambda one: kept.kept(one, handled))
    again = world.show_asks(checkout, fake)
    assert [(one.id, one.asks) for one in again.replies] == [(late, (second,))]


def test_an_open_ask_with_no_inbox_is_refused_with_the_fix_of_lem_doctor(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    put_line(checkout, fake, tmp_path / "session", "first.md")
    with pytest.raises(Refusal) as refused:
        world.show_asks(checkout, FakePlannotator(inbox_runs=False))
    assert refused.value.code == "plannotator-no-inbox"
    assert "lem doctor" in refused.value.fix


CRITERIA_QUESTION = {
    "id": f"criterion:{world.SLUG}:20260101T090000Z",
    "topic": "criterion",
    "question": "Approve the criteria?",
    "options": ["yes", "no"],
    "digest": "abc123def456",
    "asked": "2026-01-01T09:00:00Z",
}
CARD = {
    "id": "card:p1",
    "topic": "card",
    "question": "Keep the empty cell?",
    "options": ["Keep", "Drop"],
    "note": "The export of 2026-12-03 has one.",
    "digest": "d1",
    "asked": "2026-12-03T10:00:00Z",
    "meanwhile": "Only this waits for the answer: the export. The rest does not wait.",
    "undo": "Drop the empty cell again.",
    "irreversible": "it deletes the export of yesterday",
}


def old_record(checkout: Path) -> dict[str, object]:
    """A task's record as the release before writes it: no `asks`, an open card question and
    the criteria's wait with its question; written to the task's file as JSON."""
    made = record(world.SLUG, status="shaping", hold=world.CRITERIA)
    old = msgspec.to_builtins(made)
    old["release"] = BEFORE
    old["task"] |= {"questions": [CRITERIA_QUESTION, CARD]}
    folder = world.folder_of(checkout)
    folder.mkdir(parents=True)
    (folder / "task.json").write_text(json.dumps(old), encoding="utf-8")
    return old


def written(checkout: Path) -> dict[str, object]:
    """The task's file as the new code wrote it."""
    return json.loads((world.folder_of(checkout) / "task.json").read_text())


def test_a_record_of_the_release_before_reads_its_waits_show_and_keeps_each_old_key(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    old = old_record(checkout)
    shown = world.show_asks(checkout, FakePlannotator(inbox_runs=False))
    assert [(one.kind, one.question, one.options) for one in shown.waits] == [
        ("criteria", CRITERIA_QUESTION["id"], ("yes", "no")),
        ("card", "card:p1", ("Keep", "Drop")),
    ]
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(checkout, fake, path, replaces="card:p1")
    new = written(checkout)
    task = new["task"]
    assert isinstance(task, dict)
    old_task = old["task"]
    assert isinstance(old_task, dict)
    for key, value in old_task.items():
        assert task[key] == value, key
    assert set(old) <= set(new)
    assert [ask["replaces"] for ask in task["asks"]] == ["card:p1"]
    after = world.show_asks(checkout, fake)
    assert [one.kind for one in after.waits] == ["criteria"]


def test_an_ask_bound_to_the_criterias_wait_carries_it_and_one_of_another_wait_does_not(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, hold=world.CRITERIA)
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(checkout, fake, path)
    shown = world.show_asks(checkout, fake)
    (wait,) = shown.waits
    assert (wait.kind, wait.question) == ("criteria", CRITERIA_QUESTION["id"])

    def bound(to: str) -> Record:
        ask = world.read(checkout).task.asks[0]
        criteria = CriteriaWait(question=to, shown="abc")
        updated(
            checkout / places.STATE,
            world.SLUG,
            lambda one: kept.kept(one, replace(ask, criteria=criteria)),
        )
        return world.read(checkout)

    bound("criterion:another-wait")
    assert [one.kind for one in world.show_asks(checkout, fake).waits] == ["criteria"]
    bound(str(CRITERIA_QUESTION["id"]))
    assert world.show_asks(checkout, fake).waits == ()
