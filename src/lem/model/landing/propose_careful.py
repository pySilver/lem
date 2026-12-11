"""Why a request is careful, and whether its plan called for a plan talk
(`main:land.careful`, `settings_edit`, `local_settings_edit`, `talk_due`).

The shape's topics, the plan's own call and the newest review's call are judgments against the
project's topics; an edit of Lem's own settings, or a commit of one machine's, is the one rule
matched here by itself: the file says for every later task what is careful, what the checks
run, who merges and where a task lands (audit A1 and N5 of 2026-11-17 on `main`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import careful, careful_words
from lem.model.landing.feature_said import careful_parts
from lem.model.landing.green_words import reason
from lem.model.landing.review import newest
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.feature_seen import Feature
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

# Only the presence of the local settings matters.
PRESENT = ""


def edited(facts: Facts) -> careful.Edits:
    """The change's edits of Lem's own settings, as the proposal's facts show them."""
    found = facts.settings
    team = careful.Seen(
        touched=careful.SETTINGS_FILE in facts.changed,
        base=found.before,
        tip=found.after,
    )
    was, now = found.local
    local = careful.Seen(
        touched=careful.LOCAL_SETTINGS_FILE in facts.changed,
        base=PRESENT if was or not now else None,
        tip=PRESENT if now or not was else None,
    )
    return careful.Edits(settings=team, local=local)


def edits(facts: Facts) -> tuple[str, ...]:
    """The reasons of the change's edits of Lem's own settings."""
    return careful.settings_reasons(edited(facts))


def why(
    record: Record, facts: Facts, feature: Feature | None = None
) -> tuple[str, ...]:
    """Each reason the request is careful; none when it is not (`recorded`, with the edits
    of the proposal's facts)."""
    return recorded(record, edited(facts), feature)


def recorded(
    record: Record, found: careful.Edits, feature: Feature | None = None
) -> tuple[str, ...]:
    """Each reason the request is careful, from the record, the change's edits of Lem's
    settings `found` and the feature; none when it is not: the owner's word, the shape's
    topics, the plan's call, an edit of Lem's settings, the newest review's call, and each
    careful part of a feature. The proposal (`why`) and the list of reasons at the review's
    stop, whose round's write reads the edits itself (`stop_list.made`), both call it."""
    task = record.task
    topics = task.shape.careful if task.shape else ()
    plan = ("the plan says so",) if task.plan and task.plan.careful else ()
    return (
        careful_words.owner_says(record)
        + topics
        + plan
        + careful.settings_reasons(found)
        + review_call(record)
        + careful_parts(feature)
    )


def review_call(record: Record) -> tuple[str, ...]:
    """The review's careful call, with its reason, when the standing reviews say yes
    (`careful_words.called`, as the review's floor and who merges read it). The words are the
    newest answered review's when it said yes, as a proposal of the release before wrote them,
    since the fast track's standing approval keeps a digest of them; else the round's, which a
    read of a resolution that says no does not take back (a full read of 2026-12-01)."""
    landing = record.landing or Landing()
    last = newest(landing)
    said = last if last is not None and last.careful else careful_words.called(landing)
    if said is None:
        return ()
    words = reason(said.careful_why or "no reason given")
    return (f"the review says so: {words}",)
