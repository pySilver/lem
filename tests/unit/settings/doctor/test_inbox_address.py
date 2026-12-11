"""`lem doctor`'s rows of Plannotator for a talk's page at the Mac (task 2 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 8, an Inbox whose address
agterm does not load is found, with the fix in words; criterion 2, a Plannotator older than the
release that showed the thread alone in an overlay fails its row (question 3 of the plan talk).
"""

import json
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor import plannotator_rows, plannotator_words
from unit.plannotator.stand_in import RUNNING, StandIn

if TYPE_CHECKING:
    from pathlib import Path


def inbox_at(tmp_path: Path, url: str) -> StandIn:
    """A stand-in `plannotator` whose Inbox runs at `url`."""
    stand_in = StandIn(tmp_path)
    said = json.dumps({**RUNNING, "url": url}, indent=2) + "\n"
    stand_in.play({"inbox status": {"out": said}})
    return stand_in


@pytest.mark.parametrize(
    ("url", "warned"),
    [
        ("http://plannotator.localhost:50026/", True),
        ("http://localhost:50026/", False),
        ("http://127.0.0.1:50026/", False),
    ],
)
def test_criterion_8_the_inbox_row_warns_of_an_address_agterm_does_not_load(
    tmp_path: Path, url: str, *, warned: bool
) -> None:
    row, status = plannotator_rows.inbox_row(inbox_at(tmp_path, url).adapter())
    assert status is not None
    assert row.found
    assert ("urlHost" in (row.without_it or "")) is warned
    assert url in (row.detail or "")
    assert ("an address agterm does not load" in (row.detail or "")) is warned
    if warned:
        assert row.without_it == plannotator_words.BLOCKED


@pytest.mark.parametrize(("version", "found"), [("0.29.26", False), ("0.29.27", True)])
def test_criterion_2_a_plannotator_before_the_thread_page_fails_its_row(
    tmp_path: Path, version: str, *, found: bool
) -> None:
    stand_in = StandIn(tmp_path)
    stand_in.play({"--version": {"out": f"plannotator {version}\n"}})
    assert plannotator_rows.program_row(stand_in.adapter()).found is found
