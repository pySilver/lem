"""The parts of the one rule that says if the owner's approval of a merge stands now
(`merge_approval.stands`): its answer, what holds the approval to the proposal on record, and
the reasons of now, by their keys, against the ones he approved.

The reasons are compared by key (`green_reason.py`), never by their words: each key of now must
be one he approved, as many times as he approved it. A key holds every fact its reason's words
hold beside their template (`ReasonKey.facts`), so a changed fact is a new key and a changed
template is not. One that went away does not end his approval; a new one holds it for as long
as it is there, and when it goes the approval stands again. Keys of the first form, which
hold no facts (Lem 0.4.10 and 0.4.11 write it), are not compared: such an approval is judged by
the digest of the words. The test is of the keys' form, not of a release.

A merge read of the proposed tip that came after his approval, that no rebase carried, and that
calls him where the read he saw said merge holds the approval too: the merge agent saw
something in the change after his word. The read he saw when he approved does not.

Which keys are of now depends on the reader:

- with a look at the repository (the merge's own step, `lem land next`): every reason read now;
- with none (the board, the line, the owner's rows, the wakes): the coverage of the review, which
  only such a look can tell, from the proposal; every other reason read now from the record;
- while a round runs (`preparing`), whose evidence is whole only at its proposal: the round's
  reasons (the checks and the review) from the proposal, and a red or refused run of the round
  as a reason of now; the task's own reasons (the criteria, the decisions) read now.

"""

from collections import Counter
from typing import TYPE_CHECKING

from lem.model.criteria import contract
from lem.model.landing import (
    careful_words,
    green,
    green_reason,
    merge_recheck,
    merge_texts,
    mergeread,
)
from lem.records.base import Frozen
from lem.records.landing.propose import ReasonKey, Standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

type Keys = tuple[ReasonKey, ...]

COVERAGE = "uncovered"
NOT_PASSED = green_reason.made("not-passed", None).key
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
    one for another tip that no proposal judged, a refusal of the proposed tip on record that
    is not Lem's own for a moved base (GitHub's, or the merge's own check), or a fresh merge
    read after his approval that calls him (`called`)."""
    approval, proposed, refused = landing.standing, landing.proposed, landing.refused
    if approval is None:
        return "no approval of the owner's is on record"
    if proposed is None:
        return "no proposal is on record"
    if approval.tip != proposed.tip and proposed.owner_merge is None:
        return "the change is not the one the owner approved"
    if refused is not None and refused.tip == proposed.tip:
        # his approval stands through Lem's own refusal for a moved base
        base = (refused.source, refused.kind) == ("lem", "base")
        return (
            None if base else f"the merge of {refused.tip} was refused: {refused.line}"
        )
    return called(landing, approval)


def called(landing: Landing, approval: Standing) -> str | None:
    """Why a merge read of the proposed tip holds his approval: it came after his approval, no
    rebase carried it, it calls him, and the newest read he saw before his word said merge.
    A call like the one he approved against holds nothing, nor one with no read before his
    word (the safe read of a moved base calls him for a change he merges)."""
    fresh = mergeread.latest(landing)
    if fresh is None or fresh.verdict != "call" or fresh.carried_from is not None:
        return None
    before = approval.at
    seen = [read.verdict for read in landing.reads if read.at <= before]
    if fresh.at <= before or seen[-1:] != ["merge"]:
        return None
    why = fresh.why or "no why given"
    return f"a merge read after the owner's approval calls him: {why}"


def against(record: Record, world: World | None) -> str | None:
    """Why the criteria or the reasons of now are not the ones he approved: the criteria's
    mark of now against the proposal's, which each carry of the approval kept the same, and
    the first key of now that he did not approve or that the record cannot prove. An approval
    or a proposal with no keys, or with keys of the first form, with no facts
    (`merge_texts.current`), is judged by the digest of the reasons' words, as the releases
    that wrote them judged it."""
    landing = record.landing or Landing()
    approval, proposed = landing.standing, landing.proposed
    approved = approval.reason_keys if approval else None
    seen = proposed.reason_keys if proposed else None
    if (
        proposed is None
        or not merge_texts.current(seen)
        or not merge_texts.current(approved)
    ):
        return None if merge_texts.holds(record, world) else WORDS
    if contract.mark(record.task) != proposed.contract:
        return CRITERIA
    return new(approved or (), now(record, world))


def new(approved: Keys, found: Keys) -> str | None:
    """Why a key of now holds the approval for as long as it is there: one he did not approve,
    or one more time than he approved it. No key of now is unproven (`ReasonKey.unproven`):
    the one kind that can be, the coverage read with no look, comes from the proposal, which
    a look made."""
    over = Counter(found) - Counter(approved)
    left = [one for one in found if over[one] > 0]
    if not left:
        return None
    key = left[0]
    named = key.kind
    if key.subject:
        named = f"{named}: {key.subject}"
    return f"a reason it is not green is not one the owner approved ({named})"


def now(record: Record, world: World | None) -> Keys:
    """The keys of the reasons it is not green now, for a reader with the look `world` or
    none: each read now, but the kinds the proposal stands in for (`stood_in`)."""
    landing = record.landing or Landing()
    careful = careful_words.owner_says(record)
    found = tuple(one.key for one in green.found(record, careful, world))
    kinds, stood = stood_in(landing, world)
    return tuple(key for key in found if key.kind not in kinds) + stood


def stood_in(landing: Landing, world: World | None) -> tuple[frozenset[str], Keys]:
    """The kinds whose keys the proposal stands in for (the coverage with no look, and the
    round's own while it runs), the proposal's keys of them, and while a round runs, a red or
    refused run of its checks as a reason of now."""
    running = landing.phase == "preparing"
    kinds = set(ROUND) if running else set()
    if world is None:
        kinds.add(COVERAGE)
    seen = landing.proposed.reason_keys if landing.proposed else None
    stood = tuple(key for key in seen or () if key.kind in kinds)
    checked = landing.checked
    if (
        running
        and checked is not None
        and checked.outcome in merge_recheck.FAILED
        and NOT_PASSED not in stood
    ):
        stood = (*stood, NOT_PASSED)
    return frozenset(kinds), stood
