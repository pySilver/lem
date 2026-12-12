"""The criteria a part takes from its feature (`docs/plans/2026-11-27-a-feature-in-parts.md`,
"The criteria of a part").

A part's criteria are the approval's own records of its heading's criteria, numbered from 1,
with the feature's approval and the personas' read copied onto it with the part's own mark, as
a resume carries a dropped task's criteria in one record (`model/task/resumes.py
breaker_task`). So the landing of a part finds a read on record
(`model/landing/propose_criteria.py unread`) of the criteria it holds
(`app/landing/pr_unread.py`), and needs no second read and no second yes. A read of other texts
than the approved ones keeps its own mark, so a part shows the change that read missed, as its
feature would. The skip of the read goes with his approval in the same way.

A part also takes the owner's order from its heading when his own approval gave the heading a
mark that names parts (`order_of`; `docs/plans/2026-12-12-split-names-what-each-part-needs.md`,
criterion 8): the part's record and the check of a split run again (`part_criteria.py`) read it
from here.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.criteria import digest, rewrites
from lem.model.landing import propose_criteria
from lem.model.task import parts
from lem.records.criteria import Criteria

if TYPE_CHECKING:
    from lem.records.approvals import Approval, PersonaRead
    from lem.records.criterion import Criterion
    from lem.records.task import Task


def numbered(criteria: tuple[Criterion, ...]) -> tuple[Criterion, ...]:
    """A part's criteria, numbered from 1: the whole set of its own task, under no heading."""
    return tuple(
        replace(criterion, number=number, part=None)
        for number, criterion in enumerate(criteria, start=1)
    )


def read_of(feature: Task, approval: Approval, mark: str) -> tuple[PersonaRead, ...]:
    """The feature's newest read as the part keeps it: with the part's mark when it read the
    approved texts, a persona's rewrite taken since as read (`model/criteria/rewrites.py`),
    else with its own. Its counts stay those of the feature's criteria, which nobody split by
    part, and the part's pull request says whose they are (`app/landing/pr_read.py`)."""
    read = propose_criteria.newest(feature)
    if read is None:
        return ()
    same = rewrites.approval_read(read, feature, approval)
    digest_kept = mark if same else read.digest
    return (replace(read, digest=digest_kept, changes=0),)


def skipped(task: Task, criteria: Criteria) -> Criteria:
    """The part's criteria with the skip of the read, when his approval made it
    count for the feature."""
    kept = task.criteria
    if kept.skip != "yes" or kept.skip_approval is None:
        return criteria
    return replace(criteria, skip="yes", skip_at=kept.skip_at, skip_approval=1)


def carried(
    feature: Task, approval: Approval, criteria: tuple[Criterion, ...]
) -> Criteria:
    """What the part knows of its criteria: the heading's criteria, the feature's approval as
    its first, and the feature's read or its skip. The feature's wait for his
    yes stays the feature's: the part's pull request names the approval as the feature's
    (`app/landing/pr_approval.py`)."""
    own = numbered(criteria)
    mark = digest.of_texts(approval.size, own)
    copy = replace(
        approval, number=1, digest=mark, criteria=own, how=None, replaces=None
    )
    made = Criteria(
        size=approval.size,
        why=approval.why,
        criteria=own,
        digest=digest.of_tests(approval.size, own),
        approvals=(copy,),
        reads=read_of(feature, approval, mark),
    )
    return skipped(feature, made)


def marks(
    feature: str, approval: Approval, criteria: tuple[Criterion, ...]
) -> dict[str, str]:
    """The mark each part takes at the split of the approved criteria, which `criteria` hold
    under their headings, by the part's slug."""
    found = parts.parts_of(feature, criteria)
    return {
        part.slug: digest.of_texts(approval.size, numbered(part.criteria))
        for part in found
    }


def order_of(feature: Task, part: parts.Part) -> str | None:
    """The owner's order a part takes from its heading, or None: only a heading whose mark
    names parts, in his own newest approval of the feature (`by` `owner`, and the heading among
    that approval's own criteria, not a heading a lead gave over his approval of flat
    criteria). An approval without him (`read`, `alone`, `lem`) and a heading with no mark give
    none."""
    approvals = feature.criteria.approvals
    if not part.marked or not approvals:
        return None
    newest = approvals[-1]
    headings = {criterion.part for criterion in newest.criteria}
    if newest.by != "owner" or part.heading not in headings:
        return None
    return f"the yes of the owner to the heading “{part.heading}”, approval {newest.number}"
