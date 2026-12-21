"""`lem seat prompt SLUG reviewer --pane-id TOKEN --said WORDS`, and `lem session wait` on the
hold it puts, on stand-ins (`docs/plans/2026-12-21-resume-the-plan-talk.md`, task 1, cases (a)
and (b); criteria 1 to 4).

The command runs in the pair's session of a stand-in terminal, whose verb `text(session, pane)`
gives the visible screen of the pane that holds the stable token `pane`; its end is `ready`,
`gone` or `cleared`. Each pause (`time.sleep`) reads the record as "Waits for you" reads it, then
takes the row's next step. A row with an `entry` starts with the hold of a command stopped after
its put, which the next one adopts. A `Waits` row runs the lead's wait on a step hold, with a
clock that each pause moves 10 minutes on. The new command is imported in its own
rows only, so that a wait row fails on the base on its own assertions.
"""

import importlib
import os
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, NamedTuple

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.sessions import here
from lem.app.sessions.waiting import Waited
from lem.cli.session import wait
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.model.landing import waits_for
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.ports.terminal import Pane, Unreadable
from lem.store import tasks
from unit.sessions.terminal import LookingTerminal
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground
    from lem.records.holds import Hold
    from lem.records.record import Record

SLUG = "keep-the-experts-answers"
PAIR = Pane(id="S-PAIR", name=f"{SLUG} · plan talk", workspace="W-1")
# The stable tokens of the pair's panes: the reviewer's on the right, the defender's on the left.
REVIEWER = "B5E0F1C2-7A3D-4E59-9C10-REVIEWER0001"
DEFENDER = "A1D4E7F0-2B6C-4D88-8E21-DEFENDER0001"
WORDS = "Hooks need review"
CODEX: Foreground = ("/opt/homebrew/bin/codex", "--model", "gpt-6.3-astra")
CLAUDE: Foreground = ("/opt/homebrew/bin/claude",)
SHELL: Foreground = ()
ASKING = (
    "Hooks need review: 4 hooks are new or changed\n\n"
    "› 1. Review hooks\n  2. Trust all and continue\n  3. Quit\n"
)
READY = "› Ask Codex to do anything\n\n  gpt-6.3-astra high · 100% left\n"
PROMPT_OF_SHELL = "~/Projects/shop main % \n"
# Looks with no step left before the stand-in stops a command that never ends.
SPARE = 8
# The wait rows: the lead's `--until`, the clock's start and its pause, and the pauses after the
# last step before the stand-in stops a wait that never ends.
LEAD = "planned,held,blocked"
START = datetime(2026, 12, 21, 1, 0, tzinfo=UTC)
PAUSE = timedelta(minutes=10)
WAIT_SPARE = 12


@dataclass
class PromptTerminal(LookingTerminal):
    """The pair's session, with the visible screen of each pane by its stable token."""

    screens: dict[str, str] = field(default_factory=dict)

    def text(self, session: str, pane: str) -> str | Unreadable:
        """The visible screen of the pane of `session` that holds `pane` now."""
        self.known(session)
        if pane not in self.slots:
            return ""
        return self.screens.get(pane, "")

    def holds_program(self, token: str, ground: Foreground) -> None:
        """The pane that holds `token` now runs `ground`."""
        programs = self.grounds if self.slots[token] == "left" else self.splits
        programs[PAIR.id] = ground


@dataclass
class World:
    """The workspace, the stand-in terminal, the clock, and what each pause saw and did."""

    place: Here
    terminal: PromptTerminal
    steps: list[Callable[[World], None]]
    now: datetime = MOMENT
    seen: list[Record] = field(default_factory=list)
    # The record as the last step of the row wrote it, when one wrote it.
    written: Record | None = None

    def tick(self) -> datetime:
        """The stand-in clock."""
        return self.now

    def pause(self, _seconds: float) -> None:
        """One pause of the command: the record as the row reads it, then the row's next step."""
        if len(self.seen) >= len(self.steps) + SPARE:
            raise AssertionError("the command did not end after the row's last step")
        self.seen.append(tasks.read(self.place.where.state, SLUG))
        self.now = self.now + timedelta(seconds=10)
        if len(self.seen) <= len(self.steps):
            self.steps[len(self.seen) - 1](self)


def answered(world: World) -> None:
    """The owner picks an option: the prompt's words leave the screen and Codex is ready."""
    world.terminal.screens[REVIEWER] = READY


def closed_agent(world: World) -> None:
    """The reviewer's agent ends at his answer, and its pane shows a shell."""
    world.terminal.holds_program(REVIEWER, SHELL)
    world.terminal.screens[REVIEWER] = PROMPT_OF_SHELL


def closed_pane(world: World) -> None:
    """The reviewer's pane closes: no pane of the session holds its token."""
    del world.terminal.slots[REVIEWER]


def swapped(world: World) -> None:
    """The owner swaps the pair's panes: each token, and its program, moves to the other side."""
    terminal = world.terminal
    terminal.slots = {REVIEWER: "left", DEFENDER: "right"}
    left, right = terminal.grounds[PAIR.id], terminal.splits[PAIR.id]
    terminal.grounds[PAIR.id], terminal.splits[PAIR.id] = right, left


def waits(_world: World) -> None:
    """The prompt still waits for him."""


def dropped(world: World) -> None:
    """The owner drops the task during the wait, which clears its hold."""
    world.written = tasks.applied(
        world.place.where.state,
        SLUG,
        lambda record: replace(
            record, task=replace(record.task, status="dropped", hold=None)
        ),
    )


def stopped(world: World) -> None:
    """A command before was stopped after its put, an hour ago: the prompt's hold stands."""
    hold = waits_for.of_prompt(
        words=WORDS, side="right", session=PAIR.name, now=MOMENT - timedelta(hours=1)
    )
    world.written = tasks.applied(
        world.place.where.state, SLUG, lambda record: waits_for.put(record, hold)
    )


def newer(world: World) -> None:
    """A move clears the command's hold, and a defender that starts again puts the same prompt's
    hold anew, an hour later."""
    state = world.place.where.state
    hold = world.seen[-1].task.hold
    assert hold is not None
    cleared = tasks.applied(
        state,
        SLUG,
        lambda record: replace(record, task=replace(record.task, hold=None)),
    )
    assert cleared.task.hold is None
    again = replace(hold, since=hold.since + timedelta(hours=1))
    world.written = tasks.applied(
        state,
        SLUG,
        lambda record: replace(record, task=replace(record.task, hold=again)),
    )


class Case(NamedTuple):
    """A row: the reviewer's program and screen at the first look, the step of each pause, the
    command's end, the record it leaves: `lifted`, `untouched` or `left` (a write of the row's
    own after the command's last), and the steps taken before the command starts."""

    ground: Foreground
    screen: str
    steps: tuple[Callable[[World], None], ...]
    end: str
    after: str
    entry: tuple[Callable[[World], None], ...] = ()


CASES = [
    pytest.param(
        Case(CODEX, ASKING, (answered,), "ready", "lifted"),
        id="answered-ready",
    ),
    pytest.param(
        Case(
            CODEX,
            ASKING,
            (waits, waits, waits, waits, waits, answered),
            "ready",
            "lifted",
        ),
        id="waits-keeps-its-row",
    ),
    pytest.param(
        Case(CODEX, ASKING, (closed_agent,), "gone", "lifted"),
        id="agent-ended-gone-not-ready",
    ),
    pytest.param(
        Case(CODEX, ASKING, (closed_pane,), "gone", "lifted"),
        id="pane-closed-gone",
    ),
    pytest.param(
        Case(CODEX, ASKING, (swapped, answered), "ready", "lifted"),
        id="swap-then-ready-by-token",
    ),
    pytest.param(
        Case(CODEX, ASKING, (swapped, closed_agent), "gone", "lifted"),
        id="swap-then-gone-by-token",
    ),
    pytest.param(
        Case(SHELL, PROMPT_OF_SHELL, (), "gone", "untouched"),
        id="first-look-shell-no-hold",
    ),
    pytest.param(
        Case(CODEX, READY, (), "ready", "untouched"),
        id="first-look-no-prompt-no-hold",
    ),
    pytest.param(
        Case(CODEX, ASKING, (dropped,), "cleared", "left"),
        id="dropped-cleared-no-write",
    ),
    pytest.param(
        Case(CODEX, ASKING, (newer,), "cleared", "left"),
        id="newer-hold-cleared-and-kept",
    ),
    pytest.param(
        Case(CODEX, ASKING, (), "ready", "lifted", entry=(stopped, answered)),
        id="stopped-then-answered-ready-adopts",
    ),
    pytest.param(
        Case(CODEX, ASKING, (), "gone", "lifted", entry=(stopped, closed_agent)),
        id="stopped-then-agent-ended-gone-adopts",
    ),
    pytest.param(
        Case(CODEX, ASKING, (), "gone", "lifted", entry=(stopped, closed_pane)),
        id="stopped-then-pane-closed-gone-adopts",
    ),
    pytest.param(
        Case(CODEX, ASKING, (waits, newer), "cleared", "left", entry=(stopped,)),
        id="stopped-adopted-then-newer-hold-cleared-and-kept",
    ),
]


def world_of(tmp_path: Path, case: Case) -> World:
    """The pair's session of `SLUG` in its plan talk: the defender's Claude Code on the left, the
    reviewer's pane on the right with the row's program and screen."""
    terminal = PromptTerminal(panes={PAIR.id: PAIR}, caller=PAIR.id)
    terminal.slots = {DEFENDER: "left", REVIEWER: "right"}
    terminal.grounds[PAIR.id] = CLAUDE
    terminal.splits[PAIR.id] = case.ground
    terminal.screens = {REVIEWER: case.screen, DEFENDER: "› the defender's turn\n"}
    place = here_of(tmp_path / "checkout", terminal)
    made(place, SLUG, status="building", lead="session")
    world = World(place=place, terminal=terminal, steps=list(case.steps))
    for step in case.entry:
        step(world)
    return world


def settings_of(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[Path, bytes]:
    """Stand-ins of the agents' settings and trust, in the repository and in the owner's home,
    which the command must leave as they are; each file by its bytes."""
    home = tmp_path / "owner"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("CODEX_HOME", str(home / ".codex"))
    checkout = tmp_path / "checkout"
    files = {
        home
        / ".codex"
        / "config.toml": b'[projects."/shop"]\ntrust_level = "trusted"\n',
        home / ".claude" / "settings.json": b"{}\n",
        checkout / ".codex" / "config.toml": b"[features]\n",
        checkout / ".claude" / "settings.json": b"{}\n",
    }
    for path, body in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return files


def end_of(result: object) -> str:
    """The end the command's result carries, as `end`."""
    if isinstance(result, Envelope):
        assert result.outcome is not None
        outcome = msgspec.json.decode(result.outcome)
    else:
        outcome = msgspec.to_builtins(result)
    return outcome["end"]


def held_rows(record: Record) -> list[str]:
    """The kinds of the rows of "Waits for you" that a hold of the task gives."""
    found = waiting.rows((Look(record=record),), now=MOMENT + timedelta(minutes=1))
    return [row.kind for row in found if row.kind == "blocked"]


def the_prompts_hold(hold: Hold | None) -> None:
    """The hold names the prompt, the side it was on at the put and the pair's session, never
    the token."""
    assert hold is not None
    why = getattr(hold, "why", "")
    assert WORDS in why
    assert PAIR.name in why
    assert "right" in why
    assert REVIEWER not in why


@dataclass
class Clocked:
    """The workspace of a wait row, its stand-in terminal, the stand-in clock, and the step
    each pause takes, by its number."""

    place: Here
    terminal: PromptTerminal
    steps: dict[int, str]
    now: datetime = START
    pauses: int = 0
    lifted: datetime | None = None

    def tick(self) -> datetime:
        """The stand-in clock."""
        return self.now

    def pause(self, _seconds: float) -> None:
        """One pause of the wait: 10 minutes on, then the step of this pause, if any."""
        self.pauses += 1
        if self.pauses > max(self.steps, default=0) + WAIT_SPARE:
            raise AssertionError("the wait did not end")
        self.now += PAUSE
        step = self.steps.get(self.pauses)
        if step == "lift":
            self.lifted = self.now
            self.changed(hold=None)
        elif step == "planned":
            self.changed(status="planned")
        elif step == "promoted":
            self.promoted()

    def promoted(self) -> None:
        """The defender's agent ends, and agterm moves the reviewer's terminal, Codex at its
        prompt, into the left pane of the pair: no pane holds the defender's token."""
        terminal = self.terminal
        terminal.slots = {REVIEWER: "left"}
        terminal.panes[PAIR.id] = replace(PAIR, left=REVIEWER)
        terminal.grounds[PAIR.id] = CODEX
        terminal.splits.pop(PAIR.id)

    def changed(self, **fields: object) -> None:
        """The task's record with `fields` over its task, as the command or the lead writes it."""
        tasks.applied(
            self.place.where.state,
            SLUG,
            lambda record: replace(record, task=replace(record.task, **fields)),
        )


class Waits(NamedTuple):
    """A wait row: `--until`, whether the talk's quiet file is named, the pause that lifts the
    hold, the one that ends the talk and the one at which the defender's agent ends, the status
    and the hold word the wait ends with, whether it ends on the quiet file, and whether
    `--companion` names the pair's session, so that the wait ends `gone`."""

    until: str
    quiet: bool
    steps: dict[int, str]
    status: str
    hold: str | None
    by_quiet: bool
    gone: bool = False


WAITS = [
    pytest.param(
        Waits(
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
        Waits(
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
        Waits(
            LEAD,
            quiet=True,
            steps={2: "promoted"},
            status="building",
            hold=None,
            by_quiet=False,
            gone=True,
        ),
        id="lead-ends-gone-when-the-reviewer-takes-the-dead-defenders-pane",
    ),
]


def prompted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: Case) -> None:
    """A row of the command: its end, the hold at each pause and after, and nothing typed,
    opened, closed, marked or renamed, and no setting or trust file touched."""
    prompt = importlib.import_module("lem.cli.seat.prompt")
    files = settings_of(tmp_path, monkeypatch)
    world = world_of(tmp_path, case)
    monkeypatch.setattr(here, "local", lambda _folder: world.place)
    monkeypatch.setattr(clock, "now", world.tick)
    monkeypatch.setattr("time.sleep", world.pause)
    state = world.place.where.state
    before = tasks.read(state, SLUG)
    call = prompt.Call(slug=SLUG, role="reviewer", pane_id=REVIEWER, said=WORDS)
    ended = end_of(prompt.run(call))
    after = tasks.read(state, SLUG)
    assert ended == case.end
    held = world.seen[: len(case.steps)]
    # The hold of each pause: a stopped command's, which the command adopts with its `since`,
    # or the one it put.
    kept = before.task.hold or (held[0].task.hold if held else None)
    for seen in held:
        assert waits_for.step_of(seen.task) is not None
        assert waits_for.prompt_of(seen.task, WORDS) is not None
        assert held_rows(seen) == ["blocked"]
        assert seen.task.hold == kept
    if kept is not None:
        the_prompts_hold(kept)
    if case.after == "untouched":
        assert after.revision == before.revision
    elif case.after == "lifted":
        assert (after.task.status, after.task.hold) == ("building", None)
        last = held[-1] if held else before
        assert len(after.journal) == len(last.journal) + 1
    else:
        assert world.written is not None
        assert after.revision == world.written.revision
        assert after.task.hold == world.written.task.hold
    terminal = world.terminal
    assert (terminal.sent, terminal.openings, terminal.close_calls) == ([], [], [])
    assert (terminal.marks, terminal.renamed) == ({}, [])
    assert {path: path.read_bytes() for path in files} == files
    for folder in {path.parent for path in files}:
        assert set(folder.iterdir()) <= set(files)


def waited(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: Waits) -> None:
    """A wait row: `lem session wait` on a task that holds for the owner's step, with the
    talk's quiet file two hours old, in a pair's session with the defender's Claude Code on the
    left and Codex at its prompt on the right, ends as the row says."""
    terminal = PromptTerminal(
        panes={PAIR.id: replace(PAIR, left=DEFENDER)}, caller=PAIR.id
    )
    terminal.slots = {DEFENDER: "left", REVIEWER: "right"}
    terminal.grounds[PAIR.id] = CLAUDE
    terminal.splits[PAIR.id] = CODEX
    place = here_of(tmp_path / "checkout", terminal)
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
    world = Clocked(place=place, terminal=terminal, steps=case.steps)
    monkeypatch.setattr(here, "local", lambda _folder: place)
    monkeypatch.setattr(clock, "now", world.tick)
    monkeypatch.setattr("time.sleep", world.pause)
    call = wait.Call(
        slug=SLUG,
        until=case.until,
        quiet=str(quiet) if case.quiet else None,
        companion=PAIR.id if case.gone else None,
    )
    ended = wait.run(call)
    assert isinstance(ended, Waited)
    assert (ended.status, ended.hold, ended.quiet is not None, ended.gone) == (
        case.status,
        case.hold,
        case.by_quiet,
        case.gone,
    )
    if case.by_quiet:
        # The quiet counts from the last look that saw the hold, one pause before the lift.
        assert world.lifted is not None
        assert world.now - world.lifted >= timedelta(minutes=45) - PAUSE


@pytest.mark.parametrize("case", [*CASES, *WAITS])
def test_the_reviewers_prompt_holds_the_task_until_it_clears_and_a_wait_for_blocked_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: Case | Waits
) -> None:
    if isinstance(case, Waits):
        waited(tmp_path, monkeypatch, case)
    else:
        prompted(tmp_path, monkeypatch, case)
