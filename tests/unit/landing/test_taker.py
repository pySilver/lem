"""Who takes the due step of a landing (`model/landing/taker.py`): each step of the landing with
its actor, from records the fakes build and the step `phases.due` gives; a parked task's step is
nobody's; and `lem land next` prints the actor beside the step, and waits for a parked task."""

from typing import TYPE_CHECKING, Any
from unittest.mock import Mock

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import frame
from lem.app.landing import next as next_step
from lem.app.tasks import park, resume
from lem.kernel.errors import Refusal
from lem.model.landing import phases, taker
from lem.model.landing.merge_standing import digest_of
from lem.model.landing.world import Due, Rules
from lem.records.holds import Parked
from lem.records.landing.merge import Cleaned
from lem.records.landing.propose import Standing
from lem.records.tickets import Ticket
from lem.store import tasks
from unit.landing.merges import INTENT, alone, facing, opened
from unit.landing.worlds import (
    MERGED,
    MOMENT,
    OPENED,
    PREPARED,
    SEEN,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.model.landing.world import Actor, World
    from lem.records.record import Record

NONE = taker.Facts()
LANDED = {**OPENED, "phase": "merged", "merged": MERGED}


def actor(record: Record, found: World | None = None) -> tuple[str, Actor | None]:
    """The due step of the record in the world `found` (the record alone when it decides),
    and who takes it."""
    due = phases.settled(record) or phases.due(record, found or world())
    return due.step, taker.actor(record, due, NONE)


def standing() -> Record:
    """An open task whose owner's merge stands for the proposed tip."""
    record = alone()
    proposed = record.landing.proposed if record.landing else None
    assert proposed is not None
    digest = digest_of(proposed.reasons, proposed.contract)
    kept = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    return alone(standing=kept)


def ticketed(record: Record) -> Record:
    """The record with a tracker ticket."""
    ticket = Ticket(tracker="linear", id="ENG-1")
    return replace(record, task=replace(record.task, ticket=ticket))


@pytest.mark.parametrize(
    ("record", "found", "expected"),
    [
        (task("ready"), None, ("start", "session")),
        (task(**{**PREPARED, "based": None}), None, ("base", "session")),
        (task(**{**PREPARED, "checked": None}), None, ("checks", "session")),
        (task(**{**PREPARED, "reviews": ()}), None, ("read", "session")),
        (task(**{**PREPARED, "filed": ()}), None, ("file", "session")),
        (task(**PREPARED), None, ("propose", "session")),
        (task("open", **OPENED), facing(), ("merge-review", "session")),
        (opened(), facing(), ("merge", "server")),
        (standing(), facing(), ("merge", "server")),
        (opened(intent=INTENT), facing(), ("merge", "session")),
        (
            opened(),
            facing(rules=Rules(base="main", land="owner", commands=("true",))),
            ("merge", "owner"),
        ),
        (
            task("landing", **{**PREPARED, "pull": OPENED["pull"]}),
            facing(pull=replace(SEEN, state="merged")),
            ("merged", "server"),
        ),
        (task("open", **LANDED), None, ("merged", "server")),
        (task("landed", **LANDED), None, ("clean", "server")),
        (ticketed(task("landed", **LANDED)), None, ("clean", "session")),
        (task("dropped", **OPENED), None, ("clean", "session")),
        (task("landed", **{**LANDED, "phase": "ended"}), None, ("done", None)),
        (task("building"), None, ("none", None)),
    ],
    ids=[
        "start",
        "base",
        "checks",
        "read",
        "file",
        "propose",
        "merge-review",
        "merge by the merge agent's read",
        "merge that the owner's word stands for",
        "merge whose call on record the session reconciles",
        "merge that waits for the owner",
        "merged while a round runs",
        "merged",
        "clean",
        "clean of a task with a ticket",
        "clean of a dropped task",
        "done",
        "none",
    ],
)
def test_each_step_of_a_landing_has_its_actor(
    record: Record, found: World | None, expected: tuple[str, Actor | None]
) -> None:
    assert actor(record, found) == expected


def test_a_gap_a_polish_pass_and_a_wait_have_their_actors() -> None:
    record = task("open", **OPENED)
    assert taker.actor(record, Due(step="gap", why="w"), NONE) == "session"
    assert taker.actor(record, Due(step="polish", why="w"), NONE) == "session"
    assert taker.actor(record, Due(step="wait", why="w"), NONE) is None


def test_the_cleanup_of_a_feature_or_a_part_is_its_sessions() -> None:
    landed = task("landed", **LANDED)
    due = phases.settled(landed)
    assert taker.actor(landed, due, taker.Facts(feature=True)) == "session"
    part = replace(landed, task=replace(landed.task, part_of="the-feature"))
    assert taker.actor(part, due, NONE) == "session"


def test_a_landing_that_prepares_whose_step_only_the_world_names_is_the_sessions() -> (
    None
):
    assert taker.actor(task(**PREPARED), None, NONE) == "session"


@pytest.mark.parametrize(
    "record",
    [task("ready"), task(**PREPARED), opened(), task("landed", **LANDED)],
    ids=["ready", "landing", "open", "landed"],
)
def test_a_parked_task_has_its_due_step_and_nobody_takes_it(record: Record) -> None:
    held = Parked(since=MOMENT, words="the owner holds it")
    parked = replace(record, task=replace(record.task, hold=held))
    assert taker.actor(parked, None, NONE) is None
    due = phases.settled(record) or phases.due(record, facing())
    assert taker.actor(parked, due, NONE) is None
    assert taker.actor(record, due, NONE) is not None


def next_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, record: Record
) -> dict[str, Any]:
    """What `lem land next` prints for the task of `record`, in the world `facing()`."""
    where = workspace(tmp_path)
    made = tasks.create(where.state, record)
    monkeypatch.setattr(frame, "bound", Mock())
    monkeypatch.setattr(next_step, "gather", lambda *args, **kwargs: facing())
    return printed_of(next_step.due_now(where.checkout, made.task.slug))


def printed_of(said: Envelope) -> dict[str, Any]:
    """The envelope as `lem` prints it."""
    printed = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(printed, dict)
    return printed


def test_lem_land_next_prints_who_takes_the_step_beside_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    printed = next_of(tmp_path, monkeypatch, opened())
    result = printed["result"]
    assert isinstance(result, dict)
    assert (result["step"], result["by"], result["actor"]) == (
        "merge",
        "merger",
        "server",
    )


def test_lem_land_next_of_a_landed_task_says_the_server_cleans_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    printed = next_of(tmp_path, monkeypatch, task("landed", **LANDED))
    result = printed["result"]
    assert isinstance(result, dict)
    assert (result["step"], result["actor"]) == ("clean", "server")


def test_lem_land_next_of_a_parked_task_waits_and_a_resume_gives_the_step_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    record = task("open", **OPENED)
    printed = next_of(tmp_path, monkeypatch, record)
    result = printed["result"]
    assert isinstance(result, dict)
    assert (result["step"], result["actor"]) == ("merge-review", "session")
    slug = record.task.slug
    park.parked(tmp_path, slug, "the owner holds it for a day")
    held = printed_of(next_step.due_now(tmp_path, slug))
    assert "actor" not in held["result"]
    assert held["next"]["do"] == "wait"
    assert "lem task resume" in held["next"]["why"]
    resume.resumed(tmp_path, slug)
    back = printed_of(next_step.due_now(tmp_path, slug))
    assert (back["result"]["step"], back["result"]["actor"]) == (
        "merge-review",
        "session",
    )


@pytest.mark.parametrize(
    "record",
    [task("ready"), task(**PREPARED), task("open", **OPENED), task("landed", **LANDED)],
    ids=["ready", "landing", "open", "landed"],
)
def test_a_landing_is_held_on_the_record_and_released_in_each_of_its_states(
    tmp_path: Path, record: Record
) -> None:
    where = workspace(tmp_path)
    made = tasks.create(where.state, record)
    slug = made.task.slug
    park.parked(tmp_path, slug, "the owner holds it")
    held = tasks.read(where.state, slug).task
    assert (held.status, isinstance(held.hold, Parked)) == (record.task.status, True)
    assert isinstance(held.hold, Parked)
    assert held.hold.words == "the owner holds it"
    resume.resumed(tmp_path, slug)
    back = tasks.read(where.state, slug).task
    assert (back.status, back.hold) == (record.task.status, None)


def test_a_landed_task_whose_cleanup_ran_is_not_parked(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    cleaned = Cleaned(
        worktree_gone=True, branch_gone=True, forge_branch_gone=True, at=MOMENT
    )
    ended = task("landed", **{**LANDED, "phase": "ended", "cleaned": cleaned})
    made = tasks.create(where.state, ended)
    with pytest.raises(Refusal) as refused:
        park.parked(tmp_path, made.task.slug, "later")
    assert refused.value.code == "park"
