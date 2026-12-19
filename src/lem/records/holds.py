"""What holds a task where it is, beside its status: the owner's answer, a breaker, a block,
his park, or the release stop of an older Lem."""

from typing import Literal

from lem.records.base import Moment, Slug, Tagged

# What the owner's answer is awaited on.
# `request` is the read of the request's one question (`stages/request.md` step 1). No release after
# Lem 0.4.8 writes `skip-read`, and a task that holds it began on 0.4.8 or before. The value stays
# so that such a record still reads: `store.tasks.every` refuses a step when one record does not.
type OwnerWait = Literal[
    "interview", "criteria", "skip-read", "fact", "step", "plan", "order", "request"
]


# The place of an owner's hold, fixed by the write that puts it: the task's session (a talk), or
# the task's thread in the Inbox. The question of a request or an order waits there; that of the
# interview or the criteria waits where the ask that carries it was kept
# (`model/asks/place_kept.py`).
type HoldPlace = Literal["session", "inbox"]


class OwnerHold(Tagged, tag="owner", frozen=True, kw_only=True):
    """Where the task waits for the owner's answer. `place` stays as put even after a move to the
    Inbox (`model/asks/moved.py`), and defaults to the Inbox for an older hold. The ask decides
    the place of an interview or the criteria (`model/asks/place_kept.py`). With no `explainer`
    the message goes alone.
    """

    on: OwnerWait
    line: str
    since: Moment
    place: HoldPlace = "inbox"
    explainer: str | None = None


class BreakerHold(Tagged, tag="breaker", frozen=True, kw_only=True):
    """Breaker `number` waits for his help, his start again or his drop."""

    number: int
    since: Moment


class Blocked(Tagged, tag="blocked", frozen=True, kw_only=True):
    """Why a task stopped, the fix and the task whose landing clears it. `repaired` marks the block
    of a repair that lost a part of the record (`lem task repair --blocked`), which only the
    owner's go on lifts (`lem task repair --confirmed`); the release before reads past the key,
    and reads the block as one with no seat.
    """

    why: str
    fix: str
    after: Slug | None = None
    seat: str | None = None
    since: Moment
    repaired: bool = False


class Parked(Tagged, tag="parked", frozen=True, kw_only=True):
    """His park: the status stays, and his resume clears it and gives back the hold the park
    put aside (`held`: a breaker that waited waits again)."""

    since: Moment
    words: str | None = None
    held: OwnerHold | BreakerHold | Blocked | None = None


class ReleaseHold(Tagged, tag="release", frozen=True, kw_only=True):
    """The stop of Lem 0.4.28 and older on a task begun two releases back, which a dropped task
    may still hold: its resume starts a new request (`app/tasks/resume.py`). The store reads it
    gone on a task that is not ended (`store/old_stop.py`)."""

    began: str
    running: str
    say: str
    since: Moment


type Hold = OwnerHold | BreakerHold | Blocked | Parked | ReleaseHold
