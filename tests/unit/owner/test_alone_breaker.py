"""The breaker still stops a task that goes alone and asks the owner
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 4): by his word "go alone"
and by his "busy", the tripped breaker holds the task, its row waits for him, and its Inbox
message goes out with the breaker's document and its three choices.

The case has a file of its own, with only the imports it uses, so that on the base of that plan
it fails at the part of the case the plan added, the owner's "busy", and at no module the case
does not use (`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 3)."""

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import record as fake_record
from lem.addons.inbox import source
from lem.addons.inbox.prepare import prepare as draft
from lem.app.sessions.here import Here
from lem.model.decisions import breaker
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Session
from lem.records.busy import Busy
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold
from lem.store import places
from unit.owner.alone_world import MORNING, SLUG

if TYPE_CHECKING:
    from pathlib import Path

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)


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
