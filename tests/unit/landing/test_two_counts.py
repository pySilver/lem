"""The two counts of places of `docs/plans/2026-12-08-test-runs-do-not-wait-behind-landings.md`,
task 1: a test run takes a place of the test runs and a landing a place of the landings, each
count `load.slots`, and a test run is never behind a landing in the line (criteria 1 and 2); and
the queue file and the lines of `places.log` that this release writes, a lend and its return of
task 2 among them, read in the types of the release before, 0.4.27, with each key it reads there
(criterion 5)."""

import fcntl
import json
import os
import subprocess
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import IO, TYPE_CHECKING, Literal

import msgspec
import pytest

from lem.app.landing import (
    checks_gate,
    checks_place,
    checks_queue,
    checks_serial,
    checks_tellers,
    checks_wanted,
)
from lem.model.landing import checks_line, checks_said

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

GIFT = "gift-note"
EXPORT = "export-notes"
# The story's clock: 2026-12-08 10:00 UTC, in seconds of the epoch.
SINCE = datetime(2026, 12, 8, 10, 0, tzinfo=UTC).timestamp()
# The load of criterion 1, under the start number 40.
LOAD = 12.0


@dataclass
class Machine:
    """A home of Lem with `load.slots = 2` and `load.start = 40`, beside a throwaway repository
    with Lem set up; the places a case holds are open files of this process."""

    home: Path
    repo: Path
    held: list[IO[str]] = field(default_factory=list)
    own: list[checks_queue.Own] = field(default_factory=list)
    pids: Iterator[int] = field(default_factory=lambda: iter(range(95001, 95100)))

    def hold(self, *, test: bool, number: int) -> None:
        """Hold place `number` of one kind, as a run of another process does; its file names
        no process, so that no run of this case is inside it."""
        folder = self.home / "places" / "test" if test else self.home / "places"
        folder.mkdir(parents=True, exist_ok=True)
        stream = (folder / f"{number}{checks_place.LOCK}").open("a+")
        fcntl.flock(stream, fcntl.LOCK_EX)
        self.held.append(stream)

    def join(self, slug: str, since: float, *, test: bool) -> checks_queue.Own:
        """A run of another process that waits in the line."""
        entry = checks_line.Entry(
            task=slug, repo=str(self.repo), since=since, test=test
        )
        made = checks_queue.joined(self.home / checks_gate.LINE, entry, next(self.pids))
        self.own.append(made)
        return made

    def gate(self, slug: str, *, test: bool) -> checks_gate.Gate:
        """The gate of a run of this process, at the load of 12, that fails at a wait."""
        return checks_gate.Gate(
            slug=slug,
            repo=self.repo,
            teller=checks_tellers.Spoken(),
            test=test,
            gauges=checks_gate.Gauges(
                load=lambda: LOAD, clock=lambda: SINCE, sleep=waited
            ),
        )

    def lines(self) -> list[bytes]:
        return (self.home / checks_place.LOG).read_bytes().splitlines()


def waited(seconds: float) -> None:
    """The pause of a gate that must not wait."""
    raise AssertionError(f"the run waited {seconds} s for its place")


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
    try:
        yield made
    finally:
        for stream in made.held:
            stream.close()
        for own in made.own:
            checks_queue.leave(own)


# Criterion 1: a builder's short test run does not wait for the landings while the load is under
# its limit.


def test_a_test_run_starts_at_once_while_two_landings_hold_both_their_places(
    machine: Machine,
) -> None:
    machine.hold(test=False, number=1)
    machine.hold(test=False, number=2)
    machine.join("receipt", SINCE - 600, test=False)
    gate = machine.gate(EXPORT, test=True)
    try:
        assert gate.passed() is False
        assert gate.place is not None
        assert gate.place.line.kind == "test"
        tests = machine.home / "places" / "test"
        assert checks_place.holders(tests) == (gate.place.line.pid,)
        landings = checks_place.room(machine.home, 2, test=False)
        assert landings == checks_line.Room(places=2, held=2)
    finally:
        gate.freed()
    take, free = (json.loads(line) for line in machine.lines())
    assert (take["act"], take["kind"], take["place"], take["held"]) == (
        "take",
        "test",
        1,
        1,
    )
    assert (free["act"], free["kind"], free["held"]) == ("free", "test", 0)


def test_a_landing_waits_for_a_landings_place_while_the_test_runs_hold_theirs(
    machine: Machine,
) -> None:
    machine.hold(test=True, number=1)
    machine.hold(test=True, number=2)
    gate = machine.gate(GIFT, test=False)
    try:
        assert gate.passed() is False
        assert gate.place is not None
        assert (gate.place.line.kind, gate.place.line.place) == ("landing", 1)
    finally:
        gate.freed()


# Question 8 of the plan's talk: the position a test run tells counts only the runs of its kind.


def test_a_test_run_behind_a_queued_landing_with_both_test_places_held_waits_behind_no_run(
    machine: Machine,
) -> None:
    machine.hold(test=True, number=1)
    machine.hold(test=True, number=2)
    machine.join(GIFT, SINCE - 600, test=False)
    export = machine.join(EXPORT, SINCE, test=True)
    room = checks_line.Room(places=2, held=2)
    found = checks_wanted.seen(
        machine.home / checks_gate.LINE, export, (LOAD, 40.0), room
    )
    assert (found.look.reason, found.look.held, found.position) == ("place", 2, 1)
    wait = found.wait((LOAD, 40.0), 2)
    assert checks_said.fenced(wait, found.position) == (
        "waits for one of the 2 test runs to end; lem settings set load.slots N --machine "
        "changes the count on this computer only; it starts by itself when one ends; no run "
        "waits before this one"
    )


def test_the_order_puts_no_kind_first_and_each_kind_looks_at_its_own_first() -> None:
    def entry(slug: str, minutes: int, *, test: bool) -> checks_line.Entry:
        return checks_line.Entry(
            task=slug, repo="/r/shop", since=SINCE + 60 * minutes, test=test
        )

    gift = entry(GIFT, 5, test=False)
    export = entry(EXPORT, 0, test=True)
    receipt = entry("receipt", 1, test=True)
    line = (gift, receipt, export)
    assert checks_line.order(line) == (export, receipt, gift)
    assert checks_line.ours(line, gift) == (gift,)
    assert checks_line.ours(line, receipt) == (export, receipt)
    assert checks_line.look(line, gift, (LOAD, 40.0), None).go
    behind = checks_line.look(line, receipt, (LOAD, 40.0), None)
    assert (behind.behind, behind.why) == (EXPORT, "longer")


def test_a_wait_for_a_place_after_the_count_went_down_names_both_numbers() -> None:
    wait = checks_said.Wait(load=LOAD, start=40, places=2, held=3)
    assert wait.level().startswith(
        "waits for one of the 3 test runs to end, 2 go at one time; "
    )


# Criterion 5: what this release writes, read in the types of the release before (0.4.27, its
# `checks_place.Logged` and `checks_line.Entry`, copied here as they were).


class LoggedBefore(msgspec.Struct, frozen=True, kw_only=True):
    """A line of `places.log` as 0.4.27 reads it; unknown keys read past."""

    at: datetime
    act: Literal["take", "free"]
    place: int
    held: int
    places: int
    kind: Literal["landing", "test"]
    task: str
    repo: str
    pid: int
    outside: int = 0


class EntryBefore(msgspec.Struct, frozen=True, kw_only=True):
    """A file of the line as 0.4.27 reads it; unknown keys read past."""

    task: str
    repo: str
    since: float
    wanted: bool = False
    test: bool = False


LOGGED_KEYS = ("at", "act", "place", "held", "places", "kind", "task", "repo", "pid")
ENTRY_KEYS = ("task", "repo", "since", "wanted", "test")


def lent_and_returned(machine: Machine) -> None:
    """A wait of this process for a serial lock that another holds lends the place this process
    holds, and takes it back when the lock is free (task 2). The ordinary take-and-free case
    also runs on the base, where the lender does not exist."""
    from lem.app.landing import checks_lender

    lock = machine.home.parent / "serial.lock"
    with lock.open("a+") as browser:
        fcntl.flock(browser, fcntl.LOCK_EX)

        def free_the_lock(seconds: float) -> None:
            browser.close()

        lender = checks_lender.Lender(
            pids=(os.getpid(),),
            task=GIFT,
            repo=machine.repo,
            gauges=checks_gate.Gauges(
                load=lambda: LOAD, clock=lambda: SINCE, sleep=free_the_lock
            ),
        )
        with checks_serial.holding(lock, "the browser tests of gift-note", lender):
            assert browser.closed


def logged_runs(machine: Machine, *, lend: bool) -> list[tuple[object, ...]]:
    """Run each kind, then read the written rows with the old decoder and check their keys."""
    for slug, test in ((EXPORT, True), (GIFT, False)):
        gate = machine.gate(slug, test=test)
        try:
            gate.passed()
            if lend and not test:
                lent_and_returned(machine)
        finally:
            gate.freed()
    acts: list[tuple[object, ...]] = []
    for raw in machine.lines():
        read = msgspec.json.decode(raw, type=LoggedBefore)
        written = json.loads(raw)
        assert set(LOGGED_KEYS) <= set(written), written
        assert written["at"] == "2026-12-08T10:00:00Z"
        assert (read.places, read.repo) == (2, str(machine.repo))
        assert written["pid"] == read.pid > 0
        acts.append(
            (read.act, read.kind, read.task, read.place, read.held, written.get("lend"))
        )
    return acts


def test_each_take_and_free_of_either_kind_reads_in_the_release_before_with_each_key(
    machine: Machine,
) -> None:
    assert logged_runs(machine, lend=False) == [
        ("take", "test", EXPORT, 1, 1, None),
        ("free", "test", EXPORT, 1, 0, None),
        ("take", "landing", GIFT, 1, 1, None),
        ("free", "landing", GIFT, 1, 0, None),
    ]


def test_a_lend_and_return_read_in_the_release_before_as_a_free_and_take(
    machine: Machine,
) -> None:
    # The lend and its return: the key `lend` beside the keys of the release before, which reads
    # each `act` as what it does to the count.
    assert logged_runs(machine, lend=True) == [
        ("take", "test", EXPORT, 1, 1, None),
        ("free", "test", EXPORT, 1, 0, None),
        ("take", "landing", GIFT, 1, 1, None),
        ("free", "landing", GIFT, 1, 0, "lend"),
        ("take", "landing", GIFT, 1, 1, "return"),
        ("free", "landing", GIFT, 1, 0, None),
    ]


def test_a_test_runs_place_is_out_of_the_sight_of_the_release_before(
    machine: Machine,
) -> None:
    gate = machine.gate(EXPORT, test=True)
    try:
        gate.passed()
        # 0.4.27 counts the files `places/*.lock` only.
        assert list((machine.home / checks_place.FOLDER).glob("*.lock")) == []
    finally:
        gate.freed()


@pytest.mark.parametrize("kind", ["landing", "test"])
def test_a_queue_file_of_either_kind_reads_in_the_release_before_with_each_key(
    machine: Machine, kind: str
) -> None:
    test = kind == "test"
    own = machine.join(GIFT, SINCE, test=test)
    text = own.path.read_text()
    read = msgspec.json.decode(text, type=EntryBefore)
    assert read == EntryBefore(
        task=GIFT, repo=str(machine.repo), since=SINCE, test=test
    )
    assert json.loads(text) == {
        "task": GIFT,
        "repo": str(machine.repo),
        "since": SINCE,
        "wanted": False,
        "test": test,
    }
    assert tuple(json.loads(text)) == ENTRY_KEYS


def test_a_queue_file_and_a_log_line_of_the_release_before_read_in_this_one() -> None:
    old_entry = {"task": GIFT, "repo": "/r/shop", "since": SINCE}
    assert checks_queue.entry_of(json.dumps(old_entry)) == checks_line.Entry(
        task=GIFT, repo="/r/shop", since=SINCE
    )
    old_line = {
        "at": "2026-12-08T10:00:00Z",
        "act": "take",
        "place": 2,
        "held": 2,
        "places": 2,
        "kind": "test",
        "task": EXPORT,
        "repo": "/r/shop",
        "pid": 4242,
        "outside": 1,
    }
    read = msgspec.json.decode(json.dumps(old_line), type=checks_place.Logged)
    assert json.loads(msgspec.json.encode(read)) == old_line
