"""A worker's seat (the builder's, the tester's, the writer's): what `lem seat show` gives for
it, and the stand-in of one whose agent gave an error, in a list of the task that the release
before still reads."""

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest

from lem.app.sessions import seats, seats_again
from lem.app.tasks import listing
from lem.cli import lazy
from lem.kernel import paths
from lem.records.holds import Blocked, OwnerHold
from lem.records.task import Task
from lem.records.work import StandIn
from lem.settings.places import DEFAULT
from lem.store import tasks
from unit.sessions.here_world import framed
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

AT = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
CODEX = "codex/gpt-6.2-sol:high"
TEAM = ".lem/settings.toml"
FILE = "the project's agent file"
# The session lines of a lead, each its agent and its seat, a `startup` in one pane: a Codex
# lead's launch names its seat, and a Codex reviewer of a round, in its Claude Code lead's pane,
# none, as a Codex thread the owner took for a here shape names none.
CLAUDE_LEAD = ("claude", None)
CODEX_LEAD = ("codex", "codex/gpt-6.3-astra:high")
REVIEW_CHILD = ("codex", None)
HERE_THREAD = ("codex", None)
# The agterm session of the task's first open, and that of a fresh lead after a hand-over.
PANE = "pane-1"
NEXT = "pane-2"


class OldStandIn(msgspec.Struct, frozen=True, kw_only=True):
    """A stand-in as Lem 0.4.27 reads it: its seat is only one of three."""

    seat: Literal["reviewer", "planner", "merger"]


class OldTask(msgspec.Struct, frozen=True, kw_only=True):
    """The part of a task that Lem 0.4.27 reads for its seats; it reads past every other key."""

    stand_ins: tuple[OldStandIn, ...] = ()
    hold: dict[str, object] | None = None


def keyed(
    lead: tuple[str, str | None], *, launch: bool, **keys: object
) -> tuple[str, str | None, dict[str, object]]:
    """A line of the agent and seat `lead` that a hook of this release wrote, with `launch`,
    whether its start saw the launch mark, and `keys` (`child`, `source`, `pane`, `claude`)."""
    return (*lead, {"launch": launch, **keys})


def opened(minute: int, pane: str, why: str, **marks: bool) -> dict[str, object]:
    """An open of the agterm session `pane`, `minute` minutes after AT, as Lem writes it in
    `session-acts.jsonl`: with `launch` of this release in `marks`, or none, as Lem 0.4.37."""
    at = AT + timedelta(minutes=minute)
    act = {"kind": "open", "at": at, "session": pane, "name": SLUG, "phase": "build"}
    return {**act, "why": why, **marks}


def builder_failed(here: Here) -> None:
    """The Codex builder the team's file names gave the error `missing`."""
    failure = StandIn(seat="builder", failed=CODEX, error="missing", at=AT)
    seats.failed(here, SLUG, failure)


@pytest.mark.parametrize(
    ("opens", "lines", "front", "seat", "effort_from"),
    (
        pytest.param(
            (),
            (CLAUDE_LEAD,),
            "effort: low\ntools: Read, Bash\n",
            "claude/sonnet:low",
            FILE,
            id="claude-code-lead-the-files-effort",
        ),
        pytest.param(
            (),
            (CLAUDE_LEAD,),
            "",
            "claude/sonnet",
            "Claude Code",
            id="claude-code-lead-chooses-the-effort",
        ),
        pytest.param(
            (),
            (CODEX_LEAD,),
            "",
            "claude/sonnet:high",
            DEFAULT,
            id="codex-lead-lems-default-effort",
        ),
        pytest.param(
            (),
            (CLAUDE_LEAD, REVIEW_CHILD),
            "tools: Read, Bash\n",
            "claude/sonnet",
            "Claude Code",
            id="claude-code-lead-after-a-codex-reviewers-line",
        ),
        pytest.param(
            (),
            (),
            "",
            "claude/sonnet",
            "Claude Code",
            id="no-session-line-claude-code",
        ),
        pytest.param(
            (opened(0, PANE, "new", launch=True),),
            (
                keyed(CODEX_LEAD, launch=True, child=False),
                keyed(REVIEW_CHILD, launch=False, child=True),
                keyed(CLAUDE_LEAD, launch=False, child=False),
            ),
            "",
            "claude/sonnet:high",
            DEFAULT,
            id="a-marked-open-a-codex-lead-then-a-codex-reviewer-and-a-claude-probe",
        ),
        pytest.param(
            (
                opened(0, PANE, "new", launch=True),
                opened(1, NEXT, "handoff", launch=True),
            ),
            (
                keyed(CLAUDE_LEAD, launch=True, child=False),
                keyed(CODEX_LEAD, launch=True, child=False, pane=NEXT),
                keyed(
                    CLAUDE_LEAD,
                    launch=True,
                    child=False,
                    source="compact",
                    claude="thread-0",
                ),
            ),
            "",
            "claude/sonnet:high",
            DEFAULT,
            id="a-hand-over-from-a-claude-lead-to-a-codex-lead-and-the-old-panes-compact",
        ),
        pytest.param(
            (opened(0, PANE, "here", launch=False),),
            (
                keyed(HERE_THREAD, launch=False),
                keyed(CLAUDE_LEAD, launch=False, child=False),
            ),
            "",
            "claude/sonnet:high",
            DEFAULT,
            id="a-here-open-of-a-codex-thread-then-a-claude-probe-in-its-pane",
        ),
        pytest.param(
            (opened(0, PANE, "new"),),
            (CLAUDE_LEAD, REVIEW_CHILD),
            "",
            "claude/sonnet",
            "Claude Code",
            id="release-before-a-claude-lead-then-a-codex-reviewer-in-its-pane",
        ),
        pytest.param(
            (opened(0, PANE, "new", launch=True),),
            (CLAUDE_LEAD, REVIEW_CHILD),
            "",
            "claude/sonnet",
            "Claude Code",
            id="a-marked-open-under-an-old-hook-a-claude-lead-then-a-codex-reviewer",
        ),
        pytest.param(
            (opened(0, PANE, "new", launch=True),),
            (keyed(CODEX_LEAD, launch=True, child=False), CLAUDE_LEAD),
            "",
            "claude/sonnet:high",
            DEFAULT,
            id="a-marked-open-a-keyed-codex-lead-then-a-keyless-claude-probe",
        ),
    ),
)
def test_a_default_worker_seat_shows_the_seat_its_lead_starts_and_where_its_parts_come_from(
    tmp_path: Path,
    opens: tuple[dict[str, object], ...],
    lines: tuple[tuple[str, str | None, *tuple[dict[str, object], ...]], ...],
    front: str,
    seat: str,
    effort_from: str,
) -> None:
    """A Codex lead's builder starts through `lem seat run` at Lem's default effort when the
    project's file names none; a Claude Code lead's Agent tool reads the file and every field
    of it, and chooses an effort the file leaves out. The lead is the line the open's rule names
    (`opens`), and a helper in its pane, an old pane after a hand-over, or no line at all never
    gives its agent; lines and opens are raw, as each release writes them."""
    here = here_of(tmp_path)
    made(here)
    folder = here.folder(SLUG)
    for number, (agent, lead_seat, *keys) in enumerate(lines):
        line = {
            "v": 1,
            "at": AT + timedelta(minutes=number),
            "source": "startup",
            "claude": f"thread-{number}",
            "transcript": "t.jsonl",
            "pane": PANE,
            "task": SLUG,
            "agent": agent,
            **({"seat": lead_seat} if lead_seat else {}),
            **(keys[0] if keys else {}),
        }
        framed(folder / "sessions.jsonl", line)
    for act in opens:
        framed(folder / "session-acts.jsonl", act)
    agents = tmp_path / ".claude" / "agents"
    agents.mkdir(parents=True)
    own = agents / "lem-builder.md"
    own.write_text(f"---\nname: lem-builder\nmodel: sonnet\n{front}---\nOur rules.\n")
    printed = msgspec.to_builtins(seats.worker_seat(here, SLUG, "builder"))
    parts = (printed["agent"], printed["model"], printed["effort"])
    assert parts == ("claude", "sonnet", seat.partition(":")[2] or None)
    assert (printed["seat"], printed["source"]) == (seat, DEFAULT)
    path = str(own.resolve())
    assert printed["definition"] == path
    origin = printed.get("origin") or {}
    assert origin.get("model") == path
    assert (path if effort_from == FILE else effort_from) in origin.get("effort", "")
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


def test_a_blocked_scout_under_the_interview_hold_shows_in_the_task_until_the_owners_go_on(
    tmp_path: Path,
) -> None:
    """The interview's hold stays, so the block is on the stand-ins alone: `lem task show`
    names it for the session that comes back after a compaction."""
    here = here_of(tmp_path)
    interview = OwnerHold(on="interview", line="the interview waits", since=AT)
    made(here, status="shaping", hold=interview)
    (tmp_path / TEAM).write_text(f'[seats]\nbuilder = "{CODEX}"\nfallback = false\n')
    builder_failed(here)
    assert tasks.read(here.where.state, SLUG).task.hold == interview
    assert listing.shown(tmp_path, SLUG).seat_blocks == ("builder",)
    assert seats_again.again(here, SLUG, AT).task.hold == interview
    assert listing.shown(tmp_path, SLUG).seat_blocks == ()


@pytest.mark.parametrize(
    ("allowed", "expected"),
    (
        ("none", None),
        ("codex/gpt-6.2-sol:high", None),
        ("claude/opus:high", "claude/opus:high"),
    ),
)
def test_a_failed_reviewer_can_retry_when_the_fallback_is_outside_the_talks_limits(
    tmp_path: Path, allowed: str, expected: str | None
) -> None:
    """The talk ruled out a stand-in, checked a different one before a settings edit,
    or allowed the configured fallback."""
    here = here_of(tmp_path)
    made(here, status="building")
    reviewer = "codex/gpt-6.3-astra:high"
    (tmp_path / TEAM).write_text(f'[seats]\nreviewer = "{reviewer}"\n')
    seat = ["--repo", str(tmp_path), "seat"]
    failure = ["failed", SLUG, "reviewer", "--seat", reviewer, "--error", "login"]
    assert lazy.main([*seat, *failure, "--only-fallback", allowed]) == 0
    record = tasks.read(here.where.state, SLUG)
    [attempt] = record.task.stand_ins
    assert attempt.took == expected
    if expected is None:
        assert isinstance(record.task.hold, Blocked)
        assert lazy.main([*seat, "again", SLUG]) == 0
    assert tasks.read(here.where.state, SLUG).task.hold is None
    assert seats.shown(here, SLUG, "reviewer").seat == (expected or reviewer)


@pytest.mark.parametrize("role", ("reviewer", "builder", "merger"))
def test_the_owners_retry_ends_only_the_stand_in_a_new_limit_excludes(
    tmp_path: Path, role: Literal["reviewer", "builder", "merger"]
) -> None:
    here = here_of(tmp_path)
    made(here, status="building")
    astra = "codex/gpt-6.3-astra:high"
    (tmp_path / TEAM).write_text(f'[seats]\n{role} = "{astra}"\nwriter = "{CODEX}"\n')
    seat = ["--repo", str(tmp_path), "seat"]
    for name, line in ((role, astra), ("writer", CODEX)):
        failure = ["failed", SLUG, name, "--seat", line, "--error", "login"]
        assert lazy.main([*seat, *failure]) == 0
    assert seats.shown(here, SLUG, role).seat == "claude/opus:high"
    assert lazy.main([*seat, "again", SLUG]) == 1
    assert lazy.main([*seat, "again", SLUG, "--stand-in", role]) == 0
    assert seats.shown(here, SLUG, role).seat == astra
    assert seats.shown(here, SLUG, "writer").seat == "claude/opus:high"
    attempts = tasks.read(here.where.state, SLUG).task.every_stand_in
    assert {one.seat: one.again is not None for one in attempts} == {
        role: True,
        "writer": False,
    }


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
