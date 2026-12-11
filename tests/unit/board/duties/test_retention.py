"""What an old ended task keeps after retention's cut (`lem prune` and the server's hourly run):
its small record, which holds what its Artifacts page reads, the request, the criteria and the
merge review, and the approved criteria with each change recorded after the approval, so that
the criteria the board shows are the same before and after the cut."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.decisions.changes import changes_of
from lem.records.approvals import Approval
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import CriterionChanged
from lem.records.journal.task import StateNoted
from lem.store import tasks
from lem.store.retention.run import pruned

if TYPE_CHECKING:
    from pathlib import Path

ENDED = MOMENT + timedelta(days=1)
# 31 days after the task's last event, which is where retention counts from
# (`lem.store.retention.activity`, `rules.newest`), not from its landing.
LATER = ENDED + timedelta(days=31)
DOCUMENTS = ("task.md", "criteria.md", "merge-review.md")
CHECK_LOG = "checks/1-make.txt"


@pytest.fixture
def state(tmp_path: Path) -> Path:
    """A state folder of this Lem's form."""
    found = tmp_path / ".lem" / "state"
    found.mkdir(parents=True)
    (found / ".gitignore").write_text("*\n")
    return found


def approved() -> Criteria:
    """Criteria with one approval of the owner's."""
    criterion = Criterion(number=1, text="Keep the gift note")
    approval = Approval(
        number=1,
        at=MOMENT,
        by="owner",
        size="small",
        why="one file",
        digest="approved",
        criteria=(criterion,),
        how="write it",
    )
    return Criteria(
        size="small",
        why="one file",
        criteria=(criterion,),
        how="write it",
        digest="approved",
        approvals=(approval,),
    )


def test_an_old_task_keeps_its_documents_its_approval_and_the_change_after_it(
    state: Path,
) -> None:
    added = CriterionChanged(
        id=1,
        at=MOMENT + timedelta(hours=1),
        how="added",
        criterion=2,
        why="the review found the wrap",
        approval=1,
        now="Wrap the gift note",
        by="lead",
    )
    made = record(
        "old-task",
        status="landed",
        since=ENDED,
        criteria=approved(),
        decisions=(added,),
    )
    landed = StateNoted(at=ENDED, status="landed", line="the pull request is merged")
    made = tasks.create(state, replace(made, journal=(landed,)))
    folder = state / "tasks" / "old-task"
    for name in (*DOCUMENTS, CHECK_LOG):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{name}\n")
    expected = changes_of(made.task).expected
    assert expected == ("Keep the gift note", "Wrap the gift note")

    run = pruned(state, 30, "test", LATER, dry=False)

    assert run.old == 1
    assert not (folder / CHECK_LOG).exists()
    assert [name for name in DOCUMENTS if not (folder / name).is_file()] == []
    found = tasks.read(state, "old-task").task
    assert found.criteria.approvals == made.task.criteria.approvals
    assert found.decisions == (added,)
    assert changes_of(found).expected == expected
