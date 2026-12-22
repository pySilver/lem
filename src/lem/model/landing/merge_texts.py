"""The reasons a proposal is not green, read again now in the words on record (`green.reasons`),
and the digest of those words and the criteria he saw, which his approval of a merge keeps
(`Standing.reasons_digest`). A person reads them with the experts counted (`green_shown.now`).

Who merges reads the words of now (`merge.authority`). An approval that holds no keys of the
reasons he saw (one granted by Lem 0.4.9 or before, or on a proposal of those), or keys of the
first form, with no facts (Lem 0.4.10 to 0.4.12), is judged by the digest, as those releases
judged it (`merge_approval.stands`); and every approval still writes the digest, for a reader
of the release before.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.criteria import contract
from lem.model.landing import careful_words, green, green_reason
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import Proposed, ReasonKey, Standing
    from lem.records.record import Record


def digest_of(reasons: tuple[str, ...], approved: str | None) -> str:
    """One digest of the reasons and criteria the owner saw."""
    return files.digest(msgspec.json.encode((reasons, approved)))


def reasons_now(record: Record, world: World | None = None) -> tuple[str, ...]:
    """The reasons the proposal is not green, read again now (`green.reasons`). The careful
    line of the fast track comes from the owner's word if he gave it, else from the proposal:
    only `propose` reads the settings the change edits."""
    proposed = record.landing.proposed if record.landing else None
    seen = proposed.reasons if proposed else ()
    # The template has one opening parenthesis, so split limits and direction agree.
    head = green.FAST.split("(", 1)[0]  # pragma: no mutate
    fast = green_reason.texts(green.fast(record, careful_words.owner_says(record)))
    if not fast:
        fast = tuple(reason for reason in seen if reason.startswith(head))
    # None and an empty tuple both supply no new careful reason.
    return fast + green.reasons(record, (), world)  # pragma: no mutate


def holds(record: Record, world: World | None = None) -> bool:
    """Whether an approval with no keys of the reasons, or keys of the first form, stands by
    the digest, as Lem 0.4.9 judged it: the reasons it is not green, read again now, and the
    criteria of now, are the ones he saw; while a round runs with no run of its checks on
    record, the proposal's reasons stand in for the reasons of now."""
    landing = record.landing or Landing()
    approval, proposed = landing.standing, landing.proposed
    if approval is None or proposed is None:
        return False
    running = landing.phase == "preparing" and landing.checked is None
    reasons = proposed.reasons if running else reasons_now(record, world)
    return digest_of(reasons, contract.mark(record.task)) == approval.reasons_digest


def seen(approval: Standing, made: Proposed) -> bool:
    """Whether the reasons and criteria of the proposal `made` are the ones he saw, by the
    digest of their words: how a carry judges an approval with no keys or keys of the first
    form."""
    return approval.reasons_digest == digest_of(made.reasons, made.contract)


def current(keys: tuple[ReasonKey, ...] | None) -> bool:
    """Whether `keys` are of the form the rule of keys compares, each with the facts of its
    words; else the approval is judged by the digest here. None (Lem 0.4.9 and before) and a
    key with no facts (the first form of the keys, which Lem 0.4.10 to 0.4.12 write) are not
    of that form: the test is of the keys' form, not of a release."""
    return keys is not None and all(key.facts is not None for key in keys)
