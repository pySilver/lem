"""The reasons a proposal is not green, read again now, as the words the owner reads
(`green.reasons`), and the digest of those words and the criteria he saw, which his approval of
a merge keeps (`Standing.reasons_digest`).

Who merges reads the words of now (`merge.authority`). An approval that holds no keys of the
reasons he saw (one granted by Lem 0.4.9 or before, or on a proposal of those) is judged by the
digest, as those releases judged it (`merge_approval.stands`); and every approval still writes
the digest, for a reader of the release before.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.landing import careful_words, green, green_reason

if TYPE_CHECKING:
    from lem.model.landing.world import World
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
