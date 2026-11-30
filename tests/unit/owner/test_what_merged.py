"""The list of what merged (criterion 6, the owner's pick A1 of 2026-11-30): one row "Read what
merged" for each careful change the merge agent merged, with the why of the read the merge
followed, in `lem waiting` as on the board, until the owner's Seen (`lem task seen`) ends it; a
change that is not careful, or that the owner merged, has no such row."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from lem.app.owner import listing
from lem.app.tasks import seen
from lem.model.owner import verbs, waiting
from lem.model.owner.looks import Look
from lem.records.journal.task import OwnerAct
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.worlds import OPENED, task
from unit.owner.merged_tasks import MERGED_AT, NOW, REVIEW, RIGHT, SLUG, landed
from unit.task.spaces import read, refusal, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def test_a_careful_change_the_merge_agent_merged_waits_for_the_owners_seen() -> None:
    record = landed()
    found = waiting.rows((Look(record=record),), away=False, now=NOW)
    assert [(row.kind, row.key, row.why, row.since) for row in found] == [
        ("merged", f"merged:{SLUG}", RIGHT, MERGED_AT)
    ]
    assert verbs.verb(found[0], record.task, record.landing) == "Read what merged"
    seen = replace(record, landing=replace(record.landing or Landing(), seen=NOW))
    assert waiting.rows((Look(record=seen),), away=False, now=NOW) == ()


@pytest.mark.parametrize(
    "record",
    [landed(careful=False), landed(by="owner")],
    ids=["not careful", "the owner merged it"],
)
def test_a_change_that_is_not_careful_or_that_the_owner_merged_has_no_row(
    record: Record,
) -> None:
    assert waiting.rows((Look(record=record),), away=False, now=NOW) == ()


def test_the_row_comes_after_every_open_task_and_beside_the_session_a_landed_task_lacks() -> (
    None
):
    record = landed()
    opened = replace(task("open", **OPENED), landing=None)
    found = waiting.rows(
        (Look(record=record), Look(record=opened)), away=False, now=NOW
    )
    assert [row.kind for row in found] == ["merge", "merged"]


def test_lem_waiting_lists_what_merged_and_the_owners_seen_ends_it(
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
    assert [entry.task for entry in before.merged] == [SLUG]
    entry = before.merged[0]
    assert (entry.why, entry.seen) == (RIGHT, f"lem task seen {SLUG}")
    assert entry.merge_review is not None
    assert entry.merge_review.review == REVIEW
    assert [
        (thing.kind, thing.verb) for one in before.tasks for thing in one.things
    ] == [("merged", "Read what merged")]
    assert before.count == 1

    said = result(lem("task", "seen", SLUG, cwd=tmp_path))
    assert (said["task"], said.get("already", False)) == (SLUG, False)
    after = listing.listed(tmp_path, None, NOW, NOW.date())
    assert (after.merged, after.count) == ((), 0)
    saved = read(where, SLUG)
    assert (saved.landing or Landing()).seen is not None
    acts = [(one.act, one.via) for one in saved.journal if isinstance(one, OwnerAct)]
    assert acts == [("seen", "session")]

    again = result(lem("task", "seen", SLUG, cwd=tmp_path))
    assert again["already"] is True
    assert (read(where, SLUG).landing or Landing()).seen == (
        saved.landing or Landing()
    ).seen
    other = refusal(lem("task", "seen", "footer-typo", cwd=tmp_path))
    assert other["code"] == "no-careful-merge"


def test_the_seen_of_a_task_two_releases_back_ends_its_row(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    tasks.create(where.state, replace(landed(), release="0.1.0"))
    done = seen.seen(tmp_path, SLUG)
    assert (done.task, done.already) == (SLUG, False)
    saved = read(where, SLUG)
    assert (saved.landing or Landing()).seen == done.seen
    assert waiting.rows((Look(record=saved),), away=False, now=NOW) == ()
