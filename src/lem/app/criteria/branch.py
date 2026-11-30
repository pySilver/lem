"""What a task's branch changed, as its worktree stands, and the refusal of a criterion's test
line that names a file of that change which is no test (`checks_red.only_tests`).

`lem criteria record` reads it before it keeps the criteria. The worktree is read as it is: a
builder may record before it commits, and a source file it changed and has not committed yet is
the same defect. So the change is each file that differs between the worktree and its merge-base
with the task's base, committed or not, and each file git neither tracks nor ignores.
"""

from typing import TYPE_CHECKING

from lem.app.criteria import where
from lem.app.landing import checks_git, checks_red_places
from lem.app.tasks import bases
from lem.model.landing import checks_red

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.records.criterion import Criterion
    from lem.records.record import Record


def changed(here: where.Here, record: Record) -> frozenset[str]:
    """Each file the task's branch changed in its worktree, as git names it."""
    worktree = where.worktree_of(here)
    base = bases.bound(here.workspace, record)
    onto = checks_red_places.onto_of(here.workspace.checkout, base)
    merged = checks_git.text(worktree, "merge-base", "HEAD", onto).strip()
    tracked = checks_git.listed(
        worktree, "diff", "--name-only", "--no-renames", "-z", merged, "--"
    )
    return frozenset((*tracked, *checks_git.untracked(worktree)))


def checked(here: where.Here, record: Record, criteria: Sequence[Criterion]) -> None:
    """Refuse the criteria when a test line names a file the branch changed that is no test;
    criteria with no test read no git."""
    if not any(each.tests for each in criteria):
        return
    refusal = checks_red.only_tests(criteria, changed(here, record))
    if refusal is not None:
        raise refusal
