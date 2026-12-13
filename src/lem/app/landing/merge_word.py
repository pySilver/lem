"""The owner's word over a merge call whose outcome nobody knows (`landing.md` C, "In `open`":
a new call only on his explicit word after his check of GitHub; E, "Stop or lost reply around
the merge call"), and his word while the merge agent's read, or the gap a read names, is due,
or while the builder of that gap works; and any merge while it waits behind the front of the
merge line, which the merge refuses with the task at the front.

His word over a kept intent names the moment of that call (`--checked`), which he reads in the
refusal that asked him to check GitHub: the command that wrote the intent cannot carry it, so a
replay of that command is refused, and a new call writes a new intent with a new moment. The
word is noted with what the forge showed when it came.
"""

from typing import TYPE_CHECKING

from lem.app.landing import changes
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import (
    counted_read,
    front_refusal,
    merge,
    merge_approval,
    merge_front,
    merge_gap,
    merge_recheck,
    merge_standing,
)
from lem.model.landing.merge_evidence import new_call_refusal
from lem.records.journal.task import OwnerAct

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing import world
    from lem.model.landing.merge_asked import Asked
    from lem.records.landing.merge import MergeIntent
    from lem.records.record import Record

# The due steps beside which his word merges the tip he saw: the merge agent's read, and the
# gap a read names (`model/landing/merge_gap.py`); the wait while its builder works takes it
# too (`building`).
BESIDE = frozenset(("merge-review", "gap"))


def explicit(asked: Asked, intent: MergeIntent, found: object) -> bool:
    """Whether a new call goes over the intent on record: only while GitHub shows the pull
    request open with nothing of the call (`found`, the reconcile's refusal), on the owner's
    own word for its tip that names the moment of that call."""
    if not isinstance(found, Refusal) or found.code != "intent":
        return False
    named = asked.checked == clock.compact(intent.at)
    return named and merge_standing.word(asked) and asked.tip == intent.tip


def unchecked(asked: Asked) -> None:
    """Refuse `--checked` where no merge call of an unknown outcome is on record."""
    if asked.checked is None:
        return
    raise Refusal(
        "checked",
        f"--checked names a merge call of {asked.checked}, and none is on record",
        "the owner merges with the words lem land next names",
    )


def heard(context: Context, record: Record, intent: MergeIntent) -> Record:
    """Note the owner's word and retire the checked intent if a new proposal is due."""
    stopped = new_call_refusal(record)
    if stopped is not None and stopped.code not in {"careful-review", "review-answer"}:
        raise stopped
    pull = context.world.pull
    shown = f"{pull.state} at {pull.head}" if pull else "no pull request"
    stamp = clock.compact(intent.at)
    entry = OwnerAct(
        at=context.world.now,
        act="merge again after his check of GitHub",
        question=f"the merge call of {stamp}",
        option=shown,
    )
    return context.write(
        record,
        lambda before: changes.noted(
            changes.landing(before, intent=None) if stopped else before, entry
        ),
    )


def admits(asked: Asked, context: Context, due: world.Due) -> bool:
    """Take the owner's word beside a due read, a due gap or the work of its builder, or a
    stale approval beside a due recheck; and any merge beside the wait that the front of the
    merge line puts in place of a merge (`merge.front_wait`), so that the merge meets the
    front's refusal under the merge lock, and the owner's word refused there is kept as his
    approval that stands (`front_kept.py`).

    The locked merge records a moved base and the session takes the new round. His word on an
    approval of his that waits behind the front of the merge line is refused with the task at
    the front and the approval that stands (`stood`); his word on a task that the merge agent's
    read holds in the line behind the front is taken as his word beside the front's wait
    (`behind`), so that the front's refusal under the merge lock keeps it as his approval.
    """
    if due == merge.front_wait(context.record, context.world):
        return True
    if behind(asked, context, due):
        stood(context)
        return True
    if due.step == "start" and merge_recheck.moved(
        context.record.landing, context.world.base
    ):
        return asked.standing or (merge_standing.word(asked) and asked.tip is not None)
    beside = due.step in BESIDE or building(context, due)
    return beside and merge_standing.word(asked) and asked.tip is not None


def building(context: Context, due: world.Due) -> bool:
    """Whether `due` is the wait while the builder of the gap round works
    (`merge_gap.session_step`)."""
    record = context.record
    landing = record.landing
    if due.step != "wait" or landing is None:
        return False
    return (
        merge_gap.session_step(record, counted_read.counted(record, context.world))
        == due
    )


def behind(asked: Asked, context: Context, due: world.Due) -> bool:
    """Whether the owner's own word is for a task whose authority (his approval that stands,
    or the merge agent's read that says merge) waits behind the front of the merge line for
    its run on the moved base: the due step is that wait (`merge_front.resumes`)."""
    if not merge_standing.word(asked) or due.step != "wait":
        return False
    record, seen = context.record, context.world
    if due != merge_front.resumes(record, seen):
        return False
    return merge_front.waits(record, land=seen.rules.land)


def stood(context: Context) -> None:
    """Refuse the owner's word on a task whose approval of his stands and waits behind the
    front of the merge line: it keeps its place, so his word changes nothing, and the refusal
    names the task at the front. Nothing is refused for a task the merge agent's read holds in
    the line, whose approval Lem has not recorded."""
    record, seen = context.record, context.world
    if merge_approval.stands(record).standing is None:
        return
    refused = front_refusal.refusal(record, seen, stands=True)
    if refused is not None:
        raise refused
