"""The parts of the one rule that says if the owner's approval of a merge stands now
(`merge_approval.stands`): its answer, what holds the approval to the proposal on record, and
the reasons of now, by their keys, against the ones he approved.

The reasons are compared by key (`green_reason.py`), never by their words: each key of now must
be one he approved. One that went away does not end his approval; a new one holds it for as long
as it is there, and when it goes the approval stands again. A key the record cannot prove
(`ReasonKey.unproven`) counts as new, so the merge is his.

Which keys are of now depends on the reader:

- with a look at the repository (the merge's own step, `lem land next`): every reason read now;
- with none (the board, the line, the owner's rows, the wakes): the coverage of the review, which
  only such a look can tell, from the proposal; every other reason read now from the record;
- while a round runs (`preparing`), whose evidence is whole only at its proposal: the round's
  reasons (the checks and the review) from the proposal, and a red or refused run of the round
  as a reason of now; the task's own reasons (the criteria, the decisions) read now.

The careful line of the fast track comes from the owner's word when he gave it, else from the
proposal: only `propose` reads the settings the change edits.
"""

from typing import TYPE_CHECKING

from lem.model.criteria import contract
from lem.model.landing import careful_words, green, merge_texts
from lem.records.base import Frozen
from lem.records.landing.propose import ReasonKey, Standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

type Keys = tuple[ReasonKey, ...]

FAST = "fast"
COVERAGE = "uncovered"
NOT_PASSED = ReasonKey(kind="not-passed")
# The reasons that a round's evidence gives: its checks and its review.
ROUND = frozenset(
    (
        "not-passed",
        "own-checks",
        "lowered",
        "untested",
        "unreviewed",
        "must-fix",
        COVERAGE,
    )
)
# The outcomes of a round's run that are a reason of now while the round runs.
FAILED = frozenset(("red", "refused"))
CRITERIA = "the criteria changed since the owner approved the merge"
# Why an approval with no keys does not stand by the digest of the reasons' words.
WORDS = "the reasons it is not green or the criteria changed since the owner approved the merge"


class Answer(Frozen, frozen=True, kw_only=True):
    """Whether his approval stands: the approval on record (`approval`: given, carried, not
    cleared), and why it does not stand now; no why when it stands."""

    approval: Standing | None = None
    why: str | None = None

    @property
    def standing(self) -> Standing | None:
        """The approval on record when it stands now; else None."""
        return self.approval if self.why is None else None


def held(landing: Landing) -> str | None:
    """Why no approval of his holds to the proposal on record: none was given, no proposal,
    one for another tip that no proposal judged, or a refusal of the proposed tip on record
    that is not Lem's own for a moved base (GitHub's, or the merge's own check)."""
    approval, proposed, refused = landing.standing, landing.proposed, landing.refused
    if approval is None:
        return "no approval of the owner's is on record"
    if proposed is None:
        return "no proposal is on record"
    if approval.tip != proposed.tip and proposed.owner_merge is None:
        return "the change is not the one the owner approved"
    if refused is None or refused.tip != proposed.tip:
        return None
    # his approval stands through Lem's own refusal for a moved base
    base = (refused.source, refused.kind) == ("lem", "base")
    return None if base else f"the merge of {refused.tip} was refused: {refused.line}"


def against(record: Record, world: World | None) -> str | None:
    """Why the criteria or the reasons of now are not the ones he approved: the criteria's
    mark of now against the proposal's, which each carry of the approval kept the same, and
    the first key of now that he did not approve or that the record cannot prove. An approval
    or a proposal with no keys (granted by Lem 0.4.9 or before, or on a proposal of those)
    is judged by the digest of the reasons' words, as those releases judged it."""
    landing = record.landing or Landing()
    approval, proposed = landing.standing, landing.proposed
    approved = approval.reason_keys if approval else None
    seen = proposed.reason_keys if proposed else None
    if proposed is None or seen is None or approved is None:
        return None if merge_texts.holds(record, world) else WORDS
    if contract.mark(record.task) != proposed.contract:
        return CRITERIA
    return new(approved, now(record, world))


def new(approved: Keys, found: Keys) -> str | None:
    """Why a key of now ends the approval for as long as it is there: one he did not approve,
    or one the record cannot prove."""
    left = [one for one in found if one.unproven or one not in approved]
    if not left:
        return None
    key = left[0]
    named = key.kind
    if key.subject:
        named = f"{named}: {key.subject}"
    if key.unproven:
        return (
            f"the record cannot prove that a reason it is not green ({named}) is one the "
            "owner approved"
        )
    return f"a reason it is not green is new since the owner's approval ({named})"


def now(record: Record, world: World | None) -> Keys:
    """The keys of the reasons it is not green now, for a reader with the look `world` or
    none: each read now, but those the proposal stands in for (`taken`, `stood_in`)."""
    landing = record.landing or Landing()
    careful = careful_words.owner_says(record)
    found = tuple(one.key for one in green.found(record, careful, world))
    kinds = taken(landing, world, found)
    read = tuple(key for key in found if key.kind not in kinds)
    return read + stood_in(landing, kinds)


def taken(landing: Landing, world: World | None, found: Keys) -> frozenset[str]:
    """The kinds whose keys the proposal stands in for: the careful line of the fast track
    with no word of the owner's, the coverage with no look, and the round's own while it
    runs."""
    kinds: set[str] = set()
    if all(key.kind != FAST for key in found):
        kinds.add(FAST)
    if world is None:
        kinds.add(COVERAGE)
    if landing.phase == "preparing":
        kinds |= ROUND
    return frozenset(kinds)


def stood_in(landing: Landing, kinds: frozenset[str]) -> Keys:
    """The proposal's keys of `kinds`, and while a round runs, a red or refused run of its
    checks as a reason of now."""
    proposed, checked = landing.proposed, landing.checked
    seen = (proposed.reason_keys or ()) if proposed else ()
    taken_keys = tuple(key for key in seen if key.kind in kinds)
    running = landing.phase == "preparing" and checked is not None
    if running and checked.outcome in FAILED:
        return (*taken_keys, NOT_PASSED)
    return taken_keys
