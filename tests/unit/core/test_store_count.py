"""The count of the decisions taken without the owner, `questions.jsonl` (`store/count.py`): a
write that adds a decision of a level appends its line once, his own decision and a record
written again or created with carried decisions append none, a prune leaves the file as it is,
two tasks that write at once keep every line, and a count that fails leaves the write
standing with one line in `lem.log`."""

import os
import threading
from typing import TYPE_CHECKING

import msgspec

from fakes.records import MOMENT, noted, record
from lem.kernel import paths
from lem.model.decisions import log
from lem.records.counted import Settled
from lem.records.decisions import Taken
from lem.store import count, tasks
from lem.store.retention.run import pruned
from unit.board.duties.test_retention import LATER, landed

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "fix-the-login"
STORY = (
    "1. Order 1042 has two notes.\n2. The export keeps one.",
    "derived",
    "One cell.",
)
GATE = log.Logged(
    what="Which port?", chose="8080", why="ruling: the stub's port is 8080", by="gate"
)
LINE = Settled(
    at=MOMENT,
    task=SLUG,
    by="gate",
    what="Which port?",
    chose="8080",
    why="ruling: the stub's port is 8080",
)


def counted(state: Path) -> list[Settled]:
    """Every line of the state folder's count, in the order written."""
    path = state / count.COUNT
    if not path.exists():
        return []
    body = path.read_bytes().split(b"\n")
    return [msgspec.json.decode(raw, type=Settled) for raw in body if raw.strip()]


def logged(asked: log.Logged) -> tasks.Change:
    """The change that `lem decisions log` writes for `asked`."""

    def change(before: Record) -> Record:
        return log.logged(before, asked=asked, now=MOMENT)

    return change


def written(state: Path, change: tasks.Change, slug: str = SLUG) -> Record:
    """The record after `change`, written as a command writes it."""
    seen = tasks.read(state, slug).revision
    return tasks.update(state, slug, change, expect=seen)


def test_a_decision_of_a_level_is_one_line_and_his_own_is_none(tmp_path: Path) -> None:
    tasks.create(tmp_path, record(status="building"))
    experts = log.Logged(
        what="Which queue?",
        chose="one queue",
        why="two of\nthree said so",
        by="experts",
        story=STORY,
    )
    mine = log.Logged(what="Which name?", chose="Gift", why="his word", by="owner")
    for asked in (GATE, experts, mine):
        written(tmp_path, logged(asked))
    written(tmp_path, noted("written again"))
    assert counted(tmp_path) == [
        LINE,
        Settled(
            at=MOMENT,
            task=SLUG,
            by="experts",
            what="Which queue?",
            chose="one queue",
            why="two of three said so",
        ),
    ]


def test_a_task_created_with_carried_decisions_counts_none_of_them(
    tmp_path: Path,
) -> None:
    carried = Taken(
        id=1, at=MOMENT, what="Which host?", chose="local", why="w", by="gate"
    )
    tasks.create(tmp_path, record(status="building", decisions=(carried,)))
    written(tmp_path, noted("resumed"))
    written(tmp_path, logged(GATE))
    assert counted(tmp_path) == [LINE]
    assert len(tasks.read(tmp_path, SLUG).task.decisions) == 2


def test_a_count_that_fails_leaves_the_write_and_one_log_line(tmp_path: Path) -> None:
    tasks.create(tmp_path, record(status="building"))
    (tmp_path / count.COUNT).mkdir()
    after = written(tmp_path, logged(GATE))
    assert tasks.read(tmp_path, SLUG) == after
    assert len(after.task.decisions) == 1
    log_lines = (paths.home(os.environ) / "lem.log").read_text().splitlines()
    said = [one for one in log_lines if str(tmp_path) in one]
    assert len(said) == 1
    assert f"lem count: {tmp_path / count.COUNT} not written" in said[0]


def test_a_prune_leaves_the_lines(tmp_path: Path) -> None:
    state = tmp_path / ".lem" / "state"
    state.mkdir(parents=True)
    decided = Taken(
        id=1, at=MOMENT, what="Which port?", chose="8080", why="w", by="gate"
    )
    landed(state, "old-task", decisions=(decided,))
    count.appended(state, (LINE,))
    before = (state / count.COUNT).read_bytes()
    run = pruned(state, 30, "test", LATER, dry=False)
    assert run.old == 1
    assert tasks.read(state, "old-task").task.decisions == ()
    assert (state / count.COUNT).read_bytes() == before


def test_two_tasks_that_write_at_once_keep_every_line(tmp_path: Path) -> None:
    slugs, rounds = ("fix-the-login", "fix-the-logout"), 20
    for slug in slugs:
        tasks.create(tmp_path, record(slug, status="building"))

    def write_all(slug: str) -> None:
        for _ in range(rounds):
            written(tmp_path, logged(GATE), slug)

    threads = [threading.Thread(target=write_all, args=(slug,)) for slug in slugs]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    lines = counted(tmp_path)
    assert sorted(one.task for one in lines) == sorted(slugs * rounds)
