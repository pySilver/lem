"""The lent place of `docs/plans/2026-12-08-test-runs-do-not-wait-behind-landings.md`, task 2: a
landing that waits for the serial lock gives its place to the next landing in the line, holds
neither a place nor the lock while it waits, and takes the lock and a place back before any
landing in the line (criterion 3); who may lend; a wait that ends another way; and what a lend
tells the journal and the board."""

import fcntl
import json
import subprocess
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import IO, TYPE_CHECKING

import pytest

from fakes.records import record
from lem.app.landing import (
    checks_gate,
    checks_lender,
    checks_lent,
    checks_place,
    checks_serial,
    checks_tellers,
)
from lem.kernel import locks
from lem.model.landing import checks_line
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from lem.records.record import Record

# The landings of the story: A runs the browser tests first, B waits for them, C and D wait in
# the line.
LANDING_A = "gift-note"
LANDING_B = "export-notes"
LANDING_C = "receipt"
RUN = "r1"
# The processes of the landings A and B, which hold their places; no process of this case.
PID_A = 95001
# The story's clock: 2026-12-08 10:00 UTC, in seconds of the epoch.
SINCE = datetime(2026, 12, 8, 10, 0, tzinfo=UTC).timestamp()
LOAD = 12.0


@dataclass
class Machine:
    """A home of Lem with `load.slots = 2` and `load.start = 40`, beside a throwaway repository
    with Lem set up and its serial lock; the places and the lock that other processes hold are
    open files of this process, by name."""

    home: Path
    repo: Path
    held: dict[str, IO[str]] = field(default_factory=dict)

    @property
    def landings(self) -> Path:
        return self.home / "places"

    @property
    def state(self) -> Path:
        return places.state_of(self.repo)

    @property
    def lock(self) -> Path:
        return places.locks_folder(self.state) / checks_serial.LOCK

    def hold(self, name: str, path: Path, text: str = "") -> None:
        """Hold the lock file `path` with `flock` as `name`, its text `text`."""
        path.parent.mkdir(parents=True, exist_ok=True)
        stream = path.open("a+", encoding="utf-8")
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.write(text)
        stream.flush()
        self.held[name] = stream

    def place(self, name: str, number: int, pid: int) -> None:
        """The landing `name` holds the landings' place `number`, its process `pid`."""
        self.hold(name, self.landings / f"{number}.lock", str(pid))

    def free(self, name: str) -> None:
        self.held.pop(name).close()

    def gate(self, slug: str) -> checks_gate.Gate:
        """The gate of a landing of this process, at the load of 12, whose pause does nothing."""
        return checks_gate.Gate(
            slug=slug,
            repo=self.repo,
            teller=checks_tellers.Spoken(name=slug),
            gauges=checks_gate.Gauges(
                load=lambda: LOAD, clock=lambda: SINCE, sleep=lambda _: None
            ),
        )

    def lender(
        self, pid: int, pauses: list[Callable[[], None]]
    ) -> checks_lender.Lender:
        """The lender of landing B's browser level, whose place its process `pid` holds; each
        pause of its wait takes the next step of `pauses`."""

        def paused(seconds: float) -> None:
            assert seconds == checks_gate.LOOK
            pauses.pop(0)()

        return checks_lender.Lender(
            pids=(pid,),
            task=LANDING_B,
            repo=self.repo,
            state=self.state,
            run=RUN,
            gauges=checks_gate.Gauges(
                load=lambda: LOAD, clock=lambda: SINCE, sleep=paused
            ),
        )

    def room(self) -> checks_line.Room | None:
        return checks_place.room(self.home, 2, test=False)

    def lent(self, number: int) -> bool:
        """Whether a wait lends the landings' place `number` now."""
        path = self.landings / checks_lent.FOLDER / f"{number}.lock"
        if not path.exists():
            return False
        with locks.tried(path) as stream:
            return stream is None

    def browser_free(self) -> bool:
        with locks.tried(self.lock) as stream:
            return stream is not None

    def log(self) -> list[dict[str, object]]:
        path = self.home / checks_place.LOG
        lines = path.read_text().splitlines() if path.exists() else []
        return [json.loads(line) for line in lines]

    def record(self) -> Record:
        return tasks.read(self.state, LANDING_B)


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Machine]:
    home = tmp_path / "home"
    home.mkdir()
    (home / "machine.toml").write_text("[load]\nstart = 40\nslots = 2\n")
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    monkeypatch.setattr(checks_gate.folders, "home_for_writing", lambda environ: home)
    made = Machine(home=home, repo=repo)
    tasks.create(made.state, record(LANDING_B, status="landing"))
    try:
        yield made
    finally:
        for stream in made.held.values():
            stream.close()


# Criterion 3: a landing that waits for the browser tests gives its place to the next landing in
# the line, and takes a place and the browser back before any landing in the line.


# A wait that ends another way: the lend goes with its process, and the place counts as held
# again, over the count, never under it.


def test_a_place_folder_of_the_release_before_with_no_lent_folder_counts_as_before(
    machine: Machine,
) -> None:
    machine.place(LANDING_A, 1, PID_A)
    assert not (machine.landings / checks_lent.FOLDER).exists()
    assert machine.room() == checks_line.Room(places=2, held=1)
    landing_c = machine.gate(LANDING_C)
    try:
        landing_c.passed()
        assert landing_c.place is not None
        assert landing_c.place.line.place == 2
    finally:
        landing_c.freed()


# Who may lend: a `lem serial` its own place, and under a landing its parent's; Lem's test entry
# the place of its nearest ancestor, under a landing only.


# What the board says of a wait for the browser tests and its end, and what the status gives.
