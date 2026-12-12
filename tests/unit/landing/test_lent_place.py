"""The lent place of `docs/plans/2026-12-08-test-runs-do-not-wait-behind-landings.md`, task 2: a
landing that waits for the serial lock gives its place to the next landing in the line, holds
neither a place nor the lock while it waits, and takes the lock and a place back before any
landing in the line (criterion 3); who may lend; a wait that ends another way; and what a lend
tells the journal and the board."""

import fcntl
import json
import os
import subprocess
from contextlib import ExitStack
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from typing import IO, TYPE_CHECKING

import msgspec
import psutil
import pytest

from fakes.records import record
from lem.app.landing import (
    checks_gate,
    checks_lend,
    checks_lender,
    checks_lent,
    checks_place,
    checks_serial,
    checks_tellers,
    checks_waits,
)
from lem.board.views import telling
from lem.board.views.activity import tell_landing
from lem.kernel import locks
from lem.model.landing import checks_line
from lem.records.journal.landing import CheckWait
from lem.store import places, tasks
from lem.store.retention import totals

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from lem.records.record import Record

# The landings of the story: A runs the browser tests first, B waits for them, C and D wait in
# the line.
LANDING_A = "gift-note"
LANDING_B = "export-notes"
LANDING_C = "receipt"
LANDING_D = "refund"
RUN = "r1"
# The processes of the landings A and B, which hold their places; no process of this case.
PID_A = 95001
PID_B = 95002
# The story's clock: 2026-12-08 10:00 UTC, in seconds of the epoch.
SINCE = datetime(2026, 12, 8, 10, 0, tzinfo=UTC).timestamp()
LOAD = 12.0
BROWSER = "the browser tests of export-notes"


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


def acts(log: list[dict[str, object]]) -> list[tuple[object, ...]]:
    return [
        (one["act"], one["task"], one["place"], one["held"], one.get("lend"))
        for one in log
    ]


# Criterion 3: a landing that waits for the browser tests gives its place to the next landing in
# the line, and takes a place and the browser back before any landing in the line.


def test_a_landing_that_waits_for_the_browser_lends_its_place_and_takes_one_back_first(
    machine: Machine,
) -> None:
    # 1. load.slots is 2. Landings A and B run.
    machine.place(LANDING_A, 1, PID_A)
    machine.place(LANDING_B, 2, PID_B)
    # 2. A runs its browser tests.
    machine.hold(
        "browser", machine.lock, f"pid {PID_A}: the browser tests of gift-note"
    )
    # Landing C waits in the line, while both places are held.
    landing_c = machine.gate(LANDING_C)
    landing_d = machine.gate(LANDING_D)
    waits = landing_c.looked(machine.home)
    assert (waits.reason, waits.held) == ("place", 2)

    def steps_3_and_4() -> None:
        # 3. B reaches its browser tests and waits for A; B's place is free while it waits.
        assert machine.lent(2)
        assert machine.room() == checks_line.Room(places=2, held=1)
        assert (
            telling.waiting(machine.record())
            == "Its checks wait for the tests that run one at a time"
        )
        # 4. Landing C, which waited in the line, takes that place and starts.
        landing_c.passed()
        assert landing_c.place is not None
        assert landing_c.place.line.place == 3
        assert machine.room() == checks_line.Room(places=2, held=2)
        # 5. A's browser tests end.
        machine.free("browser")

    def steps_5_and_6() -> None:
        # 5. A and C still run, so no place is free: B waits on, and holds neither a place nor
        # the browser.
        assert machine.browser_free()
        assert machine.lent(2)
        assert [one.get("lend") for one in machine.log()] == ["lend", None]
        # 6. A ends; landing D, which waits in the line, finds no place free.
        machine.free(LANDING_A)
        waits = landing_d.looked(machine.home)
        assert (waits.reason, waits.held) == ("place", 2)

    pauses = [steps_3_and_4, steps_5_and_6]
    try:
        with checks_serial.holding(
            machine.lock, BROWSER, machine.lender(PID_B, pauses)
        ):
            # 6. B takes the free place and the browser before any landing in the line, and
            # its browser tests run.
            assert pauses == []
            assert not machine.browser_free()
            assert not machine.lent(2)
            assert machine.room() == checks_line.Room(places=2, held=2)
            waits = landing_d.looked(machine.home)
            assert (waits.reason, waits.held) == ("place", 2)
            assert BROWSER in machine.lock.read_text()
            assert telling.waiting(machine.record()) is None
    finally:
        landing_c.freed()
        landing_d.left()
    assert acts(machine.log()) == [
        ("free", LANDING_B, 2, 1, "lend"),
        ("take", LANDING_C, 3, 2, None),
        ("take", LANDING_B, 2, 2, "return"),
        ("free", LANDING_C, 3, 1, None),
    ]
    assert machine.log()[0]["pid"] == PID_B
    journal = [one for one in machine.record().journal if isinstance(one, CheckWait)]
    # Criterion 6 of docs/plans/2026-12-12-fewer-test-runs-at-once.md: the reason "load" and the
    # start number 0, which the release before reads as no load gate.
    assert [
        (one.serial, one.run, one.reason, one.load, one.start_below) for one in journal
    ] == [
        ("wait", RUN, "load", LOAD, 0),
        ("end", RUN, "load", LOAD, 0),
    ]
    wait, end = journal
    assert (
        wait.say == "export-notes: the checks wait for the tests that run one at a time"
    )
    assert tell_landing.check_wait(wait).text == "for the tests that run one at a time"
    assert tell_landing.check_wait(end).head == "The checks waited"


def test_a_wait_whose_lock_is_free_after_a_place_freed_takes_it_before_the_line(
    machine: Machine,
) -> None:
    # The oldest lend on a lock reserves its place while the lock is free: a place that frees
    # then counts as B's, so a landing in the line reads every place held.
    machine.place(LANDING_A, 1, PID_A)
    machine.place(LANDING_B, 2, PID_B)
    machine.hold("browser", machine.lock, "A")
    lend = checks_lend.lent(machine.home, machine.lock, machine.lender(PID_B, []))
    assert lend is not None
    assert machine.room() == checks_line.Room(places=2, held=1)
    machine.free("browser")
    assert machine.room() == checks_line.Room(places=2, held=2)
    machine.free(LANDING_A)
    assert machine.room() == checks_line.Room(places=2, held=1)
    with machine.lock.open("a+", encoding="utf-8") as serial:
        assert lend.back(serial) is True
        assert not machine.browser_free()
    assert machine.room() == checks_line.Room(places=2, held=1)


def test_of_two_lends_on_one_lock_only_the_oldest_reserves_its_place(
    machine: Machine,
) -> None:
    first = checks_lent.Lent(
        pid=1, place=1, holder=PID_A, lock=str(machine.lock), since=1.0
    )
    second = checks_lent.Lent(
        pid=2, place=2, holder=PID_B, lock=str(machine.lock), since=2.0
    )
    assert checks_lent.reserved((second, first), 2) == frozenset({1})
    machine.hold("browser", machine.lock)
    assert checks_lent.reserved((second, first), 2) == frozenset()


@pytest.mark.parametrize(("waits", "slots"), [(3, 2), (2, 1)])
def test_returns_on_different_free_locks_share_only_the_available_places(
    machine: Machine, waits: int, slots: int
) -> None:
    queued = machine.gate(LANDING_D)
    with ExitStack() as cleanup:
        cleanup.callback(queued.left)
        pending = []
        for number in range(1, waits + 1):
            name = f"serial-{number}"
            lock = machine.repo / f"repo-{number}" / checks_serial.LOCK
            assert machine.room() == checks_line.Room(places=2, held=0)
            machine.place(f"landing-{number}", number, PID_A + number)
            machine.hold(name, lock)
            lender = machine.lender(PID_A + number, [])
            gauges = replace(lender.gauges, clock=lambda number=number: SINCE + number)
            lend = checks_lend.lent(machine.home, lock, replace(lender, gauges=gauges))
            assert lend is not None
            cleanup.callback(lend.ended)
            serial = cleanup.enter_context(lock.open("a+", encoding="utf-8"))
            pending.append((lend, serial))

        (machine.home / "machine.toml").write_text(
            f"[load]\nstart = 40\nslots = {slots}\n"
        )
        for number in range(1, waits + 1):
            machine.free(f"serial-{number}")
        assert queued.looked(machine.home).reason == "place"
        last_lend, last_serial = pending[-1]
        assert not last_lend.back(last_serial)
        last_lock = machine.repo / f"repo-{waits}" / checks_serial.LOCK
        with locks.tried(last_lock) as probe:
            assert probe is not None

        for number, (lend, serial) in enumerate(pending, start=1):
            assert lend.back(serial), f"return {number} has a free lock and a place"
            serial.close()
            machine.free(f"landing-{number}")
        assert queued.looked(machine.home).go
        queued.freed()


# A wait that ends another way: the lend goes with its process, and the place counts as held
# again, over the count, never under it.


def test_a_stop_of_the_wait_gives_the_place_back_and_the_count_goes_over_for_a_time(
    machine: Machine,
) -> None:
    machine.place(LANDING_A, 1, PID_A)
    machine.place(LANDING_B, 2, PID_B)
    machine.hold("browser", machine.lock, "A")
    landing_c = machine.gate(LANDING_C)

    def stop() -> None:
        landing_c.passed()
        raise InterruptedError(15)

    try:
        with (
            pytest.raises(InterruptedError),
            checks_serial.holding(machine.lock, BROWSER, machine.lender(PID_B, [stop])),
        ):
            pytest.fail("the stopped wait ran its tests")
        assert not machine.lent(2)
        assert machine.room() == checks_line.Room(places=2, held=3)
        assert not machine.browser_free()
    finally:
        landing_c.freed()
    assert acts(machine.log())[:3] == [
        ("free", LANDING_B, 2, 1, "lend"),
        ("take", LANDING_C, 3, 2, None),
        ("take", LANDING_B, 2, 3, "return"),
    ]


def test_a_lend_whose_landing_was_killed_counts_for_nothing(machine: Machine) -> None:
    machine.place(LANDING_A, 1, PID_A)
    machine.place(LANDING_B, 2, PID_B)
    machine.hold("browser", machine.lock, "A")
    lend = checks_lend.lent(machine.home, machine.lock, machine.lender(PID_B, []))
    assert lend is not None
    # B's landing is killed: its place's file goes free, and the next take counts.
    machine.free(LANDING_B)
    assert machine.room() == checks_line.Room(places=2, held=1)
    landing_c = machine.gate(LANDING_C)
    try:
        landing_c.passed()
        assert landing_c.place is not None
        assert landing_c.place.line.place == 2
        assert machine.room() == checks_line.Room(places=2, held=2)
        machine.free("browser")
        with machine.lock.open("a+", encoding="utf-8") as serial:
            assert not lend.back(serial)
            assert machine.browser_free()
            landing_c.freed()
            assert lend.back(serial)
    finally:
        landing_c.freed()
        lend.ended()


def test_a_wait_with_no_place_to_lend_lends_nothing_and_a_place_lent_once_is_not_lent_twice(
    machine: Machine,
) -> None:
    machine.hold("browser", machine.lock, "A")
    assert (
        checks_lend.lent(machine.home, machine.lock, machine.lender(PID_B, [])) is None
    )
    assert not (machine.landings / checks_lent.FOLDER).exists()
    machine.place(LANDING_B, 2, PID_B)
    lend = checks_lend.lent(machine.home, machine.lock, machine.lender(PID_B, []))
    assert lend is not None
    try:
        again = checks_lend.lent(machine.home, machine.lock, machine.lender(PID_B, []))
        assert again is None
    finally:
        lend.ended()
    assert [one.get("lend") for one in machine.log()] == ["lend", "return"]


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


def test_who_may_lend_is_read_from_the_mark_of_a_landing(machine: Machine) -> None:
    workspace = places.workspace(machine.repo)
    alone = checks_lender.of_serial({}, workspace, "no-task")
    assert (alone.pids, alone.task, alone.state) == ((os.getpid(),), "no-task", None)
    marked = {checks_lender.MARK: f"{LANDING_B} {RUN}"}
    landing = checks_lender.of_serial(marked, workspace, "no-task")
    assert landing.pids == (os.getpid(), os.getppid())
    assert (landing.task, landing.run, landing.state) == (
        LANDING_B,
        RUN,
        workspace.state,
    )
    assert checks_lender.of_entry({}, machine.repo) is None
    entry = checks_lender.of_entry(marked, machine.repo)
    assert entry is not None
    assert entry.pids == tuple(process.pid for process in psutil.Process().parents())
    assert checks_lender.landing_of({checks_lender.MARK: LANDING_B}) == (
        LANDING_B,
        None,
    )
    assert checks_lender.landing_of({checks_lender.MARK: "../x"}) is None
    assert checks_lender.landing_of({checks_lender.MARK: " "}) is None


def test_the_mark_holds_the_landing_while_its_commands_run_and_goes_after(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(checks_lender.MARK, raising=False)
    with checks_lender.marked(LANDING_B, RUN):
        assert os.environ[checks_lender.MARK] == f"{LANDING_B} {RUN}"
    assert checks_lender.MARK not in os.environ
    with checks_lender.marked(LANDING_B, None):
        assert os.environ[checks_lender.MARK] == LANDING_B
    assert checks_lender.MARK not in os.environ


# What the board says of a wait for the browser tests and its end, and what the status gives.


def test_the_card_the_feed_and_the_status_say_the_wait_for_the_browser_tests_and_its_end() -> (
    None
):
    wait = checks_waits.serial_of(LANDING_B, "wait", SINCE, LOAD, RUN)
    end = checks_waits.serial_of(LANDING_B, "end", SINCE + 60, LOAD, RUN)
    landing = record(LANDING_B, status="landing")
    waiting = msgspec.structs.replace(landing, journal=(wait,))
    ended = msgspec.structs.replace(landing, journal=(wait, end))
    assert (
        telling.waiting(waiting)
        == "Its checks wait for the tests that run one at a time"
    )
    assert telling.waiting(ended) is None
    assert tell_landing.check_wait(wait).text == "for the tests that run one at a time"
    assert (
        tell_landing.check_wait(end).text
        == "for the tests that run one at a time, and run them"
    )
    shown = checks_waits.latest((wait,), RUN)
    assert shown is not None
    assert (
        shown.say
        == "export-notes: the checks wait for the tests that run one at a time"
    )
    assert checks_waits.latest((wait, end), RUN) is None
    assert totals.wait_of(wait) == "checks"
    assert totals.wait_of(end) is None
