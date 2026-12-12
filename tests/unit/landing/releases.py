"""The form of the landing's record as an older release reads it, for the tests of the two
releases (`AGENTS.md`, "A change of the form of a record"): `Landing` as Lem 0.4.29 reads it,
for the key of the tests a base broke
(`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, criterion 9)."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.checks import Checked
from lem.records.landing.merge import (
    Cleaned,
    MergeAccepted,
    Merged,
    MergeIntent,
    Refused,
    Unclean,
)
from lem.records.landing.propose import (
    GapRound,
    MergeDispatch,
    MergeRead,
    Proposed,
    Standing,
)
from lem.records.landing.record import Pull, StopAnswer, StopList
from lem.records.landing.review import Filed, JevRead, Reviewed
from lem.records.landing.start import Based, Polished, Rebuilt, Resolution, Started


class LandingOf0429(Frozen, frozen=True, kw_only=True):
    """`Landing` as Lem 0.4.29 reads it (`src/lem/records/landing/record.py` at v0.4.29), and it
    reads past the rest. A struct it holds stands as the current one: `Polished`, the one its
    case fills, did not change since, and `Proposed` gained a key that the case leaves out."""

    round: int = 1
    relands: int = 0
    phase: Literal["preparing", "open", "merged", "ended"] = "preparing"
    pull: Pull | None = None
    pushed: Sha | None = None
    unconfirmed: tuple[Sha, ...] = ()
    taken: Sha | None = None
    started: Started | None = None
    based: Based | None = None
    polished: Polished | None = None
    checked: Checked | None = None
    reviews: tuple[Reviewed, ...] = ()
    filed: tuple[Filed, ...] = ()
    resolution: Resolution | None = None
    proposed: Proposed | None = None
    reads: tuple[MergeRead, ...] = ()
    dispatches: tuple[MergeDispatch, ...] = ()
    standing: Standing | None = None
    refused: Refused | None = None
    intent: MergeIntent | None = None
    accepted: MergeAccepted | None = None
    merged: Merged | None = None
    cleaned: Cleaned | None = None
    jev: tuple[JevRead, ...] = ()
    archived: tuple[Reviewed, ...] = ()
    rebuilt: tuple[Rebuilt, ...] = ()
    gap_round: GapRound | None = None
    seen: Moment | None = None
    setup_due: Sha | None = None
    unclean: Unclean | None = None
    answers: tuple[StopAnswer, ...] = ()
    stop_lists: tuple[StopList, ...] = ()
