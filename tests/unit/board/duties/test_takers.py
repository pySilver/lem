"""The rule of who takes a due step (`model/landing/taker.py`) held to the duties: for each step
it gives the board's server, a record on disk whose step the rule gives the server, and the
duty's own tick on that record, which must take it. A step the rule gives the server and that no
duty takes waits for nobody (the read of 2026-12-02: `merged` of a task in a new round, which the
forge duty did not look at)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.owner import merge_look
from lem.board.duties import forge as forge_duty
from lem.board.duties import merge as merge_duty
from lem.board.duties.memory import Kept
from lem.model.landing import phases, taker
from lem.model.owner import due
from lem.records.landing.merge import MergeAccepted
from lem.store import survey, tasks
from unit.board.duties.test_clean import cleaned, landed, ticked
from unit.board.duties.test_forge import HOUR, LOOK, booking, pulled
from unit.board.duties.test_merge import asking, ended, standing_task
from unit.board.duties.world import duty_of, opened
from unit.landing.worlds import MERGED, SEEN, world
from unit.owner.looked import TIP, proposed, read
from unit.sessions.world import SLUG, here_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.model.landing.world import Actor
    from lem.records.record import Record

type Case = Callable[[Here, pytest.MonkeyPatch], tuple[Actor | None, bool]]


def board_actor(here: Here, record: Record) -> Actor | None:
    """Who takes the task's due step, as the board and the server's merge read the rule."""
    every = survey.records(here.where.state).readable
    basis = merge_look.bases_of(here, every).for_task(record)
    return due.actor_of(merge_look.look(record, basis))


def merged_on_record(
    here: Here, monkeypatch: pytest.MonkeyPatch
) -> tuple[Actor | None, bool]:
    """An open task whose record says the forge merged it: its bookkeeping (`merged`)."""
    found = opened(here, SLUG, proposed=proposed(), phase="merged", merged=MERGED)
    ran = booking(monkeypatch)
    forge_duty.tick(duty_of(here, HOUR))
    return board_actor(here, found), ran == [SLUG]


def merged_during_a_round(
    here: Here, monkeypatch: pytest.MonkeyPatch
) -> tuple[Actor | None, bool]:
    """A task in a new round (`landing`) whose pull request on record a person merged on
    GitHub while its checks ran: `lem land next` names `merged`."""
    found = opened(here, SLUG, proposed=proposed(), phase="preparing")
    found = tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(one, task=replace(one.task, status="landing")),
        found.revision,
    )
    pulled(here, state="merged")
    merged_world = world(pull=replace(SEEN, state="merged"))
    step = phases.due(found, merged_world)
    ran = booking(monkeypatch)
    forge_duty.tick(duty_of(here, HOUR))
    return taker.actor(found, step, taker.Facts()), ran == [SLUG]


def queued_on_github(
    here: Here, monkeypatch: pytest.MonkeyPatch
) -> tuple[Actor | None, bool]:
    """An open task whose merge call GitHub's merge queue took, and merged."""
    accepted = MergeAccepted(tip=TIP, at=MOMENT, queued="the merge queue")
    found = opened(here, SLUG, proposed=proposed(), accepted=accepted)
    pulled(here, state="merged")
    ran = booking(monkeypatch)
    forge_duty.tick(duty_of(here, HOUR + LOOK))
    return board_actor(here, found), ran == [SLUG]


def merge_read(
    here: Here, monkeypatch: pytest.MonkeyPatch
) -> tuple[Actor | None, bool]:
    """An open task whose merge agent's read says merge."""
    found = opened(here, SLUG, proposed=proposed(), reads=(read("merge"),))
    asked = asking(monkeypatch)
    kept = Kept()
    merge_duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    return board_actor(here, found), [one.by for one in asked] == ["merger"]


def standing(here: Here, monkeypatch: pytest.MonkeyPatch) -> tuple[Actor | None, bool]:
    """An open task whose owner's merge stands for the proposed tip."""
    found = standing_task(here, SLUG)
    asked = asking(monkeypatch)
    kept = Kept()
    merge_duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    return board_actor(here, found), [one.by for one in asked] == ["owner"]


def cleanup(here: Here, monkeypatch: pytest.MonkeyPatch) -> tuple[Actor | None, bool]:
    """A landed task with no ticket and no feature: its cleanup."""
    found = landed(here)
    ran = cleaned(monkeypatch)
    ticked(here, Kept(), HOUR)
    return board_actor(here, found), ran == [SLUG]


@pytest.mark.parametrize(
    "case",
    [
        merged_on_record,
        merged_during_a_round,
        queued_on_github,
        merge_read,
        standing,
        cleanup,
    ],
    ids=[
        "merged on record",
        "merged on GitHub during a new round",
        "merged by GitHub's queue",
        "merge on the merge agent's read",
        "merge that the owner's word stands for",
        "cleanup of a landed task",
    ],
)
def test_each_step_the_rule_gives_the_server_is_taken_by_a_duty(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: Case
) -> None:
    actor, took = case(here_of(tmp_path), monkeypatch)
    assert (actor, took) == ("server", True)


def test_a_close_on_github_during_a_new_round_is_the_rounds_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    found = opened(here, SLUG, proposed=proposed(), phase="preparing")
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(one, task=replace(one.task, status="landing")),
        found.revision,
    )
    pulled(here, state="closed")
    ran = booking(monkeypatch)
    forge_duty.tick(duty_of(here, HOUR))
    assert ran == []
