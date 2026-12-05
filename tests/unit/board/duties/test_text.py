"""The board server tries again the edit of a pull request's text that failed while a pick of
Lem's waits for it, at the pace of its look at the forge, so the merge agent's call to the owner
does not wait for a session that may never come; a retry that fails is the board's problem; a
task whose merge the server runs is left to the merge (decision 30 of the task's record,
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 3)."""

import threading
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import text_now
from lem.app.landing import world as landing_world
from lem.app.sessions.here import Here
from lem.board.duties import text
from lem.board.duties.memory import Kept
from lem.kernel.errors import Refusal
from lem.model.decisions import log
from lem.model.owner import merge_calls
from lem.model.owner.looks import Look
from lem.ports.forge_facts import Pull
from lem.store import places, tasks
from unit.board.duties.world import duty_of
from unit.landing.merges import facing, opened
from unit.landing.worlds import BRANCH, SEEN, TIP

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.record import Record

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
BODY = """## Summary

The export of notes in order.

## Decisions of the build

none
"""


class World:
    """A task whose pull request is open on the forge, with a pick of Lem's whose edit of its
    text failed, and the server's duty with what it keeps between ticks."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        state = tmp_path / ".lem" / "state"
        state.mkdir(parents=True)
        self.where = places.Workspace(checkout=tmp_path, lem=state.parent, state=state)
        self.forge = LocalForge(remote=ModelGit(checkout=tmp_path))
        self.forge.pulls[1] = Pull(
            number=1,
            url=SEEN.url,
            title="Fix",
            body=BODY,
            state="open",
            head=TIP,
            head_ref=BRANCH,
            base="main",
        )
        record = tasks.create(state, opened())
        self.slug = record.task.slug
        asked = log.Logged(
            what="Keep an empty cell?", chose="Yes", why="the task goes alone", by="lem"
        )
        tasks.update(
            state,
            self.slug,
            lambda now: log.logged(now, asked=asked, now=EIGHT),
            record.revision,
        )
        seen = facing(pull=replace(SEEN, body=BODY))
        monkeypatch.setattr(landing_world, "gather", lambda *_, **__: seen)
        ports = fake_ports(ModelGit(checkout=tmp_path), self.forge)
        self.here = Here(
            where=self.where, ports=ports, caller=None, home=tmp_path / "home"
        )
        self.kept = Kept()
        self.tries: list[str] = []
        edited = text_now.edited

        def counted(
            where: places.Workspace, slug: str, bound: Ports | None = None
        ) -> tuple[str, ...]:
            self.tries.append(slug)
            return edited(where, slug, bound)

        monkeypatch.setattr(text.text_now, "edited", counted)
        self.forge.fail_edits = True
        assert edited(self.where, self.slug, ports)

    def read(self) -> Record:
        return tasks.read(self.where.state, self.slug)

    def tick(self, at: datetime) -> None:
        text.tick(duty_of(self.here, at, self.kept))


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    return World(tmp_path, monkeypatch)


def test_a_failed_edit_is_tried_again_at_the_pace_of_the_forge_look_until_it_holds(
    world: World,
) -> None:
    assert merge_calls.calling(Look(record=world.read())) is None
    with pytest.raises(Refusal) as refused:
        world.tick(EIGHT)
    assert world.slug in refused.value.why
    assert "502" in refused.value.why
    assert world.tries == [world.slug]
    with pytest.raises(Refusal):
        world.tick(EIGHT + timedelta(minutes=1))
    assert world.tries == [world.slug]
    world.forge.fail_edits = False
    world.tick(EIGHT + text.forge_look.SECONDS)
    assert world.tries == [world.slug, world.slug]
    landing = world.read().landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.text_waits is None
    assert "Keep an empty cell?" in world.forge.bodies[1]
    assert world.kept.texts == {}
    world.tick(EIGHT + 2 * text.forge_look.SECONDS)
    assert world.tries == [world.slug, world.slug]


def test_a_task_whose_merge_the_server_runs_is_left_to_the_merge(world: World) -> None:
    hold = threading.Event()
    merge = threading.Thread(target=hold.wait, daemon=True)
    assert world.kept.start_merge(world.slug, merge)
    try:
        world.tick(EIGHT)
    finally:
        hold.set()
        merge.join()
    assert world.tries == []
