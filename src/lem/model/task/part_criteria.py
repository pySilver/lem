"""The check of a split's criteria against the feature's (`docs/plans/2026-11-27-a-feature-in-
parts.md`, "The criteria of a part"): the file must be the feature's newest approval word for
word, each criterion's text and case and the heading it is under, on the standard track, and the
personas read it or the read was skipped. What a part then takes of it is
`part_carry.py`'s.

The headings the file must give, and the parts made before are read against, are
`part_groups.py`'s: the approval's, else those a split before wrote on the feature's record,
else the file's own. A part made before is read against its heading's wait too: a part's digest
holds no heading (`part_carry.numbered`), so a newer approval that only adds a mark to a part
made `shaping` would pass, and the part would start before the part his newer approval puts it
after; a split run again refuses it, with the read that queues it
(`docs/plans/2026-12-12-split-names-what-each-part-needs.md`, task 1).
"""

import shlex
from itertools import zip_longest
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import digest
from lem.model.landing import propose_criteria
from lem.model.task import carried, part_carry, part_groups, parts

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet
    from lem.records.approvals import Approval
    from lem.records.criterion import Criterion
    from lem.records.record import Record
    from lem.records.task import Task

CODE = "split-differs"
HIS = "the owner approved it"


def heading(criterion: Criterion) -> str:
    """The heading a criterion is under, as the owner's page shows it."""
    return criterion.part or "The whole feature"


def unlike(
    number: int, want: Criterion | None, have: Criterion | None, placed: str = HIS
) -> str | None:
    """How criterion `number` of the file, `have`, is not the approved one, `want`, or
    None; `placed` says who put `want` under its heading."""
    if want is None or have is None:
        more = "the file" if want is None else "the approval"
        return f"{more} has criterion {number}, and the other has none"
    said, approved = digest.whole(have), digest.whole(want)
    if not digest.same(approved, said):
        return f"criterion {number} says {said!r}, and the owner approved {approved!r}"
    if want.part != have.part:
        return (
            f"criterion {number} is under {heading(have)!r}, and {placed} under "
            f"{heading(want)!r}"
        )
    return None


def difference(
    wanted: tuple[Criterion, ...], sheet: Sheet, placed: str = HIS
) -> str | None:
    """The first way the file is not the approved criteria `wanted`, under the headings
    `placed` says who gave, said, or None. Its size is the approval's: a file of Size: small
    holds one criterion, which is no split."""
    pairs = enumerate(zip_longest(wanted, sheet.criteria), start=1)
    found = (unlike(number, *pair, placed=placed) for number, pair in pairs)
    return next((said for said in found if said is not None), None)


def newest_of(task: Task) -> Approval:
    """The feature's newest approval, of the standard track; refused when there is none."""
    slug = task.slug
    approvals = task.criteria.approvals
    if not approvals:
        raise Refusal(
            CODE,
            f"nobody approved the criteria of {slug}, and a split copies the owner's yes",
            f"his yes comes first: lem criteria approve {slug} --file FILE",
        )
    if approvals[-1].size == "small":
        raise Refusal(
            CODE,
            f"{slug} takes the fast track, and a feature in parts takes the standard track",
            "a change that one criterion holds is one task, with no parts",
        )
    return approvals[-1]


def approval_of(record: Record, sheet: Sheet) -> Approval:
    """The feature's newest approval, when the file is its text word for word under the
    headings it must give (`part_groups.grouped`) and the personas read it or the read was
    skipped; refused when not."""
    slug = record.task.slug
    newest = newest_of(record.task)
    placed = HIS if part_groups.headed(newest.criteria) else "the split before put it"
    said = difference(part_groups.grouped(record.task, newest, sheet), sheet, placed)
    if said is not None:
        raise Refusal(
            CODE,
            f"the file is not the criteria of {slug} the owner approved: {said}",
            f"split the text of approval {newest.number}, word for word; a change of it is "
            f"his yes again first: lem criteria approve {slug} --file FILE",
        )
    unread = propose_criteria.unread(record)
    if unread is not None:
        raise unread
    return newest


def other_than(every: tuple[Record, ...], feature: Task, newest: Approval) -> list[str]:
    """The parts of `feature` whose criteria, as they took them at the split, are not the
    ones `newest` holds under their heading (`part_groups.marks`): other words, or no such
    part any more. An approval of the same texts again is no change
    (`model/criteria/contract.py`)."""
    marks = part_groups.marks(feature, newest)
    found: list[str] = []
    for record in every:
        kept = carried.approval(record)
        if kept is None or record.task.part_of != feature.slug:
            continue
        if marks.get(record.task.slug) != kept.digest:
            found.append(record.task.slug)
    return found


def headed_parts(feature: Task, newest: Approval) -> dict[str, parts.Part]:
    """The parts of `newest` under the headings `part_groups.grouping` gives, by slug; none
    when no headings are on record."""
    groups = part_groups.grouping(feature, newest)
    if groups is None:
        return {}
    criteria = part_groups.regrouped(newest.criteria, groups)
    return {part.slug: part for part in parts.parts_of(feature.slug, criteria)}


def unwaited(
    every: tuple[Record, ...], feature: Task, newest: Approval
) -> list[tuple[Task, parts.Part]]:
    """Each part of `feature` made before whose `after` lacks a part that its heading in
    `newest` makes it wait for, with that heading's part (`headed_parts`)."""
    wanted = headed_parts(feature, newest)
    found: list[tuple[Task, parts.Part]] = []
    for record in every:
        task = record.task
        part = wanted.get(task.slug)
        if task.part_of != feature.slug or part is None:
            continue
        if not set(part.after) <= set(task.after):
            found.append((task, part))
    return found


def shape_words(task: Task) -> str:
    """The words of a read again of `task` that keep its read on record: its type, why, its
    careful topics and what comes next (`lead` for a part), which a read with no `--then`
    would drop."""
    shape = task.shape
    if shape is None:
        return "--type TYPE --why WHY --track full --then lead"
    topics = map(shlex.quote, shape.careful)
    careful = "".join(f" --careful {topic}" for topic in topics)
    then = shape.then or "lead"
    words = f"--type {shape.type} --why {shlex.quote(shape.why)} --track full"
    return f"{words}{careful} --then {then}"


def read_line(feature: Task, pair: tuple[Task, parts.Part]) -> str:
    """The read that queues the part's task after each part its heading waits for, the two
    of `pair`, with the owner's order when his approval gave the heading's mark."""
    task, part = pair
    after = " ".join(f"--after {slug}" for slug in part.after)
    line = f"lem task read {task.slug} {shape_words(task)} {after}"
    order = part_carry.order_of(feature, part)
    return line if order is None else f"{line} --order {shlex.quote(order)}"


def unqueued(every: tuple[Record, ...], feature: Task, newest: Approval) -> None:
    """Refuse a split again over a part made before that does not wait for a part its heading
    in the owner's newest approval names: the part would start before it."""
    found = unwaited(every, feature, newest)
    if not found:
        return
    names = ", ".join(pair[0].slug for pair in found)
    reads = "; ".join(read_line(feature, pair) for pair in found)
    raise Refusal(
        "split-moved",
        f"{names} took the criteria of {feature.slug} at the split, and the heading of each "
        f"in the owner's newest approval of them, {newest.number}, makes it wait for a part "
        "it does not wait for: a split runs once",
        f"queue each part after the parts its heading names: {reads}; then run the split "
        "again",
    )


def stale(every: tuple[Record, ...], feature: Task) -> None:
    """Refuse a split again over parts that took another approval than the feature's newest,
    or that do not wait for a part their heading in it names (`unqueued`): a change after the
    split goes into each part, never into a part made again."""
    approvals = feature.criteria.approvals
    if not approvals:
        return
    newest = approvals[-1]
    names = ", ".join(sorted(other_than(every, feature, newest)))
    if not names:
        unqueued(every, feature, newest)
        return
    raise Refusal(
        "split-moved",
        f"{names} took the criteria of {feature.slug} at the split, and the owner's newest "
        f"approval of them, {newest.number}, words them otherwise or has no such part: a "
        "split runs once",
        "a change of a part's criteria is the part's own: lem criteria change PART --file "
        "FILE, then his yes, lem criteria approve PART --file FILE; a new part is lem task "
        f"open SLUG --part-of {feature.slug}; a part he no longer wants, he drops with "
        "/lem drop PART",
    )
