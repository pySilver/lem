"""The forms of the landing's records as Lem 0.4.3 reads them (`src/lem/records/landing/` at
v0.4.3), for the tests of the two releases (`AGENTS.md`, "A change of the form of a record"):
`MergeRead` and `Landing` changed since; every struct they hold did not, so the current one
stands for it. And the proposal and the owner's standing approval as Lem 0.4.8 reads them
(`src/lem/records/landing/propose.py` at v0.4.8), copied whole; `OwnerMerge` did not change, so
the current one stands for it."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.landing.checks import Checked
from lem.records.landing.merge import (
    Cleaned,
    MergeAccepted,
    Merged,
    MergeIntent,
    Refused,
)
from lem.records.landing.propose import MergeDispatch, OwnerMerge, Proposed, Standing
from lem.records.landing.record import Pull
from lem.records.landing.review import Filed, JevRead, Reviewed
from lem.records.landing.start import Based, Polished, Resolution, Started


class MergeReadOf043(Frozen, frozen=True, kw_only=True):
    """`MergeRead` as Lem 0.4.3 reads it."""

    tip: Sha
    base: Sha
    base_tree: Sha
    verdict: Literal["merge", "call"] | None = None
    base_call: Literal["safe", "another round"] | None = None
    why: str | None = None
    carried_from: Sha | None = None
    attempts: int = 1
    no_answer: bool = False
    by: str | None = None
    brief: TaskPath | None = None
    dispatch: int | None = None
    at: Moment


class LandingOf043(Frozen, frozen=True, kw_only=True):
    """`Landing` as Lem 0.4.3 reads it; it reads past the rest, as every record does."""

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
    reads: tuple[MergeReadOf043, ...] = ()
    dispatches: tuple[MergeDispatch, ...] = ()
    standing: Standing | None = None
    refused: Refused | None = None
    intent: MergeIntent | None = None
    accepted: MergeAccepted | None = None
    merged: Merged | None = None
    cleaned: Cleaned | None = None
    jev: tuple[JevRead, ...] = ()
    archived: tuple[Reviewed, ...] = ()


class ProposedOf048(Frozen, frozen=True, kw_only=True):
    """`Proposed` as Lem 0.4.8 reads it."""

    tip: Sha
    base: Sha
    contract: str | None = None
    green: bool
    reasons: tuple[str, ...] = ()
    careful: bool = False
    owner_careful: bool = False
    notes_path: TaskPath | None = None
    text: TaskPath | None = None
    text_waits: TaskPath | None = None
    merge_review: Literal["carried"] | None = None
    merge_review_why: str | None = None
    owner_merge: OwnerMerge | None = None
    who_acts: Literal["owner", "merger"]
    at: Moment


class StandingOf048(Frozen, frozen=True, kw_only=True):
    """`Standing` as Lem 0.4.8 reads it."""

    tip: Sha
    reasons_digest: str
    by_act: str
    at: Moment
