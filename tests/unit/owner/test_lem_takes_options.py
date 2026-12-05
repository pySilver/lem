"""Lem takes the options of a task that goes alone (`docs/plans/2026-12-05-go-alone-and-the-count-of-
waits.md`, criteria 1, 3, 4 and 7, task 2): `lem ask put` sends nothing and logs each recommended
option as a decision of Lem's, with the owner's merge mark; the criteria's ask stays off his Inbox
but under "busy" for a request somebody else wrote; a pick taken after the pull request opened is
edited into its text at once, and the merge agent's call waits while that text waits; and the
breaker still stops the task and asks him."""

import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.plannotator import FakePlannotator
from fakes.ports import fake_ports
from fakes.records import record as fake_record
from lem.addons.inbox import source
from lem.addons.inbox.prepare import prepare as draft
from lem.app.asks import criteria_put, put, put_alone, recorded
from lem.app.landing import merge_picks, text_now
from lem.app.landing import world as landing_world
from lem.app.sessions.here import Here
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.model.decisions import breaker, log, marks
from lem.model.owner import merge_calls, waiting
from lem.model.owner.looks import Look, Session
from lem.ports.faults import Unanswered
from lem.ports.forge_facts import Pull
from lem.records.busy import Busy
from lem.records.decisions import Breaker, Taken
from lem.records.holds import BreakerHold
from lem.records.task import Shape
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.asks import world as asks
from unit.landing.merges import facing, opened
from unit.landing.worlds import BRANCH, SEEN, TIP
from unit.owner import alone_world
from unit.owner.alone_world import MORNING, SLUG, World

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
CELL = "Keep an empty cell for a missing note?"
# Criterion 1's question and one more, each with its recommended option.
CHOSEN = """# Two more questions

:::question
Keep an empty cell for a missing note?

- [ ] Yes
- [ ] No

Recommended: Yes
:::

:::question-multi
Which columns does the export keep?

- [ ] Date
- [ ] Title
- [ ] Body

Recommended: Date and Title
:::
"""
BODY = """## Summary

The export of notes in order.

## Decisions of the build

none

## Checks

- passed
"""


def home() -> Path:
    return paths.home(os.environ)


def busy() -> None:
    """His "busy" on the machine, said at eight."""
    said = msgspec.convert({"word": "busy", "at": EIGHT, "machine": "macbook"}, Busy)
    busy_file.said(home(), said)


def takens(record: Record) -> list[Taken]:
    return [one for one in record.task.decisions if isinstance(one, Taken)]


def put_file(world: World, text: str) -> put.Put | put_alone.Took:
    path = asks.ask_file(world.checkout.parent / "session", text)
    asked = recorded.Asked(path=path, claude=asks.SESSION)
    return put.put(world.checkout, SLUG, asked, world.inbox)


@pytest.fixture
def world(tmp_path: Path) -> World:
    """Criterion 1's task in its interview, with nothing in the owner's Inbox yet."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    return found


# ---- criterion 1: lem ask put in a task that goes alone ----


def test_a_put_in_a_task_that_went_alone_sends_nothing_and_logs_each_pick_by_lem(
    world: World,
) -> None:
    world.said("alone")
    sent = len(world.inbox.messages)
    took = put_file(world, CHOSEN)
    assert isinstance(took, put_alone.Took)
    assert len(world.inbox.messages) == sent
    record = world.read()
    assert record.task.asks == ()
    picks = [
        (one.what, one.chose, one.why, one.by)
        for one in takens(record)
        if one.what != marks.REVIEW
    ]
    assert picks == [
        (CELL, "Yes", "the task goes alone", "lem"),
        (
            "Which columns does the export keep?",
            "Date and Title",
            "the task goes alone",
            "lem",
        ),
    ]
    assert [(one.number, one.chose) for one in took.picks] == [
        (1, "Yes"),
        (2, "Date and Title"),
    ]
    assert f'{CELL} "Yes" (decision' in took.say
    assert took.text_waits == ()


def test_under_busy_the_put_takes_its_picks_and_writes_the_merge_mark(
    world: World,
) -> None:
    busy()
    took = put_file(world, CHOSEN)
    assert isinstance(took, put_alone.Took)
    assert world.inbox.messages == []
    record = world.read()
    marked = [one.why for one in takens(record) if one.what == marks.REVIEW]
    assert marked == ["busy since 2026-12-05 08:00 UTC"]
    assert record.task.owner_review is not None


def test_a_question_with_no_recommended_option_refuses_the_put_before_any_write(
    world: World,
) -> None:
    world.said("alone")
    before = world.read()
    with pytest.raises(Refusal) as caught:
        put_file(world, alone_world.INTERVIEW)
    assert caught.value.code == "goes-alone-guess"
    assert "lem decisions log" in caught.value.fix
    assert "What does the file name say?" in caught.value.why
    assert world.read().task.decisions == before.task.decisions


def test_a_task_with_him_sends_its_ask_as_before(world: World) -> None:
    done = put_file(world, CHOSEN)
    assert isinstance(done, put.Put)
    assert len(world.inbox.messages) == 1
    assert takens(world.read()) == []


def test_the_criteria_ask_stays_off_his_inbox_unless_they_wait_for_his_yes(
    tmp_path: Path,
) -> None:
    checkout = asks.workspace(tmp_path / "shop")
    asks.task(checkout, mode="alone", mode_since=MORNING)
    with pytest.raises(Refusal) as caught:
        criteria_put.put(checkout, SLUG, asks.SESSION, FakePlannotator())
    assert caught.value.code == "goes-alone"
    busy()
    ticket = Shape(type="feat", why="a ticket", track="full", someone_else=True)
    asks.task(checkout, slug="from-a-ticket", shape=ticket)
    with pytest.raises(Refusal) as other:
        criteria_put.put(checkout, "from-a-ticket", asks.SESSION, FakePlannotator())
    assert other.value.code != "goes-alone"


# ---- criterion 3: a pick after the pull request opened is in its text ----


def landed(tmp_path: Path) -> tuple[places.Workspace, LocalForge, Record]:
    """A task whose pull request is open, its text `BODY` on the forge."""
    state = tmp_path / ".lem" / "state"
    where = places.Workspace(checkout=tmp_path, lem=state.parent, state=state)
    state.mkdir(parents=True)
    record = tasks.create(state, opened())
    forge = LocalForge(remote=ModelGit(checkout=tmp_path))
    forge.pulls[1] = Pull(
        number=1,
        url=SEEN.url,
        title="Fix",
        body=BODY,
        state="open",
        head=TIP,
        head_ref=BRANCH,
        base="main",
    )
    return where, forge, record


def picked(where: places.Workspace, record: Record) -> Record:
    """A pick of Lem's written after the pull request opened."""
    asked = log.Logged(what=CELL, chose="Yes", why="the task goes alone", by="lem")
    return tasks.update(
        where.state,
        record.task.slug,
        lambda now: log.logged(now, asked=asked, now=EIGHT),
        record.revision,
    )


def test_a_pick_after_the_pull_request_opened_goes_under_its_decisions_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where, forge, record = landed(tmp_path)
    seen = facing(pull=replace(SEEN, body=BODY))
    monkeypatch.setattr(landing_world, "gather", lambda *_, **__: seen)
    record = picked(where, record)
    (line,) = merge_picks.lines(record)
    ports = fake_ports(ModelGit(checkout=tmp_path), forge)
    assert text_now.edited(where, record.task.slug, ports) == ()
    body = forge.bodies[1].splitlines()
    heading = body.index("## Decisions of the build")
    assert body[heading + 2] == line
    assert "none" not in body
    after = tasks.read(where.state, record.task.slug).landing
    assert after is not None and after.proposed is not None
    assert after.proposed.text_waits is None


def test_the_merge_agents_call_waits_while_the_text_with_the_pick_waits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where, forge, record = landed(tmp_path)
    record = tasks.update(
        where.state,
        record.task.slug,
        lambda now: replace(now, task=replace(now.task, owner_review=MORNING)),
        record.revision,
    )
    assert merge_calls.calling(Look(record=record)) is not None
    seen = facing(pull=replace(SEEN, body=BODY))
    monkeypatch.setattr(landing_world, "gather", lambda *_, **__: seen)
    record = picked(where, record)
    forge.fail_edits = True
    ports = fake_ports(ModelGit(checkout=tmp_path), forge)
    (why,) = text_now.edited(where, record.task.slug, ports)
    assert "502" in why
    waits = tasks.read(where.state, record.task.slug)
    assert waits.landing is not None and waits.landing.proposed is not None
    assert waits.landing.proposed.text_waits is not None
    assert merge_calls.calling(Look(record=waits)) is None
    forge.fail_edits = False
    assert text_now.edited(where, record.task.slug, ports) == ()
    again = tasks.read(where.state, record.task.slug)
    assert merge_calls.calling(Look(record=again)) is not None


def test_a_read_of_the_forge_that_fails_leaves_the_text_waiting_and_the_call_held(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where, forge, record = landed(tmp_path)
    record = tasks.update(
        where.state,
        record.task.slug,
        lambda now: replace(now, task=replace(now.task, owner_review=MORNING)),
        record.revision,
    )
    record = picked(where, record)

    def unanswered(*_: object, **__: object) -> object:
        raise Unanswered("gh", "timed out")

    monkeypatch.setattr(landing_world, "gather", unanswered)
    ports = fake_ports(ModelGit(checkout=tmp_path), forge)
    (why,) = text_now.edited(where, record.task.slug, ports)
    assert "timed out" in why
    waits = tasks.read(where.state, record.task.slug)
    assert waits.landing is not None and waits.landing.proposed is not None
    assert waits.landing.proposed.text_waits is not None
    assert merge_calls.calling(Look(record=waits)) is None
    seen = facing(pull=replace(SEEN, body=BODY))
    monkeypatch.setattr(landing_world, "gather", lambda *_, **__: seen)
    assert text_now.edited(where, record.task.slug, ports) == ()
    (line,) = merge_picks.lines(record)
    assert line in forge.bodies[1].splitlines()
    again = tasks.read(where.state, record.task.slug)
    assert merge_calls.calling(Look(record=again)) is not None


def test_a_due_text_with_no_line_to_add_is_cleared_by_the_next_try(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where, forge, record = landed(tmp_path)
    record = tasks.update(where.state, record.task.slug, text_now.due, record.revision)
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.text_waits is not None
    seen = facing(pull=replace(SEEN, body=BODY))
    monkeypatch.setattr(landing_world, "gather", lambda *_, **__: seen)
    ports = fake_ports(ModelGit(checkout=tmp_path), forge)
    assert text_now.edited(where, record.task.slug, ports) == ()
    after = tasks.read(where.state, record.task.slug).landing
    assert after is not None and after.proposed is not None
    assert after.proposed.text_waits is None


def test_no_pull_request_on_record_edits_nothing(world: World) -> None:
    assert text_now.edited(world.reach.here.where, SLUG, world.reach.here.ports) == ()


# ---- criterion 4: the breaker still stops the task and asks him ----


@pytest.mark.parametrize("by", ["word", "busy"])
def test_a_task_that_goes_alone_and_trips_the_breaker_holds_and_its_message_goes_out(
    tmp_path: Path, by: str
) -> None:
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    here = Here(
        where=places.Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    state.mkdir(parents=True)
    fields = {"mode": "alone", "mode_since": MORNING} if by == "word" else {}
    record = fake_record(SLUG, status="building", owner_review=MORNING, **fields)
    said = None
    if by == "busy":
        said = msgspec.convert({"word": "busy", "at": EIGHT, "machine": "m"}, Busy)
    made = Breaker(
        id=1,
        at=EIGHT,
        cause="irreversible",
        what="Drop the old export table",
        document="breaker-1.md",
        handoff="handoff.md",
        irreversible="data",
    )
    record = breaker.tripped(record, breaker=made, why="the next step", now=EIGHT)
    assert isinstance(record.task.hold, BreakerHold)
    folder = here.folder(SLUG)
    folder.mkdir(parents=True)
    (folder / made.document).write_text(
        "## Drop the old export table\n\nThe old exports are lost.", encoding="utf-8"
    )
    look = Look(record=record, session=Session(live=True, since=EIGHT), busy=said)
    later = EIGHT + timedelta(minutes=5)
    (row,) = waiting.rows((look,), now=later)
    assert row.kind == "breaker"
    facts = source.RowFacts(row=row, look=look, claude="first", now=later)
    wait = source.wait_of(facts)
    assert wait is not None
    sent = draft(here, "https://board.test.invalid", (facts,), wait)
    assert sent.payload is not None
    assert "The old exports are lost." in sent.payload.body
    assert all(choice in sent.payload.body for choice in ("Help", "Park", "Drop"))


def test_the_picks_of_his_go_alone_after_the_pull_request_opened_go_into_its_text(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = world.checkout / ".lem" / "state"
    shown = opened()
    pull = replace(shown.task, slug="pull-open", status="open")
    tasks.create(state, replace(shown, task=pull))
    forge = world.reach.here.ports.forge
    assert isinstance(forge, LocalForge)
    forge.pulls[1] = Pull(
        number=1,
        url=SEEN.url,
        title="Fix",
        body=BODY,
        state="open",
        head=TIP,
        head_ref=BRANCH,
        base="main",
    )
    monkeypatch.setattr(
        landing_world, "gather", lambda *_, **__: facing(pull=replace(SEEN, body=BODY))
    )
    # Past his yes, a line: one bare Yes and No.
    path = asks.ask_file(world.checkout.parent / "session", asks.LINE_ASK)
    asked = recorded.Asked(path=path, claude=asks.SESSION)
    sent = put.put(world.checkout, "pull-open", asked, world.inbox)
    assert isinstance(sent, put.Put)
    (went,) = world.said("alone", slug="pull-open").tasks
    assert [one.chose for one in went.picks] == ["Yes"]
    assert went.text_waits == ()
    record = world.read("pull-open")
    (line,) = merge_picks.lines(record)
    assert line.startswith('- Keep the empty cell for a missing note?: "Yes", by Lem.')
    assert line in forge.bodies[1].splitlines()
