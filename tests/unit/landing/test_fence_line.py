"""A test run of a task's agent in the machine's one line of the gate: a landing goes before it
whatever came first, and its wait is told on standard error in the words its agent reads
(criteria 4 and 5 of `docs/plans/2026-11-30-load-fence-on-test-commands.md`); a landing that
waits for a place says so in the journal and on the board. An entry and a journal wait of the
form the release before wrote still read, and what this release writes keeps that form."""

import fcntl
import json
import subprocess
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import IO, TYPE_CHECKING, Literal

import msgspec
import pytest

from fakes.records import record
from lem.app.landing import (
    checks_gate,
    checks_place,
    checks_queue,
    checks_tellers,
    checks_waits,
    checks_wanted,
)
from lem.board.views import telling
from lem.board.views.activity import tell_landing
from lem.model.landing import checks_line, checks_said
from lem.records.journal.landing import CheckWait
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

GIFT = "gift-note"
EXPORT = "export-notes"
RECEIPT = "receipt"


def at(clock: str) -> float:
    """The time of `clock`, `HH:MM` UTC of the story's day, in seconds of the epoch."""
    hours, minutes = map(int, clock.split(":"))
    return datetime(2026, 11, 30, hours, minutes, tzinfo=UTC).timestamp()


@dataclass
class Line:
    """The line in a home of its own, beside a throwaway repository with Lem set up; each run
    is an entry with a process id of its own, held by an open file of this process."""

    home: Path
    repo: Path
    lock: IO[str]
    pids: Iterator[int] = field(default_factory=lambda: iter(range(91001, 91100)))
    own: list[checks_queue.Own] = field(default_factory=list)

    @property
    def folder(self) -> Path:
        return self.home / checks_gate.LINE

    def join(self, slug: str, clock: str, *, test: bool = False) -> checks_queue.Own:
        entry = checks_line.Entry(
            task=slug, repo=str(self.repo), since=at(clock), test=test
        )
        made = checks_queue.joined(self.folder, entry, next(self.pids))
        self.own.append(made)
        return made

    def look(self, own: checks_queue.Own, load: float = 31.0) -> checks_line.Look:
        found = checks_wanted.seen(self.folder, own, (load, 40.0), None)
        if found.look.go:
            checks_queue.leave(own)
        return found.look

    def leave(self, own: checks_queue.Own) -> None:
        checks_queue.leave(own)
        self.own.remove(own)


@pytest.fixture
def line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Line]:
    home = tmp_path / "home"
    home.mkdir()
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    monkeypatch.setattr(checks_gate.folders, "home_for_writing", lambda environ: home)
    with (home / checks_gate.LOCK).open("a+", encoding="utf-8") as lock:
        made = Line(home=home, repo=repo, lock=lock)
        yield made
        for own in made.own:
            checks_queue.leave(own)


def entry(slug: str, clock: str, *, test: bool = False) -> checks_line.Entry:
    return checks_line.Entry(task=slug, repo="/r/shop", since=at(clock), test=test)


# Criterion 5: a landing's checks that wait start before a builder's test that waits.


def test_a_landing_goes_before_a_test_run_that_waits_longer() -> None:
    gift, export = entry(GIFT, "18:40"), entry(EXPORT, "18:35", test=True)
    first, second = checks_line.order((export, gift))
    assert (first.task, second.task) == (GIFT, EXPORT)
    assert checks_line.why(first, second) == "landing"
    wanted = msgspec.structs.replace(entry(EXPORT, "18:30", test=True), wanted=True)
    assert checks_line.order((wanted, gift))[0].task == GIFT


def test_two_test_runs_keep_the_order_of_their_waits() -> None:
    later, earlier = entry(GIFT, "18:40", test=True), entry(EXPORT, "18:35", test=True)
    first, second = checks_line.order((later, earlier))
    assert (first.task, checks_line.why(first, second)) == (EXPORT, "longer")


def test_the_checks_of_gift_note_start_first_when_the_load_goes_below_forty(
    line: Line,
) -> None:
    export = line.join(EXPORT, "18:35", test=True)
    gift = line.join(GIFT, "18:40")
    behind = line.look(export, load=96)
    assert (behind.go, behind.reason, behind.behind, behind.why) == (
        False,
        "behind",
        GIFT,
        "landing",
    )
    assert line.look(gift, load=96).reason == "load"
    assert line.look(export).behind == GIFT
    assert line.look(gift).go
    assert line.look(export).go


def test_a_task_that_waits_for_a_landing_does_not_make_its_test_run_wanted(
    line: Line,
) -> None:
    state = places.state_of(line.repo)
    tasks.create(state, record("board-filters", status="queued", after=(EXPORT,)))
    test = line.join(EXPORT, "18:35", test=True)
    landing = line.join(EXPORT, "18:50")
    marked, _ = checks_wanted.wanted((test.entry, landing.entry), landing.entry)
    assert [(one.test, one.wanted) for one in marked] == [(True, False), (False, True)]


# Criterion 4: a test run that waits tells the load and the runs ahead of it, again every five
# minutes, on standard error.


@dataclass
class Steps:
    """The load each look reads, the clock, and what each pause does before the next look."""

    loads: list[float]
    clock: float
    pauses: list[Callable[[], None]]

    def gauges(self) -> checks_gate.Gauges:
        return checks_gate.Gauges(
            load=lambda: self.loads.pop(0), clock=lambda: self.clock, sleep=self.sleep
        )

    def sleep(self, seconds: float) -> None:
        self.clock += seconds
        self.pauses.pop(0)()


def test_a_test_run_that_waits_tells_the_load_and_the_runs_ahead_again_every_five_minutes(
    line: Line, capsys: pytest.CaptureFixture[str]
) -> None:
    gift = line.join(GIFT, "18:40")
    receipt = line.join(RECEIPT, "18:41")

    def wait_five_minutes() -> None:
        steps.clock += checks_gate.SAY - checks_gate.LOOK

    steps = Steps(
        loads=[96.0, 96.0, 96.0, 96.0, 31.0],
        clock=at("18:42"),
        pauses=[
            lambda: None,
            wait_five_minutes,
            lambda: line.leave(receipt),
            lambda: line.leave(gift),
        ],
    )
    gate = checks_gate.Gate(
        slug=EXPORT,
        repo=line.repo,
        teller=checks_tellers.Spoken(),
        test=True,
        gauges=steps.gauges(),
    )
    assert gate.passed() is True
    gate.freed()
    assert capsys.readouterr().err.splitlines() == [
        "lem fence: the load is 96, above 40; 2 runs wait before this one",
        "lem fence: the load is 96, above 40; 2 runs wait before this one",
        "lem fence: the load is 96, above 40; 1 run waits before this one",
    ]
    assert sorted(path.name for path in line.folder.glob("*.json")) == []


def test_the_line_of_a_test_run_for_each_wait() -> None:
    def said(position: int, **wait: object) -> str:
        made = msgspec.convert({"load": 31, "start": 40, **wait}, checks_said.Wait)
        return checks_said.fenced(made, position)

    assert (
        said(1, load=40) == "the load is 40, not below 40; no run waits before this one"
    )
    assert said(1, load=40.5) == (
        "the load is 40.5, above 40; no run waits before this one"
    )
    assert said(2, behind=GIFT, why="landing") == (
        "the load is 31, below 40; 1 run waits before this one"
    )
    assert said(1, places=2, held=2) == (
        "waits for a place, 2 of 2 are held; no run waits before this one"
    )
    assert said(3, start=0, places=2, behind=GIFT, why="landing") == (
        "waits for its turn; 2 runs wait before this one"
    )


# A landing that waits for a place says so, in the journal and on the board.


def test_a_landing_that_waits_for_a_place_names_it_in_the_journal_and_on_the_board(
    line: Line,
) -> None:
    (line.home / "machine.toml").write_text("[load]\nslots = 1\n")
    (line.home / checks_place.FOLDER).mkdir()
    # Another run's process holds the one place, as its open lock file.
    holder = (line.home / checks_place.FOLDER / "1.lock").open("a+")
    fcntl.flock(holder, fcntl.LOCK_EX)
    state = places.state_of(line.repo)
    tasks.create(state, record(GIFT, status="landing"))
    workspace = places.Workspace(
        checkout=line.repo, lem=line.repo / ".lem", state=state
    )

    def free_the_place() -> None:
        holder.close()

    steps = Steps(loads=[31.0, 31.0], clock=at("18:45"), pauses=[free_the_place])
    gate = checks_gate.landing(GIFT, workspace, run="new")
    gate.gauges = steps.gauges()
    assert gate.passed() is True
    gate.freed()
    waits = [
        one for one in tasks.read(state, GIFT).journal if isinstance(one, CheckWait)
    ]
    assert len(waits) == 1
    wait = waits[0]
    assert (wait.reason, wait.places, wait.held) == ("load", 1, 1)
    assert wait.say == (
        "gift-note: the checks wait for a place: 1 of 1 are held; they start when a place "
        "is free and the load is below 40"
    )
    assert telling.checks_wait(wait) == "Its checks wait for a place: 1 of 1 are held"
    assert tell_landing.waits_for(wait) == "for a place: 1 of 1 are held"


def test_a_wait_a_minute_after_a_start_that_the_release_before_wrote_keeps_its_words() -> (
    None
):
    wait = CheckWait(
        at=datetime(2026, 11, 30, 18, 45, tzinfo=UTC), reason="after", after=GIFT
    )
    assert telling.checks_wait(wait) == (
        "Its checks wait a minute after the checks of gift-note started"
    )
    assert (
        tell_landing.waits_for(wait) == "a minute after the checks of gift-note started"
    )
    test = msgspec.structs.replace(wait, test=True)
    assert tell_landing.waits_for(test) == (
        "a minute after a test run of gift-note started"
    )


# The two-release rule (AGENTS.md): the release before reads an entry of the line and a journal
# wait as this release writes them.


class CheckWaitBefore(msgspec.Struct, kw_only=True, tag="check-wait", tag_field="kind"):
    """A journal wait as the release before (0.4.5) reads it: its keys and its reasons, unknown
    keys read past."""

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


def test_an_entry_of_the_release_before_reads_and_a_landings_keeps_its_form() -> None:
    old_entry = {"task": GIFT, "repo": "/r/shop", "since": at("18:40")}
    read = checks_queue.entry_of(json.dumps(old_entry))
    assert read == checks_line.Entry(task=GIFT, repo="/r/shop", since=at("18:40"))
    assert read is not None and not read.test
    assert json.loads(msgspec.json.encode(read)) == old_entry
    test = json.loads(msgspec.json.encode(entry(EXPORT, "18:35", test=True)))
    assert set(old_entry) < set(test)
    assert test["test"] is True


def test_a_journal_wait_of_either_release_reads_in_the_other() -> None:
    old = {
        "kind": "check-wait",
        "at": "2026-11-30T18:45:20Z",
        "reason": "after",
        "load": 31.0,
        "start_below": 40.0,
        "position": 1,
        "after": GIFT,
        "say": "export-notes: the checks wait a minute after the checks of gift-note started",
    }
    read = msgspec.json.decode(json.dumps(old), type=CheckWait)
    assert json.loads(msgspec.json.encode(read)) == old
    place = checks_said.Wait(load=12, start=40, places=2, held=2)
    written = msgspec.json.encode(
        checks_waits.wait_of(place, EXPORT, 1, at("18:45"), run="new")
    )
    before = msgspec.json.decode(written, type=CheckWaitBefore)
    assert (before.reason, before.load, before.start_below) == ("load", 12, 40)
    assert before.say == checks_said.waiting(EXPORT, place)
    assert {"places", "held"} <= set(json.loads(written))
