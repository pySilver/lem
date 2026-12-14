"""The hand-over of a task session whose plugin folder an update of Lem removed (the plan
hooks-hold-after-the-keg-of-the-old-release-is-gone, criterion 1): `lem session next` opens the
fresh session with the why `update`, an open that Lem starts by itself; it opens also for a task
whose record this Lem cannot read, and for a queued task that the old session carries; and when
the wait for the plan limit refuses it, the board's server wakes the old session once the wait
ends, in the command's window or in another, so that its agent takes the steps again with no wait
for the owner. Each case reaches the hand-over through `lem session next`, as the old session runs
it, with its plugin folder gone."""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.sessions import brief, handing, here, log, opening
from lem.app.sessions.acts import Open, Wake
from lem.board.duties import runner, seams
from lem.cli.session import next as next_command
from lem.kernel.errors import Refusal
from lem.ports.terminal import Pane
from lem.store import plan_limit, tasks
from unit.board.duties.world import duty_of
from unit.sessions.terminal import with_caller
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here
    from unit.sessions.terminal import LookingTerminal

# The task's first session, which the update cut off.
OLD = "session-1"
LATER = MOMENT + timedelta(minutes=5)
# The board's duty that wakes a session whose hand-over the wait refused, by the path the server
# runs it from (`runner.DUTIES`).
HANDOVERS = "lem.board.duties.handovers"
HANDOFF = """task: gift-note · from {phase} · written: 2026-11-25T10:07Z

## Settled

- the criteria

## Open

none

## Next step

Build task 2.

## Failed

none

## Changed files

none
"""


def building(tmp_path: Path, terminal: LookingTerminal | None = None) -> Here:
    """`gift-note` in its build, with its first session `session-1` open at MOMENT in
    `terminal` and its `handoff.md` of the build written; the command runs in `session-1`."""
    place = here_of(tmp_path, terminal or with_caller())
    made(place, status="building", lead="session")
    opening.open_session(place, SLUG, "new", None, MOMENT)
    written(place, "build")
    return dataclasses.replace(place, caller=OLD)


def written(place: Here, phase: str) -> None:
    """The old session's `handoff.md`, from `phase`."""
    text = HANDOFF.format(phase=phase)
    (place.folder(SLUG) / "handoff.md").write_text(text, encoding="utf-8")


def newest(place: Here) -> Open:
    """The task's newest open on record."""
    found = log.newest_open(log.read(place.folder(SLUG)))
    assert found is not None
    return found


def code_of(place: Here) -> str:
    """The code of the refusal of the owner's hand off in the same phase."""
    with pytest.raises(Refusal) as refused:
        handing.hand_on(place, SLUG, same=True, now=LATER)
    return refused.value.code


def gone(place: Here, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`lem session next` runs in `place`, in a session whose plugin folder an update
    removed, with Lem's home in `tmp_path/config`."""
    monkeypatch.setattr(here, "bound", lambda _folder: place)
    for name in ("LEM_HOOK_BIN", "CLAUDE_CODE_SESSION_ID"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("LEM_PLUGIN_ROOT", str(tmp_path / "keg" / "0.4.32"))


def next_same() -> None:
    """`lem session next gift-note --same`, as the steps of the hand-over run it."""
    next_command.run(next_command.Call(slug=SLUG, same=True))


def test_lem_session_next_opens_with_the_why_update_once_the_plugin_folder_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    place = building(tmp_path / "shop")
    gone(place, tmp_path, monkeypatch)
    next_same()
    found = newest(place)
    assert (found.why, found.phase) == ("update", "build")
    assert found.session != OLD


def test_a_hand_over_under_update_of_an_unread_record_opens_the_session_of_its_repair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    place = building(tmp_path / "shop")
    path = place.folder(SLUG) / tasks.RECORD
    body = msgspec.json.decode(path.read_bytes())
    body["task"]["mode"] = "together"
    path.write_bytes(msgspec.json.encode(body))
    assert code_of(place) == "record-unread"
    gone(place, tmp_path, monkeypatch)
    next_same()
    found = newest(place)
    assert (found.why, found.phase) == ("update", "build")
    assert found.session != OLD
    text = (place.folder(SLUG) / brief.BRIEF).read_text(encoding="utf-8")
    assert brief.RECORD_STAGE in text


def test_a_hand_over_under_update_of_a_queued_task_its_session_carries_takes_no_turn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    terminal = with_caller()
    place = here_of(tmp_path / "shop", terminal)
    made(place, "save-endpoint", status="building")
    made(place, status="queued", after=("save-endpoint",))
    old = Open(
        at=MOMENT,
        session="S-SYNC",
        name=SLUG,
        phase="shape",
        why="sync",
        workspace="W-1",
    )
    log.append(place.folder(SLUG), old)
    terminal.panes[old.session] = Pane(id=old.session, name=SLUG, workspace="W-1")
    written(place, "shape")
    place = dataclasses.replace(place, caller=old.session)
    assert code_of(place) == "queued-after"
    gone(place, tmp_path, monkeypatch)
    next_same()
    found = newest(place)
    assert found.why == "update"
    assert found.session != old.session
    assert tasks.read(place.where.state, SLUG).task.status == "queued"


@pytest.mark.parametrize("window", ["the command's", "another"])
def test_a_hand_over_the_plan_limit_held_is_woken_once_when_the_wait_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, window: str
) -> None:
    """The old session lives in the server's window, or in a second window of this Mac, where
    the wait for the plan limit looks too."""
    terminal = with_caller()
    place = building(tmp_path / "shop", terminal)
    home = place.home
    assert home is not None
    waiting = plan_limit.Waiting(
        checkout=str(place.where.checkout),
        task="other-task",
        session="S-OTHER",
        limit=MOMENT,
    )
    plan_limit.write(home, plan_limit.Wait(at=MOMENT, panes=(waiting,)))
    gone(place, tmp_path, monkeypatch)
    with pytest.raises(Refusal) as refused:
        next_same()
    assert refused.value.code == "plan-limit"
    assert newest(place).session == OLD
    if window == "another":
        del terminal.panes[OLD]
        terminal.elsewhere[OLD] = terminal.grounds.pop(OLD)
    assert HANDOVERS in runner.DUTIES
    assert seams.failure(HANDOVERS, duty_of(place, LATER)) is None
    line = (OLD, f"lem: {SLUG} update")
    assert line not in terminal.told
    plan_limit.write(home, plan_limit.Wait(at=LATER))
    for minutes in (10, 15):
        moment = MOMENT + timedelta(minutes=minutes)
        assert seams.failure(HANDOVERS, duty_of(place, moment)) is None
    assert terminal.told.count(line) == 1
    woken = [act for act in log.read(place.folder(SLUG)) if isinstance(act, Wake)]
    assert [(act.session, act.why) for act in woken] == [(OLD, "update")]
