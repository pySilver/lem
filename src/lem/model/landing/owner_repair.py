"""The owner's repair at the merge call (`records/landing/repair.py`;
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 1): the hold of the tip
he asked to repair, the step of the task's session while the repair runs, and the moments from
which the review counts its rounds again.

While his newest repair of the proposed tip has not ended, that tip merges by no route: the merge
agent's read that says merge clears nothing (`merge_authority.authority`, outside its `verdict`
gate), his approval of the tip does not stand (`merge_approval.stands`), and his own merge word of
it is refused (`refusal`, decision 14 of the task). The task's session waits meanwhile: for his
answer to the question of what to repair while the repair has no words of his, then for the
builder of the repair (`session_step`), and that wait comes before any new round of the tip while
its builder committed nothing (`before_round`; `start_said.repairing` refuses the round), since the
round would rebase the tip and leave the repair out. The builder's commit moves the tip, and the
new round's review counts its rounds from the repair's moment (`review_due.since`), at least a
round (`review_due.floor`). A repair that ended with no commit holds nothing and counts nothing: the
merge of its tip is his again, whatever `branch.land` says now (`ENDED`, decision 13 of the task),
and an approval of his from before the repair does not stand for it and moves to no new tip
(`merge_approval.judgment`), so that his merge question goes to him once more.

The writes of `lem land repair` (`app/landing/owner_repair.py`, task 2) are here too: his repair,
with the start of its builder's span when it has his words (`begun`); his words on a repair that
waited for them, with that start (`filled`); and its end with no commit, with the end of that
span (`closed`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing.world import Due, World
from lem.model.task import span_forms, spans
from lem.records.landing.record import Landing
from lem.records.landing.repair import RepairEnded

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.repair import OwnerRepair
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

# The job of the span of the builder of his repair, which the write of his repair with what to
# repair starts.
BUILDER = span_forms.OWNER_REPAIR_JOB
# Why the merge agent may not merge, and why his approval does not stand, while his repair of the
# proposed tip has not ended.
HELD = (
    "the owner answered the merge call on this tip with Repair, and the repair has not ended: "
    "nothing merges this tip"
)
# Why the merge of a tip is his after the builder of his repair of it committed nothing.
ENDED = "the builder of the owner's repair of this tip committed nothing, so its merge is his"
# Why his approval from before his repair does not stand for the tip once the repair ended.
BEFORE = "the owner answered the merge call on this tip with Repair after his approval"


def of_tip(landing: Landing) -> OwnerRepair | None:
    """His newest repair of the proposed tip; None with no proposal or no repair of it."""
    proposed = landing.proposed
    if proposed is None:
        return None
    found = [one for one in landing.repairs if one.tip == proposed.tip]
    return found[-1] if found else None


def running(landing: Landing) -> OwnerRepair | None:
    """His newest repair of the proposed tip while it has not ended: it waits for what to
    repair, or its builder works; None otherwise."""
    found = of_tip(landing)
    return found if found is not None and found.ended is None else None


def ended(landing: Landing) -> OwnerRepair | None:
    """His newest repair of the proposed tip once its builder ended with no commit; None
    otherwise."""
    found = of_tip(landing)
    return found if found is not None and found.ended is not None else None


def marks(landing: Landing) -> tuple[Moment, ...]:
    """The moments of his repairs after which the review counts its rounds and its silent
    attempts again: every repair but one that ended with no commit, which no round reads."""
    return tuple(one.at for one in landing.repairs if one.ended is None)


def newest_open(landing: Landing) -> OwnerRepair | None:
    """His newest repair that did not end with no commit, of any tip; None with none."""
    found = [one for one in landing.repairs if one.ended is None]
    return found[-1] if found else None


def held(landing: Landing) -> str | None:
    """Why his approval on record does not stand for his repair of the proposed tip: the repair
    has not ended, or it ended with no commit and the approval came before it, which his
    Repair answered; None otherwise."""
    if running(landing) is not None:
        return HELD
    found, approval = ended(landing), landing.standing
    if found is None or approval is None or approval.at > found.at:
        return None
    return BEFORE


def session_step(record: Record) -> Due | None:
    """The step of the task's session while his newest repair of the proposed tip has not
    ended: the wait for his answer to the question of what to repair, while the repair has no
    words of his; the wait while its builder works; and the end of a repair whose builder's
    span ended with no end of the repair on record. None when no repair of the proposed tip
    runs."""
    landing = record.landing or Landing()
    found = running(landing)
    if found is None:
        return None
    slug = record.task.slug
    if found.what is None:
        said = (
            f"the owner answered the merge call on {found.tip} with Repair and no note: the "
            "question of what to repair waits for his answer in the task's thread, and "
            f"lem land repair {slug} --tip {found.tip} --reply ID takes it"
        )
        return Due(step="wait", why=said)
    if spans.open_at(record.task.spans, "builder", BUILDER) is not None:
        said = (
            f"a builder makes the owner's repair at the merge, {found.what!r}; when it "
            f"replies with a commit, lem land next {slug} names the new round: run lem land "
            f'start {slug} first, and only then lem task span {slug} builder end --job "'
            f'{BUILDER}"; when it committed nothing, lem land repair {slug} --none "REASON" '
            "ends the repair and its span"
        )
        return Due(step="wait", why=said)
    said = (
        f"the span of the builder of the owner's repair, {found.what!r}, ended with no commit "
        f'and no end of the repair on record: lem land repair {slug} --none "REASON" ends it '
        "with the builder's reason"
    )
    return Due(step="wait", why=said)


def unmoved(record: Record, world: World) -> OwnerRepair | None:
    """His newest repair of the proposed tip while it has not ended and the task's tip is
    still the tip he asked to repair: its builder committed nothing yet. None otherwise."""
    found = running(record.landing or Landing())
    return found if found is not None and world.tip == found.tip else None


def before_round(record: Record, world: World) -> Due | None:
    """The step of the task's session (`session_step`) while his repair of the proposed tip
    runs and its builder committed nothing (`unmoved`): it comes before any new round of that
    tip (a base that moved, a conflict, his careful word, checks due again), since the round
    would rebase the tip and leave his repair out. None otherwise: the builder's commit moves
    the tip, and its round goes."""
    return None if unmoved(record, world) is None else session_step(record)


def refusal(record: Record, *, owner: bool) -> Refusal | None:
    """Why the owner's own merge of the proposed tip may not go (`owner`: the merge is asked
    in his name): his newest repair of that tip has not ended (decision 14 of the task). None
    for any other merge, whose own rules hold it, and after the repair's end with no commit,
    when his merge of the tip takes effect."""
    landing = record.landing or Landing()
    found = running(landing)
    if not owner or found is None:
        return None
    slug = record.task.slug
    named = "no words of his yet" if found.what is None else repr(found.what)
    return Refusal(
        "repair",
        f"the owner's repair of {found.tip} runs ({named}): nothing was merged",
        f"wait for the repair: lem land next {slug} names its step; when its builder "
        f'commits nothing, lem land repair {slug} --none "REASON" ends it, and the owner\'s '
        "merge of the tip is his again",
    )


def begun(record: Record, *, repair: OwnerRepair) -> Record:
    """The record with his repair `repair`, and, when it holds his words of what to repair,
    the start of the span of its builder at its moment: the one write of `lem land repair`.
    A repair with no words of his starts no builder: the question of what to repair waits."""
    landing = record.landing or Landing()
    kept = replace(landing, repairs=(*landing.repairs, repair))
    made = replace(record, landing=kept)
    return made if repair.what is None else building(made, repair.at)


def filled(record: Record, *, what: str, proof: OwnerWord, now: Moment) -> Record:
    """The record with his words `what` of what to repair on his repair of the proposed tip
    that waited for them, with the proof of his word that gave them (`proof`, his answer to
    the question of what to repair), and the start of the span of its builder at `now`."""
    found = running(record.landing or Landing())
    if found is None or found.what is not None:
        return record
    made = swapped(record, found, replace(found, what=what, proof=proof))
    return building(made, now)


def closed(record: Record, *, why: str, now: Moment) -> Record:
    """The record with his repair of the proposed tip ended at `now` with no commit, for the
    builder's reason `why`, and the span of its builder ended at `now` when it is still open:
    the one write of `lem land repair SLUG --none`."""
    found = running(record.landing or Landing())
    if found is None:
        return record
    gone = RepairEnded(at=now, why=why)
    made = swapped(record, found, replace(found, ended=gone))
    at = spans.open_at(made.task.spans, "builder", BUILDER)
    return made if at is None else spans.closed(made, at, now)


def building(record: Record, now: Moment) -> Record:
    """The record with the span of the builder of his repair started at `now`."""
    given = span_forms.Given(name="builder", edge="start", job=BUILDER)
    return spans.started(record, given, now)


def swapped(record: Record, old: OwnerRepair, new: OwnerRepair) -> Record:
    """The record with the newest repair equal to `old` replaced by `new`."""
    landing = record.landing or Landing()
    repairs = list(landing.repairs)
    found = [at for at, one in enumerate(repairs) if one == old]
    repairs[found[-1]] = new
    return replace(record, landing=replace(landing, repairs=tuple(repairs)))
