"""A careful change the merge agent merged (criterion 6): no row of what waits for the owner, in
`lem waiting` as on the board, as for any landed task, with or without the owner's Seen on its
landing (`Landing.seen`), which nothing waits on."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.owner import listing
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.owner.merged_tasks import NOW, landed
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def saw(record: Record) -> Record:
    """`record` after the owner's Seen."""
    return replace(record, landing=replace(record.landing or Landing(), seen=NOW))


@pytest.mark.parametrize(
    "record",
    [landed(), saw(landed()), landed(careful=False), landed(by="owner")],
    ids=["careful", "careful and seen", "not careful", "the owner merged it"],
)
def test_a_landed_merge_has_no_row_careful_or_not(record: Record) -> None:
    assert waiting.rows((Look(record=record),), now=NOW) == ()


def test_lem_waiting_lists_nothing_of_a_careful_merge(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    tasks.create(where.state, saw(landed()))
    tasks.create(
        where.state,
        replace(
            landed(careful=False),
            task=replace(landed().task, slug="footer-typo"),
        ),
    )
    listed = listing.listed(tmp_path, None, NOW, NOW.date())
    assert (listed.pull_requests, listed.tasks, listed.count) == ((), (), 0)
