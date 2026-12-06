"""The duty of the board server that sends again a wake for the owner's word that the terminal did
not take (`board/duties/missed.py`; `docs/plans/2026-12-06-his-inbox-words-always-answered.md`,
task 3): it wakes a task whose newest `Missed` line has no `Open` or `Wake` line after it, by the
order of the lines, while a live session carries the task; a wake that fails again waits the
retry. The sweep of "busy" that misses one task's wake wakes the next. A `missed` line is skipped
by the readers of Lem 0.4.24, and the guard and the feed read it as no work of the session."""

import os
from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.owner import busy
from lem.app.sessions import acts, guard_look, log, opening
from lem.app.sessions.guard_rule import Timeline
from lem.board.duties import missed
from lem.board.duties.memory import RETRY, Kept
from lem.board.views.activity import tell_sessions
from lem.kernel import clock, paths
from lem.records.base import Frozen, Moment
from lem.records.busy import Busy
from lem.store import tasks
from lem.store.retention import activity
from unit.asks import world as asks
from unit.board.duties.world import duty_of
from unit.owner import alone_world
from unit.sessions.deaf import deafened
from unit.sessions.terminal import LookingTerminal
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

SESSION = "session-1"
WOKE = (SESSION, f"lem: {SLUG} owner")
LATER = MOMENT + timedelta(minutes=5)
FAULT = "agtermctl: msg send to session-1:left got no answer"


def live(tmp_path: Path) -> tuple[Here, LookingTerminal]:
    """A task in its build with its live session, `session-1`, and the terminal."""
    here = here_of(tmp_path)
    made(here, status="building", lead="builder")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    return here, terminal


def miss(here: Here, at: Moment = LATER) -> None:
    """The wake of the task's session for the owner's word that the terminal did not take."""
    act = acts.Missed(at=at, session=SESSION, why="owner", said=FAULT)
    log.append(here.folder(SLUG), act)


def test_a_missed_wake_is_sent_once_while_the_session_lives(tmp_path: Path) -> None:
    here, terminal = live(tmp_path)
    miss(here)
    kept = Kept()
    missed.tick(duty_of(here, LATER, kept))
    missed.tick(duty_of(here, LATER + timedelta(minutes=1), kept))
    assert terminal.told == [WOKE]


def test_a_wake_in_the_second_of_the_miss_ends_it_by_the_order_of_the_lines(
    tmp_path: Path,
) -> None:
    here, terminal = live(tmp_path)
    miss(here)
    log.append(here.folder(SLUG), acts.Wake(at=LATER, session=SESSION, why="inbox"))
    missed.tick(duty_of(here, LATER))
    assert terminal.told == []


def test_a_miss_after_a_wake_of_its_second_is_still_due(tmp_path: Path) -> None:
    here, terminal = live(tmp_path)
    log.append(here.folder(SLUG), acts.Wake(at=LATER, session=SESSION, why="inbox"))
    miss(here)
    missed.tick(duty_of(here, LATER))
    assert terminal.told == [WOKE]


def test_a_session_opened_after_the_miss_is_not_woken(tmp_path: Path) -> None:
    here, terminal = live(tmp_path)
    miss(here)
    terminal.end_agent(SESSION)
    opening.open_session(here, SLUG, "dead", None, LATER)
    missed.tick(duty_of(here, LATER))
    assert (terminal.told, len(terminal.openings)) == ([], 2)


def test_a_miss_with_no_live_session_wakes_none_and_opens_none(tmp_path: Path) -> None:
    here, terminal = live(tmp_path)
    miss(here)
    terminal.end_agent(SESSION)
    missed.tick(duty_of(here, LATER))
    assert (terminal.told, len(terminal.openings)) == ([], 1)


def test_a_miss_of_a_task_that_ended_is_not_woken(tmp_path: Path) -> None:
    here, terminal = live(tmp_path)
    miss(here)
    found = tasks.read(here.where.state, SLUG)
    ended = msgspec.structs.replace(found.task, status="landed")
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: msgspec.structs.replace(one, task=ended),
        found.revision,
    )
    missed.tick(duty_of(here, LATER))
    assert terminal.told == []


def test_a_wake_that_fails_again_waits_the_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here, terminal = live(tmp_path)
    miss(here)
    deaf = deafened(terminal, monkeypatch, SESSION)
    kept = Kept()
    missed.tick(duty_of(here, LATER, kept))
    deaf.clear()
    missed.tick(duty_of(here, LATER + timedelta(minutes=1), kept))
    assert terminal.told == []
    missed.tick(duty_of(here, LATER + RETRY, kept))
    assert terminal.told == [WOKE]


def test_a_go_alone_whose_wake_went_leaves_the_duty_nothing(tmp_path: Path) -> None:
    world = alone_world.world_of(tmp_path / "shop")
    asks.task(world.checkout)
    opening.open_session(world.reach.here, alone_world.SLUG, "new", None, MOMENT)
    assert world.said("alone").tasks[0].woke
    told = list(world.terminal.told)
    missed.tick(duty_of(world.reach.here, LATER))
    assert world.terminal.told == told
    found = log.read(world.reach.here.folder(alone_world.SLUG))
    assert not any(isinstance(act, acts.Missed) for act in found)


def test_a_sweep_of_busy_that_misses_one_wake_wakes_the_next_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setattr(clock, "now", lambda: alone_world.MORNING)
    world = alone_world.world_of(tmp_path / "shop")
    export, gift = alone_world.SLUG, "gift-note-in-export"
    for slug in (export, gift):
        asks.task(world.checkout, slug=slug, status="building", hold=None)
        opening.open_session(world.reach.here, slug, "new", None, MOMENT)
    deafened(world.terminal, monkeypatch, SESSION)
    said = msgspec.convert(
        {"word": "busy", "at": alone_world.MORNING, "machine": "macbook"}, Busy
    )
    home = paths.home(os.environ)
    busy.busied(home, (world.checkout,), said, lambda _: world.reach, typed=True)
    assert world.terminal.told == [("session-2", f"lem: {gift} owner")]
    found = log.read(world.reach.here.folder(export))
    gone = [act for act in found if isinstance(act, acts.Missed)]
    assert [(act.session, act.why) for act in gone] == [(SESSION, "owner")]


# The session acts as Lem 0.4.24 (`BEFORE`) reads them: `app/sessions/acts.py` at v0.4.24 has the
# same five acts as today, with no `Missed`.
type ActOf0424 = acts.Open | acts.Close | acts.Wake | acts.Stopped | acts.Worked


class TimedOf0424(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=False):
    """`Timed` of `store/retention/activity.py` as Lem 0.4.24 reads it."""

    kind: Literal["open", "close", "wake", "stopped", "worked"]
    at: Moment


def test_a_missed_line_is_skipped_by_the_readers_of_lem_0_4_24(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here, _ = live(tmp_path)
    miss(here)
    log.append(here.folder(SLUG), acts.Wake(at=LATER, session=SESSION, why="owner"))
    path = here.folder(SLUG) / log.ACTS
    lines = [line for line in path.read_bytes().split(b"\n") if line.strip()]
    assert msgspec.json.decode(lines[1])["kind"] == "missed"
    with pytest.raises(msgspec.ValidationError):
        msgspec.json.decode(lines[1], type=TimedOf0424)
    assert activity.decoded(lines[1]) == LATER
    new = log.read(here.folder(SLUG))
    monkeypatch.setattr(log, "Act", ActOf0424)
    old = log.read(here.folder(SLUG))
    assert old == tuple(act for act in new if not isinstance(act, acts.Missed))
    assert [type(act) for act in old] == [acts.Open, acts.Wake]


def test_the_guard_and_the_feed_read_a_miss_as_no_work_of_the_session() -> None:
    act = acts.Missed(at=LATER, session=SESSION, why="owner", said=FAULT)
    assert guard_look.event_of(act) is None
    told = tell_sessions.act(act, Timeline(events=()))
    assert told.head == "The wake for the owner’s word did not reach the task’s session"
    assert FAULT in told.text
