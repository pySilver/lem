"""`lem session wait` on a task that holds for the owner's step, as the reviewer's prompt holds it
(`docs/plans/2026-12-21-resume-the-plan-talk.md`, task 1, cases (b); criteria 2 and 6).

The lead's wait of the plan talk does not end while the hold stands, and its quiet file counts
45 minutes again from the hold's lift; the night's wait, whose `--until` names `step`, ends on it.
Each case runs the command's entry with a stand-in clock that each pause moves 10 minutes on.
"""

import os
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, NamedTuple

import pytest
from msgspec.structs import replace

from lem.app.sessions import here
from lem.app.sessions.waiting import Waited
from lem.cli.session import wait
from lem.kernel import clock
from lem.model.landing import waits_for
from lem.store import tasks
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

SLUG = "keep-the-experts-answers"
START = datetime(2026, 12, 21, 1, 0, tzinfo=UTC)
PAUSE = timedelta(minutes=10)
LEAD = "planned,held,blocked"
NIGHT = "open,held,blocked,step,landed,dropped,answered"
# Pauses after the last step before the stand-in stops a wait that never ends.
SPARE = 12


@dataclass
class World:
    """The workspace, the stand-in clock, and the step each pause takes, by its number."""

    place: Here
    steps: dict[int, str]
    now: datetime = START
    pauses: int = 0
    lifted: datetime | None = field(default=None)

    def tick(self) -> datetime:
        """The stand-in clock."""
        return self.now

    def pause(self, _seconds: float) -> None:
        """One pause of the wait: 10 minutes on, then the step of this pause, if any."""
        self.pauses += 1
        if self.pauses > max(self.steps, default=0) + SPARE:
            raise AssertionError("the wait did not end")
        self.now += PAUSE
        step = self.steps.get(self.pauses)
        if step == "lift":
            self.lifted = self.now
            self.changed(hold=None)
        elif step == "planned":
            self.changed(status="planned")

    def changed(self, **fields: object) -> None:
        """The task's record with `fields` over its task, as the command or the lead writes it."""
        state = self.place.where.state
        tasks.applied(
            state,
            SLUG,
            lambda record: replace(record, task=replace(record.task, **fields)),
        )


class Case(NamedTuple):
    """A row: `--until`, whether the talk's quiet file is named, the pause that lifts the hold and
    the one that ends the talk, the status and the hold word the wait ends with, and whether it
    ends on the quiet file."""

    until: str
    quiet: bool
    steps: dict[int, str]
    status: str
    hold: str | None
    by_quiet: bool


CASES = [
    pytest.param(
        Case(
            LEAD,
            quiet=False,
            steps={6: "lift", 7: "planned"},
            status="planned",
            hold=None,
            by_quiet=False,
        ),
        id="lead-goes-on-until-the-talk-ends",
    ),
    pytest.param(
        Case(
            LEAD,
            quiet=True,
            steps={12: "lift"},
            status="building",
            hold=None,
            by_quiet=True,
        ),
        id="lead-quiet-counts-from-the-lift",
    ),
    pytest.param(
        Case(
            NIGHT, quiet=False, steps={}, status="building", hold="step", by_quiet=False
        ),
        id="night-ends-on-step",
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_a_hold_of_the_owners_step_ends_only_a_wait_that_names_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: Case
) -> None:
    place = here_of(tmp_path / "checkout")
    task = made(place, SLUG, status="building", lead="session").task
    hold = waits_for.of_step(
        task,
        why="the reviewer's agent waits at its prompt in the right pane of its pair",
        fix="the owner answers the prompt in that pane",
        now=START,
    )
    held = replace(task, hold=hold)
    tasks.applied(place.where.state, SLUG, lambda record: replace(record, task=held))
    quiet = place.folder(SLUG) / "talk-turns.md"
    quiet.write_text("## Turn 1\n", encoding="utf-8")
    old = (START - timedelta(hours=2)).timestamp()
    os.utime(quiet, (old, old))
    world = World(place=place, steps=case.steps)
    monkeypatch.setattr(here, "local", lambda _folder: place)
    monkeypatch.setattr(clock, "now", world.tick)
    monkeypatch.setattr("time.sleep", world.pause)
    call = wait.Call(
        slug=SLUG, until=case.until, quiet=str(quiet) if case.quiet else None
    )
    ended = wait.run(call)
    assert isinstance(ended, Waited)
    assert (ended.status, ended.hold, ended.quiet is not None) == (
        case.status,
        case.hold,
        case.by_quiet,
    )
    if case.by_quiet:
        # The quiet counts from the last look that saw the hold, one pause before the lift.
        assert world.lifted is not None
        assert world.now - world.lifted >= timedelta(minutes=45) - PAUSE
