"""Why a request is careful at `propose` (`main:land.careful`, `settings_edit`,
`local_settings_edit`): the reasons of `careful.reasons`, with the change's edits of Lem's own
settings read from the facts `propose` gathered.

One function says why a request is careful for the review's floor, the proposal and who merges,
so that they cannot read the review's call apart: a full read of 2026-12-01 found that `propose`
read only the newest review, and lost the round's careful call after a read of a conflict's
resolution that said not careful.
"""

from typing import TYPE_CHECKING

from lem.model.landing import careful

if TYPE_CHECKING:
    from lem.model.landing.feature_seen import Feature
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

# Only the presence of the local settings matters.
PRESENT = ""


def seen(facts: Facts) -> careful.Edits:
    """The change's edits of Lem's own settings, as the facts of `propose` hold them."""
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
    return careful.settings_reasons(seen(facts))


def why(
    record: Record, facts: Facts, feature: Feature | None = None
) -> tuple[str, ...]:
    """Each reason the request is careful; none when it is not: the owner's word, the shape's
    topics, the plan's call, an edit of Lem's settings, the review's call and each careful
    part of a feature."""
    return careful.reasons(record, seen(facts), feature)
