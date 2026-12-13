"""The parts of the one rule that says if the owner's approval of a merge stands now
(`merge_approval.stands`): its answer, what holds the approval to the proposal on record, the
reasons of now, by their keys, against the ones he approved, and, for an approval of his answer
to the review's stop, the merge agent's reads of the proposed tip (`merge_read`).

The reasons are compared by key (`green_reason.py`), never by their words: each key of now must
be one he approved, as many times as he approved it. A key holds every fact its reason's words
hold beside their template (`ReasonKey.facts`), so a changed fact is a new key and a changed
template is not. One that went away does not end his approval; a new one holds it for as long
as it is there, and when it goes the approval stands again. Keys of the first form, which
hold no facts (Lem 0.4.10 to 0.4.12 write it), are not compared: such an approval is judged by
the digest of the words. The test is of the keys' form, not of a release.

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
from lem.model.decisions import marks
from lem.model.landing import (
    careful_words,
    green,
    green_reason,
    kept_read,
    merge_careful,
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
        "base-failure",
        "unreviewed",
        "must-fix",
        COVERAGE,
    )
)
CRITERIA = "the criteria changed since the owner approved the merge"
# Why his approval does not stand: his word that he reviews this one came after it.
REVIEWS = "the owner said after his approval that he reviews this one"
# His act that grants the approval whose standing waits for the merge agent's read: his answer
# "merge with the findings filed" to the review's stop (`stop_grant.py`).
STOP_ANSWER = "stop-answer"
# Why an approval of his stop answer does not stand: the merge agent has not read the proposed
# tip yet, or its read of that tip calls him.
UNREAD = "the merge agent has not read this change since the owner's answer to the review's stop"
CALLED = "the merge agent's read of this change calls the owner"
# Why an approval with no keys, or keys of the first form, does not stand by the digest of the
# reasons' words.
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


def heard(record: Record) -> str | None:
    """Why his approval on record does not stand for his word that he reviews this one
    (`Task.owner_review`): the task's mark now is not the one the approval saw when he gave it
    (`Standing.review_seen`). A fact, not two clocks: an approval and a word in the same second
    are told apart. A word after his approval holds it, his approval after his word stands, and
    the same word logged again after that approval holds it again; an approval that a Lem before
    0.4.15 wrote saw no mark, so a mark holds it.

    An approval that his stop answer granted keeps the number of his "who merges the task"
    decisions it saw (`Standing.review_count`), Lem's own mark of a task that runs without him
    among them: one more on record holds it, also when it was logged in the second of that
    mark, whose moment is the same."""
    approval = (record.landing or Landing()).standing
    if approval is None:
        return None
    if approval.review_count is not None:
        more = marks.reviews(record.task) > approval.review_count
        return REVIEWS if more else None
    if record.task.owner_review == approval.review_seen:
        return None
    return REVIEWS


def merge_read(record: Record) -> str | None:
    """Why an approval that his answer to the review's stop granted (`Standing.by_act` is
    `stop-answer`) does not stand for the merge agent's reads on record: no settled read of the
    proposed tip yet (`mergeread.latest`, of any base), the newest one does not say merge, or an
    earlier read of that tip called him (`kept_read.called`). His answer saw the reasons the
    stop listed, never the change as the merge agent reads it, so a call holds his approval and
    asks him, as for any request that is not green. It reads no world, only the reads on
    record, as `heard` does. An approval of any other act: None."""
    landing = record.landing or Landing()
    approval = landing.standing
    if approval is None or approval.by_act != STOP_ANSWER:
        return None
    newest = mergeread.latest(landing)
    if newest is None:
        return UNREAD
    careful = merge_careful.without_word(record)
    earlier = kept_read.called(landing, careful=careful)
    return CALLED if newest.verdict != "merge" or earlier is not None else None


def against(record: Record, world: World | None) -> str | None:
    """Why the criteria or the reasons of now are not the ones he approved: the criteria's
    mark of now against the proposal's, which each carry of the approval kept the same, and
    the first key of now that he did not approve. An approval or a proposal with no keys, or
    with keys of the first form, with no facts (`merge_texts.current`), is judged by the digest
    of the reasons' words, as the releases that wrote them judged it."""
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
    or one more time than he approved it. The coverage, which only a look can read, comes from
    the proposal for a reader with no look (`stood_in`)."""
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


def not_green(record: Record, world: World | None) -> bool:
    """Whether a reason the request is not green holds now, for the merge agent's authority
    (`merge.authority`): read again now (`merge_texts.reasons_now`), but while a round runs,
    whose evidence is whole only at its proposal, the round's reasons come from the proposal
    (`now`), as they do for the owner's approval, so that the merge agent's clearance does not
    end when the round's run clears the checks."""
    landing = record.landing or Landing()
    if landing.phase == "preparing":
        return bool(now(record, world))
    return bool(merge_texts.reasons_now(record, world))
