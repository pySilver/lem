"""A task that runs without the owner, queued after a task he drops: no row of his and no note
in his Inbox, the board's server gives it its turn and its session opens, its start names the session's decision and
his word nowhere, and its read again lifts the dropped task
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 2; review 1 of its
second landing, must-fix 1)."""

from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT
from lem.app.tasks import start
from lem.kernel.errors import Refusal
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from pathlib import Path


SLUG = "export-the-notes-in-order"
BEFORE = "gift-note-in-export"
# The recorded word of a task on Lem 0.4.26.
AUTONOMOUS = {"mode": "alone", "mode_since": MOMENT}


def test_it_waits_first_for_a_task_before_it_that_still_runs(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, BEFORE, status="dropped")
    made(where, "gift-note-on-invoice", status="building")
    made(where, SLUG, after=(BEFORE, "gift-note-on-invoice"), **AUTONOMOUS)
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert refused.value.code == "queued"
