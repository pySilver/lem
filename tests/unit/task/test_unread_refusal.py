"""A command that cannot read a task's record refuses, and changes nothing
(`docs/plans/2026-12-08-a-release-stops-no-task.md`, criterion 3). The file imports no part of
the repair, so that on the code before the change the case runs and fails on its refusal."""

from typing import TYPE_CHECKING, Any, cast

import msgspec
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import record
from lem.store import places, tasks
from unit.task.spaces import refusal, workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "export-notes"
BEGAN = "0.4.25"


def test_a_record_with_a_value_this_lem_does_not_know_refuses_and_changes_nothing(
    tmp_path: Path,
) -> None:
    """Criterion 3: the record of export-notes, begun on Lem 0.4.25, holds `"mode":
    "together"`; `lem task show` refuses with the file, the release, msgspec's place and value,
    and the repair's command."""
    where = workspace(tmp_path / "shop")
    tasks.create(where.state, replace(record(SLUG, status="building"), release=BEGAN))
    path = places.task_folder(where.state, SLUG) / tasks.RECORD
    body = cast("dict[str, Any]", msgspec.json.decode(path.read_bytes()))
    body["task"]["mode"] = "together"
    before = msgspec.json.encode(body)
    path.write_bytes(before)
    refused = refusal(lem("task", "show", SLUG, cwd=where.checkout))
    assert refused["code"] == "record-unread"
    why = refused["why"]
    assert str(path) in why
    assert BEGAN in why
    assert "'together'" in why
    assert "$.task.mode" in why
    assert f"lem task repair {SLUG} --file FILE --why WHY" in refused["fix"]
    assert path.read_bytes() == before
