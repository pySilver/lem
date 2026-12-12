"""The headings a split puts the feature's criteria under (`lem task split`;
`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 1).

When the owner approved his criteria under part headings, those are the split's. Over an
approval with none, the lead's file gives them at the first run, which writes them on the
feature's own criteria in the write that queues it (`split_records.queued`); from then on a run
again must give the headings the record holds, and the parts made before are read against
those (`part_criteria.py`). His approval stays as he gave it, and each part takes the approval's
own records of its criteria by their numbers, never the file's.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.criteria import digest
from lem.model.task import part_carry

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet
    from lem.model.task.parts import Part
    from lem.records.approvals import Approval
    from lem.records.criterion import Criterion
    from lem.records.task import Task


def headed(criteria: tuple[Criterion, ...]) -> bool:
    """Whether any of the criteria is under a part's heading."""
    return any(criterion.part is not None for criterion in criteria)


def regrouped(
    criteria: tuple[Criterion, ...], groups: tuple[Criterion, ...]
) -> tuple[Criterion, ...]:
    """The criteria, each under the heading that the criterion of its number in `groups` is
    under (none for a number `groups` lacks)."""
    parts = {criterion.number: criterion.part for criterion in groups}
    return tuple(
        replace(criterion, part=parts.get(criterion.number)) for criterion in criteria
    )


def grouping(feature: Task, approval: Approval) -> tuple[Criterion, ...] | None:
    """The criteria whose headings a split's file must give: the approval's, when the owner
    approved them under headings; else the feature's own, once a split wrote its headings
    there; else None, and the file gives them."""
    for criteria in (approval.criteria, feature.criteria.criteria):
        if headed(criteria):
            return criteria
    return None


def grouped(feature: Task, approval: Approval, sheet: Sheet) -> tuple[Criterion, ...]:
    """The approval's own criteria, each under the heading it must be under: as `grouping`
    says, else as the file puts it."""
    groups = grouping(feature, approval) or sheet.criteria
    return regrouped(approval.criteria, groups)


def written(feature: Task, found: tuple[Part, ...]) -> Task:
    """The feature with its own criteria under the headings of the parts `found`, by their
    numbers, and their mark with them; his approvals stay as he gave them."""
    kept = feature.criteria
    wanted = tuple(criterion for part in found for criterion in part.criteria)
    own = regrouped(kept.criteria, wanted)
    if own == kept.criteria:
        return feature
    mark = digest.of_tests(kept.size, own) if kept.size else kept.digest
    return replace(feature, criteria=replace(kept, criteria=own, digest=mark))


def marks(feature: Task, approval: Approval) -> dict[str, str]:
    """The mark each part of the feature took at its split of `approval`, by the part's slug,
    under the headings `grouping` gives; none when no headings are on record."""
    groups = grouping(feature, approval)
    if groups is None:
        return {}
    criteria = regrouped(approval.criteria, groups)
    return part_carry.marks(feature.slug, approval, criteria)
