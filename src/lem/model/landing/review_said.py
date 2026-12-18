"""The record a review agent writes, `reviews/review-N.json`, in the form step 8 of
`prompts/review.md` gives it, read strictly: a key the prompt does not name, a count under 0, a
kind or a call by the bar it does not list, or a name with no why is refused by the decoder,
which names the key (`land.cmd_read` and `land.defects_of` on `main`).

The record counts the change's findings (`must_fix`, `should`, `nit`), lists each must-fix it
counts (`must`), and lists the defects outside the change (`outside`) and the shoulds of the
change it called over the bar (`should_items`). The counts go in the review's record. Each
defect outside the change and each should over the bar gets a finding `rA.N`, which `file`
places. Each must-fix gets a finding `mA.N` (`review_must.number`), a letter of its own, so that
no id of one meets an id of the other.
"""

from typing import Annotated, Literal

import msgspec

from lem.model.landing.bar import Found, Line
from lem.model.landing.review_must import Must, Text
from lem.records.base import Frozen
from lem.records.landing import review as records
from lem.records.landing.review import BarPlace

type Kind = Literal["read", "round", "full"]
type Count = Annotated[int, msgspec.Meta(ge=0)]


class Named(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A profile of the round, or a source that did not answer, with why."""

    name: Line
    why: Line


class Outside(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A defect the base commit has too, or a should of the change over the bar: where, its
    title, the run that shows it, the review's call by the bar, why, and the open item that
    holds it."""

    where: Line
    title: Line
    what: Text
    against: BarPlace = msgspec.field(name="bar")
    why: Line | None = None
    open: str | None = None


class Judged(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The review's verdict on one test's failure on the base: the digest of the evidence the
    brief gave it (`evidence`), whether the failure shows that the behavior the change adds is
    absent and the test ran on the branch (`shows`), and why."""

    evidence: Line
    shows: bool
    why: Line


class Reach(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A test the branch adds out of reach of the topics and the compatibility rule: its
    criterion's number, its file, its name (`test_x`, or `test_x[ID]` for one row of a table
    test), and for a case under two criteria the first line of this criterion's check in it
    (`records.OutOfReach`)."""

    criterion: Annotated[int, msgspec.Meta(ge=1)]
    path: Line = msgspec.field(name="file")
    test: Line
    check: Line | None = None


class Said(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """`review-N.json` as the review agent writes it. `outside` is a list; 0 says none, as
    `main` took it. `bar` lists each lowered bar the review found (`bar.Found`), `[]` for none;
    an answered record with no `bar` (None) is refused when it is recorded
    (`review_form.bar_refused`), and so is one with no `must`, or a `must` that does not hold
    one entry for each must-fix `must_fix` counts (`review_must.refused`).
    `proof` holds one verdict for each test of the proof the brief gave, and `out_of_reach`
    each test out of reach that a should of the change asks the repair to delete."""

    attempt: int
    tip: str
    kind: Kind
    answered: tuple[Line, ...]
    ran: tuple[Named, ...] = ()
    left_out: tuple[Named, ...] = ()
    silent: tuple[Named, ...] = ()
    lowered: tuple[Found, ...] | None = msgspec.field(default=None, name="bar")
    proof: tuple[Judged, ...] = ()
    must_fix: Count = 0
    must: tuple[Must, ...] | None = None
    should: Count = 0
    nit: Count = 0
    outside: tuple[Outside, ...] | Literal[0] = ()
    careful: bool | None = None
    careful_why: Line | None = None
    # The shoulds of the change that pass the bar, each in the form of a defect of `outside`
    # and numbered on after them (`review_outside.entries`), so that `file` gives each its
    # item as it does those defects. A record of the release before has no such key: none.
    should_items: tuple[Outside, ...] = ()
    out_of_reach: tuple[Reach, ...] = ()


def kept(
    entries: tuple[Named, ...] | tuple[Found, ...] | None,
) -> tuple[records.Named, ...]:
    """Names with their why, or each lowered bar with its verdict, as the task's record keeps
    them; none for a record that gives no list."""
    return msgspec.convert(
        entries or (), tuple[records.Named, ...], from_attributes=True
    )


def reached(said: Said) -> tuple[records.OutOfReach, ...]:
    """Each test out of reach, as the task's record keeps it."""
    return msgspec.convert(
        said.out_of_reach, tuple[records.OutOfReach, ...], from_attributes=True
    )


def defects(said: Said) -> tuple[Outside, ...]:
    """The defects outside the change; 0 is none."""
    return () if said.outside == 0 else said.outside


def counts(said: Said) -> records.Counts:
    """The change's findings by level, and the number of defects outside it."""
    return records.Counts(
        must_fix=said.must_fix,
        should=said.should,
        nit=said.nit,
        outside=len(defects(said)),
    )
