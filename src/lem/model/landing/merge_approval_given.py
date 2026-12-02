"""The owner's approval of a merge on record (`Landing.standing`), whether or not it stands now:
given by his word, moved by each proposal that carried it, and not cleared
(`merge_approval.py` writes it). Whether it stands now is the one rule, `merge_approval.stands`.

The repair of a red run on a moved base (`merge_recheck.py`), the strict base of his round
(`moved_base.strict`), the hold of the repair limit, the merge's strict read of a moved base and
the base that the board reads for an open task, and the lines of the pull request that tell what
ran after his approval read this: none of them asks whether the approval stands. A module of its
own, with no import of the rule, so that the modules under the review's carry can read it.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.landing.propose import Standing
    from lem.records.landing.record import Landing


def given(landing: Landing) -> Standing | None:
    """His approval on record, whether or not it stands now."""
    return landing.standing
