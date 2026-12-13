"""C076 of the merged list: the store refuses a write that gives an ended task another status,
whichever command made the change, and the record's file keeps its bytes; a write that keeps the
status (a journal entry of a landed task, the prune's fold) still goes.

The change here skips `model/task/table.py` on purpose: it is a command that never asked the table
of statuses. The case imports only what the release before this guard has, so that without the
guard it fails at its assertion: the write goes through.
"""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import noted, record
from lem.kernel.errors import Refusal
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record
    from lem.records.task import Status

SLUG = "export-notes"
STATUSES: tuple[Status, ...] = (
    "queued",
    "shaping",
    "building",
    "planned",
    "ready",
    "landing",
    "open",
    "landed",
    "answered",
    "dropped",
)
ENDED: tuple[Status, ...] = ("landed", "answered", "dropped")
REOPENS = [(ended, status) for ended in ENDED for status in STATUSES if status != ended]


def moved_to(status: Status) -> Callable[[Record], Record]:
    """A change that sets the task's status alone, as a command that skips the table would."""

    def change(before: Record) -> Record:
        return replace(before, task=replace(before.task, status=status))

    return change


@pytest.mark.parametrize(("ended", "status"), REOPENS)
def test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays(
    tmp_path: Path, ended: Status, status: Status
) -> None:
    state = tmp_path / "state"
    tasks.create(state, record(SLUG, status=ended))
    path = state / "tasks" / SLUG / "task.json"
    before = path.read_bytes()
    with pytest.raises(Refusal) as refused:
        tasks.update(state, SLUG, moved_to(status), 1)
    assert refused.value.code == "ended"
    assert path.read_bytes() == before


@pytest.mark.parametrize("ended", ENDED)
def test_a_write_that_keeps_an_ended_status_still_goes(
    tmp_path: Path, ended: Status
) -> None:
    state = tmp_path / "state"
    tasks.create(state, record(SLUG, status=ended))
    written = tasks.update(state, SLUG, noted("the prune folds its journal"), 1)
    assert (written.revision, written.task.status) == (2, ended)
    assert tasks.read(state, SLUG) == written
