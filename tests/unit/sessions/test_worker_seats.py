"""A worker's seat (the builder's, the tester's, the writer's): what `lem seat show` gives for
it, and the stand-in of one whose agent gave an error, in a list of the task that the release
before still reads."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal

import msgspec

from lem.app.sessions import seats, seats_again
from lem.kernel import paths
from lem.records.holds import Blocked
from lem.records.task import Task
from lem.records.work import StandIn
from lem.settings.places import DEFAULT
from lem.store import tasks
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

AT = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
CODEX = "codex/gpt-6.2-sol:high"
TEAM = ".lem/settings.toml"


class OldStandIn(msgspec.Struct, frozen=True, kw_only=True):
    """A stand-in as Lem 0.4.27 reads it: its seat is only one of three."""

    seat: Literal["reviewer", "planner", "merger"]


class OldTask(msgspec.Struct, frozen=True, kw_only=True):
    """The part of a task that Lem 0.4.27 reads for its seats; it reads past every other key."""

    stand_ins: tuple[OldStandIn, ...] = ()
    hold: dict[str, object] | None = None


def builder_failed(here: Here) -> None:
    """The Codex builder the team's file names gave the error `missing`."""
    failure = StandIn(seat="builder", failed=CODEX, error="missing", at=AT)
    seats.failed(here, SLUG, failure)


def test_a_default_worker_seat_shows_the_projects_agent_file_and_refuses_none_of_its_fields(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here)
    agents = tmp_path / ".claude" / "agents"
    agents.mkdir(parents=True)
    own = agents / "lem-builder.md"
    own.write_text(
        "---\nname: lem-builder\nmodel: sonnet\neffort: low\ntools: Read, Bash\n---\nOur rules.\n"
    )
    shown = seats.worker_seat(here, SLUG, "builder")
    assert (shown.agent, shown.model, shown.effort) == ("claude", "sonnet", "low")
    assert (shown.seat, shown.source) == ("claude/sonnet:low", DEFAULT)
    assert shown.definition == str(own.resolve())
    plugin = seats.worker_seat(here, SLUG, "tester")
    assert plugin.definition == str(paths.root() / "agents" / "lem-tester.md")
    assert (plugin.model, plugin.effort) == ("opus", "high")


def test_a_worker_seat_a_settings_file_names_shows_that_seat_and_no_agent_file(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here)
    (tmp_path / TEAM).write_text(f'[seats]\nwriter = "{CODEX}"\n')
    (tmp_path / ".claude" / "agents").mkdir(parents=True)
    (tmp_path / ".claude" / "agents" / "lem-writer.md").write_text(
        "---\nmodel: sonnet\neffort: low\n---\n"
    )
    shown = seats.worker_seat(here, SLUG, "writer")
    assert (shown.agent, shown.model, shown.effort) == ("codex", "gpt-6.2-sol", "high")
    assert (shown.seat, shown.source, shown.definition) == (CODEX, TEAM, None)


def test_a_failed_builder_stands_in_from_the_workers_list_that_the_release_before_reads_past(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, status="building")
    (tmp_path / TEAM).write_text(f'[seats]\nbuilder = "{CODEX}"\n')
    builder_failed(here)
    record = tasks.read(here.where.state, SLUG)
    assert record.task.stand_ins == ()
    assert [one.took for one in record.task.worker_stand_ins] == ["claude/opus:high"]
    shown = seats.shown(here, SLUG, "builder")
    assert (shown.seat, shown.source) == ("claude/opus:high", "stand-in")
    old = msgspec.json.decode(msgspec.json.encode(record.task), type=OldTask)
    assert old.stand_ins == ()


def test_a_blocked_builder_holds_the_task_where_the_release_before_reads_it_and_go_on_clears_it(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, status="building")
    (tmp_path / TEAM).write_text(f'[seats]\nbuilder = "{CODEX}"\nfallback = false\n')
    builder_failed(here)
    record = tasks.read(here.where.state, SLUG)
    assert isinstance(record.task.hold, Blocked)
    assert record.task.hold.seat == "builder"
    old = msgspec.json.decode(msgspec.json.encode(record.task), type=OldTask)
    assert old.hold is not None
    assert (old.hold["kind"], old.hold["seat"]) == ("blocked", "builder")
    assert seats_again.waiting_seats(record) == frozenset(("builder",))
    again = seats_again.again(here, SLUG, AT).task
    assert again.hold is None
    assert [one.again for one in again.worker_stand_ins] == [AT]


def test_a_task_of_the_release_before_with_a_reviewers_stand_in_reads_with_no_workers_list() -> (
    None
):
    written = {
        "slug": SLUG,
        "ask": "fix the login",
        "opened": "2026-12-10T12:00:00Z",
        "status": "building",
        "since": "2026-12-10T12:00:00Z",
        "stand_ins": [
            {
                "seat": "reviewer",
                "failed": CODEX,
                "error": "login",
                "took": "claude/opus:high",
                "at": "2026-12-10T12:00:00Z",
            }
        ],
    }
    task = msgspec.json.decode(msgspec.json.encode(written), type=Task)
    assert [one.seat for one in task.stand_ins] == ["reviewer"]
    assert task.worker_stand_ins == ()
    assert "worker_stand_ins" not in msgspec.json.decode(msgspec.json.encode(task))
