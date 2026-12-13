"""`merge-review`: the merge agent's read of the proposed tip on a base (`landing.md` C, "In
`open`"; D, the merge read's carry and the safe read on a moved base; E, "Base moved, open PR",
"Two unusable answers", "No answer").

A read covers the base its brief named, by that base's tree: a later move of origin's base
covers nothing, and an empty commit or a revert to the same tree moves nothing. Only the newest
settled read of the tip covers a base: an older read of a tree is never selected again. On a
base it does not cover, the newest read is kept when its merge is not the merge agent's
(`kept_read.py`): a moved base takes a new read only when no read is kept there. A read settles
the question of its tip and base when it gave a verdict, or when it is the second answer that
could not be recorded: on a base that did not move it calls the owner with no verdict, on a
moved base it is another round (`main:land.unread_next`); the answers that could not be
recorded count in one round, so a fresh merge agent of a new round has two tries. A read of the
tip that says another round is answered by a passed run of that tip in a later round than the
read's (`read_round.py`): a round that rebases makes a new tip, which the read does not name,
and a round on a tip that holds the base runs the checks there and keeps the tip. An answered
read stays the newest settled read of its tip, covers no base and is kept on none, so a fresh
merge agent reads the tip on the base as it is now. A call keeps the gap a builder can close
that it names (`merge_gap.py`). A read keeps whether the owner's careful word was on the task
when it was made: a read made before the word counts for no proposal that holds it, so a fresh
merge agent reads the change as careful, also when the full review leaves the tip as it was.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import green_proof, merge_gap, merge_said, read_round
from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.propose import MergeRead
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.record import Record

STEP = "merge-review"
ROUND = merge_said.ROUND


class Briefed(Frozen, frozen=True, kw_only=True):
    """The brief a reply answers: its tip and base, the tree of that base, whether that tree
    is not the tree of the base the checks ran on (a moved base), and the seat, the brief and
    the number of the dispatch that started the agent (`dispatches.py`)."""

    tip: Sha
    base: Sha
    base_tree: Sha
    moved: bool
    by: str | None = None
    brief: str | None = None
    dispatch: int | None = None


def settled(read: MergeRead) -> bool:
    """Whether a read answers its tip and base for good: a verdict, another round, or the
    second answer that could not be recorded."""
    return (
        read.verdict is not None
        or read.base_call == ROUND
        or read.attempts >= merge_said.TRIES
    )


def another_round(landing: Landing) -> MergeRead | None:
    """The newest read of the proposed tip that says another round, while no passed run of a
    later round answers it (`read_round.answered`)."""
    tip = landing.proposed.tip if landing.proposed else None
    found = [
        read for read in landing.reads if read.tip == tip and read.base_call == ROUND
    ]
    newest = found[-1] if found else None
    if newest is None or read_round.answered(landing, newest):
        return None
    return newest


def latest(landing: Landing, tree: str | None = None) -> MergeRead | None:
    """The newest settled read of the proposed tip (the merge agent's word for the tip, of any
    base), or with `tree` that read when its base has that tree (the read that covers origin's
    base as it is now), else None: an older read of the tree is never selected again, so a base
    that went back to an earlier tree is a moved base, which takes a new read unless the newest
    read is kept there (`kept_read.counts`). A read that asked another round, which a passed run
    answered, covers no tree and is kept on none: its verdict is of a base the tip was not
    checked on, and a fresh merge agent reads the tip on the base as it is now. A proposal that
    holds the owner's careful word counts no read made before it."""
    proposed = landing.proposed
    tip = proposed.tip if proposed else None
    word = bool(proposed and proposed.owner_careful)
    found = [
        read
        for read in landing.reads
        if read.tip == tip and settled(read) and (read.owner_careful or not word)
    ]
    newest = found[-1] if found else None
    if newest is None or tree is None:
        return newest
    if newest.base_call == ROUND and read_round.answered(landing, newest):
        return None
    return newest if newest.base_tree == tree else None


def made(
    landing: Landing, briefed: Briefed, reply: str | None, now: Moment
) -> MergeRead:
    """The read of `reply` to the brief `briefed`: a verdict with its why and the gap it
    names, or an answer that could not be recorded, the first or the second of its tip and
    base in the landing's round, which settles."""
    read = MergeRead(
        tip=briefed.tip,
        base=briefed.base,
        base_tree=briefed.base_tree,
        by=briefed.by,
        brief=briefed.brief,
        dispatch=briefed.dispatch,
        no_answer=reply is None,
        at=now,
    )
    problem = merge_said.problem_of(reply, moved=briefed.moved)
    if reply is not None and problem is None:
        gap = merge_gap.gap_of(reply, moved=briefed.moved)
        return replace(merge_said.answered(read, reply, moved=briefed.moved), gap=gap)
    count = 1 + sum(
        not settled(earlier)
        for earlier in landing.reads
        if (earlier.tip, earlier.base) == (briefed.tip, briefed.base)
        and read_round.of_round(landing, earlier)
    )
    # Every unusable reply supplies a nonempty problem.
    problem = problem or ""  # pragma: no mutate
    return merge_said.unrecorded(
        read, (reply, problem), count=count, moved=briefed.moved
    )


def decide(
    record: Record, briefed: Briefed, reply: str | None, now: Moment
) -> Refusal | MergeRead:
    """The read to record for the reply to the brief `briefed`, or why it is refused: no
    proposal, a reply of a brief of another tip, or a tip whose read said another round that no
    passed run of a later round answers yet. The read keeps the digest of the criteria now."""
    landing = record.landing or Landing()
    slug = record.task.slug
    shown = landing.proposed.tip if landing.proposed else None
    if shown is None:
        return Refusal(
            "no-pull",
            f"{slug} proposes no pull request yet",
            f"lem land propose {slug} comes first",
        )
    if briefed.tip != shown:
        return Refusal(
            "old-tip",
            f"the reply is of the brief of {briefed.tip}, and the proposal is {shown} now: "
            "it read an earlier proposal, and it is not written down",
            f"lem land merge-review {slug} writes the brief of this one, and a fresh merge "
            "agent reads it",
        )
    if not briefed.by:
        return Refusal(
            "brief-seat",
            f"no seat is kept with the brief of {shown} on {briefed.base}",
            f"lem land merge-review {slug} writes the brief with its seat for a fresh agent",
        )
    if another_round(landing) is not None:
        return Refusal(
            "another-round",
            f"the merge agent's read of {shown} said that the moved base needs another round "
            "of the checks, and no passed run of a later round answers that yet",
            f"lem land next {slug} names the new round",
        )
    read = made(landing, briefed, reply, now)
    return replace(
        read,
        owner_careful=record.task.owner_careful is not None,
        criteria_digest=green_proof.criteria_digest(record.task),
    )


def again(read: MergeRead) -> Refusal | None:
    """The refusal after a first answer that could not be recorded, which a fresh merge
    agent answers again; None for a read that settles."""
    if settled(read):
        return None
    return Refusal(
        "no-verdict",
        f"the merge agent's answer was not recorded: {read.why}; the merge agent is asked "
        "again",
        "a fresh merge agent reads the same brief, and its reply is written down with the "
        "same --tip, --base and --dispatch",
    )
