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

from lem.model.landing import merge_standing
from lem.records.landing.propose import Standing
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
    its base: cleared, and with the owner's own word standing as his approval since `now`."""
    landing = cleared(record.landing or Landing())
    proposed = landing.proposed
    word = merge_standing.word(asked)
    if proposed is None or not word or merge_standing.standing_of(record) is not None:
        return landing
    seen = merge_standing.digest_of(proposed.reasons, proposed.contract)
    stands = Standing(tip=proposed.tip, reasons_digest=seen, by_act=asked.via, at=now)
    return replace(landing, standing=stands)
