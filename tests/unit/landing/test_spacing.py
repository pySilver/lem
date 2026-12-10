"""The spacing of the landings' starts of `docs/plans/2026-12-08-test-runs-do-not-wait-behind-
landings.md`, task 3 (criterion 4): with `load.start = 40`, landings that wait at a load of 4
start one after the other, 60 seconds or more apart, each one that waits says that it waits for
its turn to start, a landing that comes 10 minutes after the last start waits for no gap, and
test runs start with no gap. The gate runs on the gauges of each case, a clock the case moves
and a pause it only notes, so no case waits on the real clock."""

import json
import subprocess
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest

from lem.app.landing import (
    checks_gate,
    checks_queue,
    checks_tellers,
    checks_waits,
)
from lem.board.views import telling
from lem.board.views.activity import tell_landing
from lem.model.landing import checks_line, checks_said

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# The story's clock: 2026-12-08 10:00 UTC, in seconds of the epoch.
SINCE = datetime(2026, 12, 8, 10, 0, tzinfo=UTC).timestamp()
# The load of criterion 4, under the start number 40.
LOAD = 4.0
GIFT = "gift-note"
EXPORT = "export-notes"
RECEIPT = "receipt-pdf"


@dataclass
class Clock:
    """The gauges' clock, which the case moves, and the pauses of each run, which it notes."""

    now: float = SINCE
    pauses: dict[str, list[float]] = field(default_factory=dict)

    def read(self) -> float:
        return self.now


@dataclass
class Heard:
    """A teller that keeps each wait it is told, in the words of the owner's line."""

    slug: str
    said: list[str] = field(default_factory=list)
    waits: list[checks_said.Wait] = field(default_factory=list)

    def told(self, wait: checks_said.Wait, position: int, now: float) -> None:
        self.waits.append(wait)
        self.said.append(checks_said.waiting(self.slug, wait))


@dataclass
class Machine:
    """A home of Lem beside a throwaway repository with Lem set up; each run waits in the line
    with a process id of its own, so that several runs of this process stand in it at once."""

    home: Path
    repo: Path
    clock: Clock = field(default_factory=Clock)
    gates: list[checks_gate.Gate] = field(default_factory=list)
    pids: Iterator[int] = field(default_factory=lambda: iter(range(96001, 96100)))

    def settings(self, slots: int) -> None:
        (self.home / "machine.toml").write_text(
            f"[load]\nstart = 40\nslots = {slots}\n"
        )

    def gate(self, slug: str, *, test: bool = False) -> checks_gate.Gate:
        """The gate of a run that joins the line now, at the load of 4."""
        pauses = self.clock.pauses.setdefault(slug, [])
        entry = checks_line.Entry(
            task=slug, repo=str(self.repo), since=self.clock.now, test=test
        )
        own = checks_queue.joined(self.home / checks_gate.LINE, entry, next(self.pids))
        made = checks_gate.Gate(
            slug=slug,
            repo=self.repo,
            teller=Heard(slug),
            test=test,
            own=own,
            gauges=checks_gate.Gauges(
                load=lambda: LOAD, clock=self.clock.read, sleep=pauses.append
            ),
        )
        self.gates.append(made)
        return made

    def looks(self, gate: checks_gate.Gate) -> bool:
        """One look of the run of `gate`; whether it starts, when it leaves the line, as
        `Gate.passed` makes it."""
        go = gate.looked(self.home).go
        if go:
            gate.left()
        return go


def heard(gate: checks_gate.Gate) -> Heard:
    teller = gate.teller
    assert isinstance(teller, Heard)
    return teller


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Machine]:
    home = tmp_path / "home"
    home.mkdir()
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    monkeypatch.setattr(checks_gate.folders, "home_for_writing", lambda environ: home)
    made = Machine(home=home, repo=repo)
    made.settings(3)
    try:
        yield made
    finally:
        for gate in made.gates:
            gate.left()
            gate.freed()


# Criterion 4: three landings that wait at a load of 4 start one after the other, 60 seconds or
# more apart, and not in the same seconds; each one that waits says it waits for its turn.


def test_three_landings_that_wait_at_a_load_of_4_start_a_minute_apart(
    machine: Machine,
) -> None:
    gates = []
    for slug in (GIFT, EXPORT, RECEIPT):
        machine.clock.now = SINCE - 3 + len(gates)
        gates.append(machine.gate(slug))
    machine.clock.now = SINCE
    started: dict[str, float] = {}
    while len(started) < len(gates) and machine.clock.now < SINCE + 300:
        for gate in gates:
            if gate.slug not in started and machine.looks(gate):
                started[gate.slug] = machine.clock.now
        machine.clock.now += 1
    assert started == {GIFT: SINCE, EXPORT: SINCE + 60, RECEIPT: SINCE + 120}
    _, export, receipt = (heard(gate) for gate in gates)
    assert export.said[0] == (
        "export-notes: the checks wait for their turn to start; gift-note started less than "
        "a minute ago, and the next start is in 60 s"
    )
    # The third waits behind a first that waits for the gap alone: it waits for its turn too.
    assert receipt.said[0] == (
        "receipt-pdf: the checks wait for their turn to start; gift-note started less than "
        "a minute ago, and the next start is in 60 s"
    )
    assert receipt.said[1] == (
        "receipt-pdf: the checks wait for their turn to start; export-notes started less "
        "than a minute ago, and the next start is in 60 s"
    )
    # The same turn is told once, though its seconds change at each look.
    assert len(export.said) == 1
    # A run that waits for its turn looks again when the gap ends: 15 s, then what is left.
    assert machine.clock.pauses[EXPORT][0] == checks_gate.LOOK
    assert machine.clock.pauses[EXPORT][-1] == 1.0


def test_a_landing_that_waits_for_its_turn_alone_starts_when_the_gap_ends(
    machine: Machine,
) -> None:
    first = machine.gate(GIFT)
    assert machine.looks(first)
    machine.clock.now += 45.5
    second = machine.gate(EXPORT)
    assert not machine.looks(second)
    assert machine.clock.pauses[EXPORT] == [pytest.approx(14.5)]
    machine.clock.now += 14.5
    assert machine.looks(second)


def test_a_landing_that_comes_10_minutes_after_the_last_start_waits_for_no_gap(
    machine: Machine,
) -> None:
    assert machine.looks(machine.gate(GIFT))
    machine.clock.now += 600
    later = machine.gate(EXPORT)
    assert machine.looks(later)
    assert machine.clock.pauses[EXPORT] == []
    assert heard(later).said == []


# Test runs get no gap, and their starts space no landing.


def test_a_test_run_starts_with_no_gap_and_spaces_no_landing(machine: Machine) -> None:
    assert machine.looks(machine.gate(GIFT))
    machine.clock.now += 1
    assert machine.looks(machine.gate(EXPORT, test=True))
    machine.clock.now += 59
    assert machine.looks(machine.gate(RECEIPT))


# The moment of a start is the gauges' clock with its fraction, written by a landing also when
# the machine counts no places.


def test_a_landings_start_writes_its_moment_also_when_the_machine_counts_no_places(
    machine: Machine,
) -> None:
    machine.settings(0)
    machine.clock.now = SINCE + 0.25
    assert machine.looks(machine.gate(GIFT))
    last = json.loads((machine.home / "load.last").read_text())
    assert last == {"at": SINCE + 0.25, "task": GIFT, "repo": str(machine.repo)}
    machine.clock.now += 30
    assert not machine.looks(machine.gate(EXPORT))


# A landing behind a first that waits for a place, or for the load, waits behind it, as today
# (question 7 of the plan's talk).


def test_a_landing_behind_a_first_that_waits_for_a_place_says_it_waits_behind_it(
    machine: Machine,
) -> None:
    machine.settings(1)
    assert machine.looks(machine.gate(GIFT))
    machine.clock.now += 70
    first = machine.gate(EXPORT)
    behind = machine.gate(RECEIPT)
    assert not machine.looks(first)
    assert not machine.looks(behind)
    assert heard(first).waits[-1].held == 1
    assert heard(behind).waits[-1].behind == EXPORT
    assert heard(behind).waits[-1].after is None


# What the journal writes of a wait for the turn, what the board and the status say of it, and
# that the release before reads it.


class CheckWaitBefore(msgspec.Struct, kw_only=True, tag="check-wait", tag_field="kind"):
    """A journal wait as the release before (0.4.27) reads it: its keys and its reasons,
    unknown keys read past."""

    at: datetime
    reason: Literal["load", "behind", "after"]
    load: float | None = None
    start_below: float | None = None
    behind: str | None = None
    position: int | None = None
    after: str | None = None
    behind_repo: str | None = None
    why: Literal["landing", "wanted", "longer", "first"] | None = None
    unread: tuple[str, ...] = ()
    say: str | None = None
    run: str | None = None
    test: bool = False
    places: int | None = None
    held: int | None = None


def test_a_wait_for_the_turn_is_told_on_the_board_and_reads_in_the_release_before() -> (
    None
):
    wait = checks_said.Wait(load=LOAD, start=40, places=2, after=GIFT, starts_in=40)
    entry = checks_waits.wait_of(wait, EXPORT, 2, SINCE, run="r1")
    assert (entry.reason, entry.after, entry.starts_in, entry.position) == (
        "after",
        GIFT,
        40,
        2,
    )
    assert entry.say == (
        "export-notes: the checks wait for their turn to start; gift-note started less than "
        "a minute ago, and the next start is in 40 s"
    )
    assert telling.checks_wait(entry) == (
        "Waits for its turn to start; the next start in 40 s"
    )
    assert tell_landing.waits_for(entry) == (
        "for their turn to start; the next start in 40 s"
    )
    shown = checks_waits.shown(entry)
    assert shown is not None
    assert (shown.wait.after, shown.wait.starts_in) == (GIFT, 40)
    written = msgspec.json.encode(entry)
    before = msgspec.json.decode(written, type=CheckWaitBefore)
    assert (before.reason, before.after, before.load, before.start_below) == (
        "after",
        GIFT,
        LOAD,
        40,
    )
    assert before.say == entry.say
    keys = json.loads(written)
    assert {"at", "reason", "after", "load", "start_below", "say", "run"} <= set(keys)


def test_a_turn_with_other_seconds_is_the_same_wait_and_after_another_start_a_new_one() -> (
    None
):
    wait = checks_said.Wait(load=LOAD, start=40, after=GIFT, starts_in=40)
    later = msgspec.structs.replace(wait, starts_in=25)
    other = msgspec.structs.replace(wait, after=EXPORT)
    assert checks_tellers.told_as(wait) == checks_tellers.told_as(later)
    assert checks_tellers.told_as(wait) != checks_tellers.told_as(other)
