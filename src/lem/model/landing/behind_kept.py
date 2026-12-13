"""What GitHub's refusal of a merge for a head behind its base leaves (`landing.md` C, "In
`open`"): a rule of the base branch wants the head up to date with the base, and it is not.

No refusal is kept, since nothing waits for the owner: the open phase takes a new round onto the
new base while GitHub shows the pull request behind (`moved_base.behind`), and the release before
reads the kinds of `Refused` as a closed set. A refusal kept for the proposed tip goes, as
GitHub's newest answer replaces it. The owner's own word stands as his approval for the tip he
saw, with the reasons and criteria he saw, as his word refused for a moved base does
(`merge_standing.kept`): the new round's green run merges with no second approval (ladder
decision 6 of the task `moved-base-does-not-starve-a-task`, from the ruling of 2026-11-25, "the
approval stands through a moved base"). An approval of his that already stands keeps its moment.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import merge_approval, merge_standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.merge_asked import Asked
    from lem.records.base import Moment
    from lem.records.record import Record


def cleared(landing: Landing) -> Landing:
    """The landing with no intent, and with no refusal kept for the proposed tip."""
    proposed, old = landing.proposed, landing.refused
    same = old is not None and proposed is not None and old.tip == proposed.tip
    return replace(landing, intent=None, refused=None if same else old)


def behind(record: Record, asked: Asked, now: Moment) -> Landing:
    """The landing after GitHub refused the merge call of `asked` because the head is behind
    its base: cleared, and with the owner's own word, with the proof Lem checked, standing as
    his approval since `now`, with that proof."""
    landing = cleared(record.landing or Landing())
    proposed = landing.proposed
    word = merge_standing.word(asked) and asked.proof is not None
    held = merge_approval.stands(record).standing
    if proposed is None or not word or held is not None:
        return landing
    given = merge_approval.granted(
        proposed,
        (asked.via, asked.proof),
        now,
        review_seen=record.task.owner_review,
    )
    return replace(landing, standing=merge_approval.with_criteria(given, record.task))
