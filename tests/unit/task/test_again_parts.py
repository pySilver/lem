"""A start again of a feature whose parts have not ended is refused, with each such part named
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, "How it works", step 1, and its
decision 12; criterion 6): the start again drops the feature alone, so its parts would go on
building for a feature that ended, which the owner's word to start the feature again did not ask
for.

The refusals of a start again run before anything is written (`app/tasks/again_refusals.py`,
`checked`); this one reads only the task records, so the case gives the ports of fakes. On the
code before the change there is no `lem.app.tasks.again_refusals`: the case fails at its
import.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import record
from lem.app.tasks import again_refusals
from lem.kernel.errors import Refusal
from lem.store import tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

FEATURE = "gift-notes"
RUNNING = "gift-note-export"
LANDED = "gift-note-print"


def test_a_feature_whose_parts_have_not_ended_is_not_started_again(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    tasks.create(
        where.state,
        record(
            FEATURE,
            ask="gift notes",
            status="queued",
            branch=f"feat/{FEATURE}",
            after=(RUNNING, LANDED),
        ),
    )
    tasks.create(
        where.state,
        record(RUNNING, ask="export the notes", status="building", part_of=FEATURE),
    )
    tasks.create(
        where.state,
        record(LANDED, ask="print the notes", status="landed", part_of=FEATURE),
    )
    git = ModelGit(checkout=where.checkout)
    ports = fake_ports(git, LocalForge(remote=git))
    before = tasks.read(where.state, FEATURE)
    with pytest.raises(Refusal) as refused:
        again_refusals.checked(ports, where, before)
    assert refused.value.code == "again-parts", refused.value.why
    assert RUNNING in refused.value.why, refused.value.why
    assert LANDED not in refused.value.why, refused.value.why
    assert tasks.read(where.state, FEATURE) == before
