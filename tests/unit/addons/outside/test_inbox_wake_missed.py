"""A wake for the owner's Inbox word that the terminal does not take, or for which it gives no look
at its sessions (criterion 3 of `docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task
3): the look's take keeps the reply, runs the next word of the look and puts the miss on record;
the board server's duty sends the wake again at its next tick, and not after that."""

import os
from typing import TYPE_CHECKING

import pytest

from lem.app.sessions import acts, log, opening
from lem.board.duties import missed
from lem.board.duties.memory import Kept
from lem.kernel import paths
from lem.ports.plannotator_inbox import Message
from lem.store import busy as busy_file
from unit.addons.outside.test_inbox_words import (
    BACK_AT,
    GIFT,
    NOW,
    ears_of,
    landed,
    served_of,
    taken,
)
from unit.asks import world as asks
from unit.board.duties.world import duty_of
from unit.owner import alone_world
from unit.owner.alone_world import MORNING, SLUG
from unit.sessions.deaf import deafened, unseen

if TYPE_CHECKING:
    from pathlib import Path

    from unit.owner.alone_world import World
    from unit.sessions.deaf import Blind

WOKE = ("session-1", f"lem: {SLUG} owner")


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Each case has a Lem home of its own: the busy file of one case is no other's."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture
def world(tmp_path: Path) -> World:
    """export-notes-in-order with its live session, `session-1`, and a message of the server's
    in its thread."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    opening.open_session(found.reach.here, SLUG, "new", None, MORNING)
    found.inbox.send(Message(thread=SLUG, body="# The plan to read"))
    return found


def misses(world: World) -> list[tuple[str, str]]:
    """The session and the why of each wake of export-notes-in-order that was missed."""
    found = log.read(world.reach.here.folder(SLUG))
    return [(act.session, act.why) for act in found if isinstance(act, acts.Missed)]


def test_a_go_alone_whose_wake_fails_is_kept_lets_the_next_word_run_and_is_woken_later(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    deaf = deafened(world.terminal, monkeypatch, "session-1")
    reply = world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    back = world.inbox.owner_reply(landed(world), "back", at=BACK_AT)
    ears, _ = ears_of(world)
    assert taken(world, ears) == ()
    task = world.read().task
    assert (task.mode, task.heard) == ("alone", (reply,))
    said = busy_file.read(paths.home(os.environ))
    assert said is not None
    assert (said.word, said.at) == ("back", BACK_AT)
    assert world.read(GIFT).task.heard == (back,)
    assert misses(world) == [("session-1", "owner")]
    assert world.terminal.told == []
    deaf.clear()
    kept = Kept()
    here = served_of(world).here
    missed.tick(duty_of(here, NOW, kept))
    assert world.terminal.told == [WOKE]
    last = log.read(here.folder(SLUG))[-1]
    assert isinstance(last, acts.Wake)
    assert (last.session, last.why) == ("session-1", "owner")
    missed.tick(duty_of(here, NOW, kept))
    assert world.terminal.told == [WOKE]


@pytest.mark.parametrize("how", ["no list", "no answer"])
def test_a_go_alone_whose_look_at_the_sessions_fails_is_kept_and_woken_later(
    world: World, monkeypatch: pytest.MonkeyPatch, how: Blind
) -> None:
    blind = unseen(world.terminal, monkeypatch, how)
    reply = world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    back = world.inbox.owner_reply(landed(world), "back", at=BACK_AT)
    ears, _ = ears_of(world)
    assert taken(world, ears) == ()
    task = world.read().task
    assert (task.mode, task.heard) == ("alone", (reply,))
    assert world.read(GIFT).task.heard == (back,)
    assert misses(world) == [("session-1", "owner")]
    assert world.terminal.told == []
    blind.clear()
    here = served_of(world).here
    missed.tick(duty_of(here, NOW, Kept()))
    assert world.terminal.told == [WOKE]
