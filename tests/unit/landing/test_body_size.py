"""The size of the pull request's body before each send of it (criterion 6 of
`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, task 2): the merge's edit of a text over
GitHub's limit of 65,536 characters (`app/landing/merge_text.py:edited`) is refused before the
forge's call, and the text stays waiting on record, so the merge's call to the owner waits for it
(must-fix 1 of the review); a text on GitHub that the owner can cut puts no hold on the task.
"""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import frame, merge_text
from lem.app.landing.pull_identity import seen
from lem.kernel.errors import Refusal
from lem.model.task import merge_mark
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.merges import facing, opened
from unit.landing.worlds import BRANCH, MOMENT, TIP
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path


def test_the_merge_s_edit_refused_over_the_limit_leaves_its_text_waiting(
    tmp_path: Path,
) -> None:
    # must-fix 1 of the review: the merge's call to the owner waits while a newer text waits
    # (`model/owner/merge_calls.calling`), so a refused edit leaves `text_waits` on record
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    text = "\n".join(
        f"- a line the owner wrote on the pull request, number {one:05d}"
        for one in range(1300)
    )
    pull = forge.open_pull(BRANCH, "main", "Fix", text)
    made = opened()
    alone = replace(
        made.task, autonomous=True, mode="alone", mode_since=made.task.opened
    )
    space = workspace(tmp_path)
    record = tasks.create(
        space.state, merge_mark.autonomous(replace(made, task=alone), MOMENT)
    )
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=facing(pull=seen(pull)),
    )
    with pytest.raises(Refusal):
        merge_text.edited(context, record)
    after = tasks.read(space.state, record.task.slug)
    kept = after.landing or Landing()
    assert kept.proposed is not None
    assert kept.proposed.text_waits is not None
    assert forge.edits == []
    # the text on GitHub is the owner's to cut: no hold, as before criterion 3 of
    # `docs/plans/2026-12-11-owner-refusals-hold-the-task.md`
    assert after.task.hold is None
