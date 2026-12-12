"""The two counts of places of `docs/plans/2026-12-08-test-runs-do-not-wait-behind-landings.md`,
task 1: a test run takes a place of the test runs and a landing a place of the landings, each
count `load.slots`, and a test run is never behind a landing in the line (criteria 1 and 2); and
the queue file and the lines of `places.log` that this release writes, a lend and its return of
task 2 among them, read in the types of the release before, 0.4.27, with each key it reads there
(criterion 5).

The gate of `docs/plans/2026-12-12-fewer-test-runs-at-once.md`, tasks 1 and 2: a run starts by
its place and its turn alone, with 1 place of each kind on a machine whose file names no count
(criterion 1), at any load, and a run that waits says a place or a turn and never the load
(criterion 2); a landing starts when the place frees, with no minute between two landings' starts
(criterion 3); and the board reads a wait the release before wrote, while the release before
reads each wait this release writes (criterion 6). Each run of those cases waits in the line
with a process id of its own, on a clock and a load the case sets, and looks once at a time
(`Gate.looked`), so no case waits on the real clock.

The wake of `docs/plans/2026-12-12-test-run-starts-when-place-frees.md`, criterion 8: a run of
the release before, 0.4.30, holds the one test place in a process of its own, and a run of this
release that waits behind it starts less than one second after it ends, a second read on the
pause of the gate's own clock, which ends the old run at its first step.
"""

import fcntl
import json
import os
import subprocess
import sys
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
    checks_waits,
)
from lem.board.views import telling
from lem.board.views.activity import tell_landing
from lem.model.landing import checks_line, checks_said
from lem.records.journal.landing import CheckWait

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

GIFT = "gift-note"
EXPORT = "export-notes"
RECEIPT = "receipt-pdf"
# The tasks of the stories of criteria 1 to 3.
TASK_A = "task-a"
TASK_B = "task-b"
TASK_C = "task-c"
TASK_D = "task-d"
TASK_E = "task-e"
TASK_F = "task-f"
# The story's clock: 2026-12-08 10:00 UTC, in seconds of the epoch.
SINCE = datetime(2026, 12, 8, 10, 0, tzinfo=UTC).timestamp()
# The load of criterion 1, under the start number 40.
LOAD = 12.0
# The load of criterion 2 of 2026-12-12, above the start number 40 of a file that still names it.
HIGH = 55.0
RUN = "r1"


@dataclass
class Heard:
    """A teller that keeps each wait it is told, with the run's place in the line."""

    slug: str
    waits: list[tuple[checks_said.Wait, int]] = field(default_factory=list)

    def told(self, wait: checks_said.Wait, position: int, now: float) -> None:
        self.waits.append((wait, position))

    def last(self) -> checks_said.Wait:
        return self.waits[-1][0]

    def said(self) -> str:
        """The owner's line of the last wait, as the journal and the board take it."""
        return checks_said.waiting(self.slug, self.last())

    def fenced(self) -> str:
        """The agent's line of the last wait, as `lem fence` writes it."""
        wait, position = self.waits[-1]
        return checks_said.fenced(wait, position)


@dataclass
class Machine:
    """A home of Lem with `load.slots = 2` and `load.start = 40`, beside a throwaway repository
    with Lem set up; the places a case holds are open files of this process."""

    home: Path
    repo: Path
    held: list[IO[str]] = field(default_factory=list)
    own: list[checks_queue.Own] = field(default_factory=list)
    pids: Iterator[int] = field(default_factory=lambda: iter(range(95001, 95100)))
    now: float = SINCE
    load: float = LOAD
    gates: list[checks_gate.Gate] = field(default_factory=list)

    def settings(self, text: str | None) -> None:
        """This machine's `machine.toml`, or no file at all."""
        path = self.home / "machine.toml"
        if text is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(text)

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

    def waiting(self, slug: str, *, test: bool) -> checks_gate.Gate:
        """The gate of a run that joins the line now, with a process id of its own, at the
        machine's load and clock; its teller keeps each wait, and its pause does nothing."""
        entry = checks_line.Entry(
            task=slug, repo=str(self.repo), since=self.now, test=test
        )
        own = checks_queue.joined(self.home / checks_gate.LINE, entry, next(self.pids))
        made = checks_gate.Gate(
            slug=slug,
            repo=self.repo,
            teller=Heard(slug),
            test=test,
            own=own,
            gauges=checks_gate.Gauges(
                load=lambda: self.load, clock=lambda: self.now, sleep=lambda _: None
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

    def lines(self) -> list[bytes]:
        return (self.home / checks_place.LOG).read_bytes().splitlines()


def heard(gate: checks_gate.Gate) -> Heard:
    teller = gate.teller
    assert isinstance(teller, Heard)
    return teller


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
        for gate in made.gates:
            gate.left()
            gate.freed()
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
    export = machine.waiting(EXPORT, test=True)
    assert not machine.looks(export)
    wait, position = heard(export).waits[-1]
    assert (wait.held, position) == (2, 1)
    assert heard(export).fenced() == (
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
    assert checks_line.look(line, gift, None).go
    behind = checks_line.look(line, receipt, None)
    assert (behind.behind, behind.why) == (EXPORT, "longer")


def test_a_wait_for_a_place_after_the_count_went_down_names_both_numbers() -> None:
    wait = checks_said.Wait(load=LOAD, places=2, held=3)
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


# The gate of 2026-12-12, criterion 1: a machine whose file names no count has 1 place of each
# kind. The landing of task A runs its checks and a builder of task B runs `lem fence`, both at
# once; the landing of task C, two minutes later, waits for the one landings' place, and starts
# when A's checks end.


def test_criterion_1_with_no_count_a_landing_and_a_test_run_go_at_once_and_the_next_landing_waits(
    machine: Machine,
) -> None:
    machine.settings(None)
    landing_a = machine.waiting(TASK_A, test=False)
    builder_b = machine.waiting(TASK_B, test=True)
    assert machine.looks(landing_a)
    assert machine.looks(builder_b)
    machine.now += 120
    landing_c = machine.waiting(TASK_C, test=False)
    assert not machine.looks(landing_c)
    assert (heard(landing_c).last().held, heard(landing_c).last().places) == (1, 1)
    landing_a.freed()
    assert machine.looks(landing_c)
    assert builder_b.place is not None
    takes = [line for line in map(json.loads, machine.lines()) if line["act"] == "take"]
    assert [
        (one["kind"], one["task"], one["held"], one["places"]) for one in takes
    ] == [
        ("landing", TASK_A, 1, 1),
        ("test", TASK_B, 1, 1),
        ("landing", TASK_C, 1, 1),
    ]


# Criterion 2: at a load of 55, on a machine whose file still says `start = 40`, a run whose place
# is free and whose turn it is starts at once; a run that waits says it waits for a place or for
# its turn, in the owner's line and in its agent's, and never names the load.


def test_criterion_2_at_a_load_of_55_a_free_place_starts_at_once_and_a_wait_never_names_the_load(
    machine: Machine,
) -> None:
    machine.settings("[load]\nstart = 40\nslots = 1\n")
    machine.load = HIGH
    landing_a = machine.waiting(TASK_A, test=False)
    builder_b = machine.waiting(TASK_B, test=True)
    assert machine.looks(landing_a)
    assert machine.looks(builder_b)
    machine.now += 120
    landing_c = machine.waiting(TASK_C, test=False)
    builder_e = machine.waiting(TASK_E, test=True)
    machine.now += 1
    landing_d = machine.waiting(TASK_D, test=False)
    builder_f = machine.waiting(TASK_F, test=True)
    for gate in (landing_c, landing_d, builder_e, builder_f):
        assert not machine.looks(gate), gate.slug
    assert heard(landing_c).last().held == 1
    assert heard(landing_d).last().behind == TASK_C
    assert heard(builder_e).last().held == 1
    assert heard(builder_f).last().behind == TASK_E
    lines = (
        heard(landing_c).said(),
        heard(landing_d).said(),
        heard(builder_e).fenced(),
        heard(builder_f).fenced(),
    )
    for line in lines:
        assert "the load" not in line, line
        assert f"{HIGH:g}" not in line, line


# Criterion 3: the landing of task C starts when A frees the place, 10 seconds after A started.


def test_criterion_3_a_landing_starts_when_the_place_frees_less_than_a_minute_after_the_last_start(
    machine: Machine,
) -> None:
    machine.settings("[load]\nslots = 1\n")
    landing_a = machine.waiting(TASK_A, test=False)
    assert machine.looks(landing_a)
    machine.now += 1
    landing_c = machine.waiting(TASK_C, test=False)
    assert not machine.looks(landing_c)
    assert heard(landing_c).last().held == 1
    machine.now += 9
    landing_a.freed()
    assert machine.looks(landing_c)
    assert landing_c.place is not None


# A landing behind a first that waits for a place waits behind it (question 7 of the talk of
# 2026-12-08's plan; moved from test_spacing.py by question 7 of the talk of 2026-12-12's).


def test_a_landing_behind_a_first_that_waits_for_a_place_says_it_waits_behind_it(
    machine: Machine,
) -> None:
    machine.settings("[load]\nstart = 40\nslots = 1\n")
    assert machine.looks(machine.waiting(GIFT, test=False))
    machine.now += 70
    first = machine.waiting(EXPORT, test=False)
    behind = machine.waiting(RECEIPT, test=False)
    assert not machine.looks(first)
    assert not machine.looks(behind)
    assert heard(first).last().held == 1
    assert heard(behind).last().behind == EXPORT


# Criterion 6: a journal wait of the release before, 0.4.30, read on this release's board, and
# each wait this release writes read in 0.4.30's types, with each key its `shown` reads.


class CheckWaitBefore(msgspec.Struct, kw_only=True, tag="check-wait", tag_field="kind"):
    """A journal wait as 0.4.30 reads it, its `CheckWait` copied as it was; unknown keys read
    past."""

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
    serial: Literal["wait", "end"] | None = None
    starts_in: int | None = None


def old_wait(**keys: object) -> CheckWait:
    """A journal wait of 0.4.30, read from its JSON by this release's journal type."""
    written = {"kind": "check-wait", "at": "2026-12-08T10:00:00Z", "run": RUN, **keys}
    return msgspec.json.decode(json.dumps(written), type=CheckWait)


def test_criterion_6_an_old_wait_for_the_load_shows_and_the_release_before_reads_each_new_wait(
    machine: Machine,
) -> None:
    say = f"{GIFT}: the checks wait for the load: 45, they start below 40"
    old = old_wait(reason="load", load=45.0, start_below=40.0, position=1, say=say)
    assert "45" in telling.checks_wait(old)
    assert "45" in tell_landing.waits_for(old)
    shown = checks_waits.shown(old)
    assert shown is not None
    assert shown.say == say
    machine.settings("[load]\nstart = 40\nslots = 1\n")
    assert machine.looks(machine.waiting(TASK_A, test=False))
    landing_c = machine.waiting(TASK_C, test=False)
    machine.now += 1
    landing_d = machine.waiting(TASK_D, test=False)
    assert not machine.looks(landing_c)
    assert not machine.looks(landing_d)
    for gate, reason in ((landing_c, "load"), (landing_d, "behind")):
        wait, position = heard(gate).waits[-1]
        entry = checks_waits.wait_of(wait, gate.slug, position, machine.now, run=RUN)
        written = msgspec.json.encode(entry)
        before = msgspec.json.decode(written, type=CheckWaitBefore)
        assert before.reason == reason
        assert (before.load, before.start_below) == (LOAD, 0), before
        assert before.say is not None
        assert {"at", "reason", "load", "start_below", "say", "run"} <= set(
            json.loads(written)
        )


# A wait of 0.4.30 for its turn to start, which this release writes no more, still shows on the
# board and in the status (moved from test_spacing.py by question 7 of the talk of 2026-12-12).


def test_an_old_wait_for_the_turn_shows_on_the_board_and_in_the_status() -> None:
    say = (
        f"{EXPORT}: the checks wait for their turn to start; {GIFT} started less than a "
        "minute ago, and the next start is in 40 s"
    )
    entry = old_wait(
        reason="after",
        load=4.0,
        start_below=40.0,
        after=GIFT,
        position=2,
        places=2,
        starts_in=40,
        say=say,
    )
    assert telling.checks_wait(entry) == (
        "Waits for its turn to start; the next start in 40 s"
    )
    assert tell_landing.waits_for(entry) == (
        "for their turn to start; the next start in 40 s"
    )
    shown = checks_waits.shown(entry)
    assert shown is not None
    assert (shown.wait.after, shown.wait.starts_in, shown.say) == (GIFT, 40, say)


# Criterion 8 of 2026-12-12's wake: a test run of the release before, 0.4.30, in a process of its
# own, as 0.4.30's `checks_place.Held` takes and frees a place: the `flock` of the place file, its
# process id in it, and a line of `places.log` at the take and at the free. It holds the place
# until its standard input closes.
OLD_RUN = """
import fcntl, json, os, sys

place, log, repo = sys.argv[1:4]


def logged(act, held):
    line = {
        "at": "2026-12-12T10:00:00Z", "act": act, "place": 1, "held": held, "places": 1,
        "kind": "test", "task": "receipt-pdf", "repo": repo, "pid": os.getpid(), "outside": 0,
    }
    with open(log, "ab") as stream:
        stream.write(json.dumps(line).encode() + b"\\n")


stream = open(place, "a+", encoding="utf-8")
fcntl.flock(stream, fcntl.LOCK_EX)
stream.seek(0)
stream.truncate()
stream.write(str(os.getpid()))
stream.flush()
logged("take", 1)
print("held", flush=True)
sys.stdin.read()
stream.close()
logged("free", 0)
"""
# How long a case lets the old run take to end once its input closes, in seconds.
ENDS = 60


def test_criterion_8_a_run_of_this_release_starts_within_a_second_after_a_0_4_30_run_frees_the_place(
    machine: Machine,
) -> None:
    machine.settings("[load]\nslots = 1\n")
    folder = checks_place.folder_of(machine.home, test=True)
    folder.mkdir(parents=True)
    old = subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-c",
            OLD_RUN,
            str(folder / f"1{checks_place.LOCK}"),
            str(machine.home / checks_place.LOG),
            str(machine.repo),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    assert old.stdin is not None
    assert old.stdout is not None
    try:
        assert old.stdout.readline() == "held\n"
        export = machine.waiting(EXPORT, test=True)
        # The seconds of each step of the pause of this release's run, from the old run's end:
        # its first step ends the old run.
        steps: list[float] = []

        def ended_at_the_first_step(seconds: float) -> None:
            if not steps:
                old.stdin.close()
                assert old.wait(timeout=ENDS) == 0
            steps.append(seconds)

        export.gauges = checks_gate.Gauges(
            load=lambda: LOAD, clock=lambda: SINCE, sleep=ended_at_the_first_step
        )
        assert not machine.looks(export)
        assert steps, "the run that waits did not pause"
        assert any(machine.looks(export) for _ in range(2))
        assert sum(steps) < 1.0, steps
        assert export.place is not None
        assert export.place.line.place == 1
    finally:
        if old.poll() is None:
            old.kill()
            old.wait(timeout=ENDS)
