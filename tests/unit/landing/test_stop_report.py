"""Repair gives the builder the actual report of the stopped round."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.owner_turns import heard
from lem.app.landing import review_answer, stop_answer
from lem.records.landing.record import Landing
from lem.store import places, tasks
from unit.landing.test_review_stop import attempt, pr_242
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

ANSWER = b'{"attempt":1,"must_fix":2}'
REPORT = "The open must-fix.\n"


def report_in(folder: Path, *, body: bytes = ANSWER) -> Path:
    """The two files of an agent's answer, in one landing's review folder."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "review-1.json").write_bytes(body)
    report = folder / "review-1.md"
    report.write_text(REPORT)
    return report


@pytest.mark.parametrize(
    "found", ["reviews", "reviews/landing-3", "reviews/.landing-3.moving"]
)
def test_repair_names_the_stopped_rounds_report(tmp_path: Path, found: str) -> None:
    where = workspace(tmp_path)
    slug = "landing-2"
    folder = places.task_folder(where.state, slug)
    cite = review_answer.published(folder, ANSWER)
    third = replace(attempt(1, 2), at=attempt(3, 2).at, review=cite)
    record = pr_242(archived=(attempt(1, 11), attempt(2, 9), third))
    landing = record.landing or Landing()
    record = replace(
        record,
        task=replace(record.task, slug=slug),
        landing=replace(landing, reviews=()),
    )
    # A previous landing that published only a brief still occupies its own archive.
    empty = folder / "reviews" / "landing-1"
    empty.mkdir(parents=True)
    (empty / "read-1-other.json").write_bytes(b"{}")
    report = report_in(folder / found)
    tasks.create(where.state, record)

    answer = stop_answer.run(where.checkout, slug, (3, "repair"), hear=heard)

    assert answer.following is not None
    assert answer.following.paths == (str(report),)


@pytest.mark.parametrize("ambiguous", [False, True])
def test_repair_explains_when_it_cannot_identify_the_report(
    tmp_path: Path, *, ambiguous: bool
) -> None:
    where = workspace(tmp_path)
    record = pr_242()
    slug = record.task.slug
    folder = places.task_folder(where.state, slug)
    cite = review_answer.published(folder, ANSWER)
    third = replace(attempt(1, 2), at=attempt(3, 2).at, review=cite)
    record = pr_242(archived=(attempt(1, 11), attempt(2, 9), third), reviews=())
    report_in(folder / "reviews" / "landing-1", body=ANSWER if ambiguous else b"{}")
    if ambiguous:
        report_in(folder / "reviews" / "landing-2")
    tasks.create(where.state, record)

    answer = stop_answer.run(where.checkout, slug, (3, "repair"), hear=heard)

    assert answer.following is not None
    assert answer.following.paths == ()
    assert answer.following.why is not None
    assert "report for round 3" in answer.following.why
