"""A careful change the merge agent merged (criterion 6): no row of what waits for the owner, in
`lem waiting` as on the board, as for any landed task. `lem task seen` stays for a session of
Lem 0.4.5: it writes the owner's Seen on the landing, and nothing waits on it."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from lem.app.owner import listing
from lem.app.tasks import seen
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.records.journal.task import OwnerAct
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.owner.merged_tasks import NOW, REVIEW, SLUG, landed
from unit.task.spaces import read, refusal, result, workspace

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
    assert waiting.rows((Look(record=record),), away=False, now=NOW) == ()


def test_lem_waiting_lists_nothing_of_a_careful_merge_and_lem_task_seen_still_writes(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    tasks.create(where.state, landed())
    tasks.create(
        where.state,
        replace(
            landed(careful=False),
            task=replace(landed().task, slug="footer-typo"),
        ),
    )
    before = listing.listed(tmp_path, None, NOW, NOW.date())
    assert (before.pull_requests, before.tasks, before.count) == ((), (), 0)

    said = result(lem("task", "seen", SLUG, cwd=tmp_path))
    assert (said["task"], said.get("already", False)) == (SLUG, False)
    assert (
        said["says"]
        == f"what merged in {SLUG} is seen; nothing waits for the owner of it"
    )
    after = listing.listed(tmp_path, None, NOW, NOW.date())
    assert (after.pull_requests, after.count) == ((), 0)
    saved = read(where, SLUG)
    landing = saved.landing or Landing()
    assert landing.seen is not None
    assert [one.review for one in landing.reads] == [REVIEW]
    acts = [(one.act, one.via) for one in saved.journal if isinstance(one, OwnerAct)]
    assert acts == [("seen", "session")]

    again = result(lem("task", "seen", SLUG, cwd=tmp_path))
    assert again["already"] is True
    assert (read(where, SLUG).landing or Landing()).seen == landing.seen
    other = refusal(lem("task", "seen", "footer-typo", cwd=tmp_path))
    assert other["code"] == "no-careful-merge"


def test_the_seen_of_a_task_two_releases_back_is_written(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    tasks.create(where.state, replace(landed(), release="0.1.0"))
    done = seen.seen(tmp_path, SLUG)
    assert (done.task, done.already) == (SLUG, False)
    saved = read(where, SLUG)
    assert (saved.landing or Landing()).seen == done.seen
    assert waiting.rows((Look(record=saved),), away=False, now=NOW) == ()
