"""A task that the owner parked with Lem 0.4.27, the release before the one that took the park
away (`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, task 1; criterion 8).

`old/task-of-lem-0.4.27-parked.json` is the record that Lem 0.4.27's own code wrote: breaker 1
asked "help, park or drop", then `holds.parked` of that release put the task aside, and
`store.tasks.encode` wrote it. It reads, and `lem task resume` brings it back with its breaker
(the two-release rule's guard, green before and after the change); the breaker that comes back
asks his help, his start again or his drop (the owner's ruling of 2026-12-14,
`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, task 4), and no line of the board
offers the park.
"""

from pathlib import Path

from msgspec.structs import replace

from fakes.command import lem
from lem.board.views.panel import answer, lines, now
from lem.model.landing import propose_gates
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold, Parked
from lem.store import places, tasks
from unit.task.spaces import read, result, workspace

SLUG = "gift-note-in-export"
OLD = Path(__file__).parent / "old" / "task-of-lem-0.4.27-parked.json"


def parked(checkout: Path) -> places.Workspace:
    """A workspace in `checkout` that holds the parked record of Lem 0.4.27 as it wrote it."""
    where = workspace(checkout)
    folder = places.task_folder(where.state, SLUG)
    folder.mkdir(parents=True)
    (folder / tasks.RECORD).write_bytes(OLD.read_bytes())
    return where


def test_criterion_8_a_task_parked_with_lem_0_4_27_reads_and_resumes_with_its_breaker(
    tmp_path: Path,
) -> None:
    where = parked(tmp_path)
    held = read(where, SLUG)
    hold = held.task.hold
    assert held.release == "0.4.27"
    assert isinstance(hold, Parked)
    assert isinstance(hold.held, BreakerHold)
    assert hold.held.number == 1
    [asked] = held.task.questions
    assert asked.options == ("help", "park", "drop")
    said = result(lem("task", "resume", SLUG, cwd=tmp_path))
    assert (said["resumed"], said["breaker"]) == ("parked", 1)
    back = read(where, SLUG).task
    assert isinstance(back.hold, BreakerHold)
    assert back.hold.number == 1
    assert back.status == "building"
    assert back.questions[0] == asked


def test_criterion_8_the_breaker_that_comes_back_asks_help_start_again_or_drop(
    tmp_path: Path,
) -> None:
    where = parked(tmp_path)
    assert lem("task", "resume", SLUG, cwd=tmp_path).code == 0
    newest = read(where, SLUG).task.questions[-1]
    assert newest.topic == "breaker"
    assert newest.options == ("help", "again", "drop")
    assert (
        newest.question == f"Breaker 1 of {SLUG}: help, start again or drop the task?"
    )


def test_criterion_8_no_line_of_a_breaker_offers_the_park(tmp_path: Path) -> None:
    where = parked(tmp_path)
    assert lem("task", "resume", SLUG, cwd=tmp_path).code == 0
    record = read(where, SLUG)
    [way] = lines.owner_lines(record.task)
    assert [typed.command for typed in way.typed] == [f"/lem drop {SLUG}"]
    said = (answer.breaker(SLUG), now.BREAKER)
    assert [line for line in said if "park" in line] == []
    stopped = Breaker(
        id=1,
        at=record.task.since,
        cause="criteria",
        what="no option keeps criterion 1",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    task = replace(record.task, decisions=(stopped,))
    refused = propose_gates.waiting(replace(record, task=task))
    assert refused is not None
    assert "park" not in refused.fix
    assert refused.fix.endswith("or drops the task")
