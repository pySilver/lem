"""Whether the merge agent may merge a request, and why not (`landing.md` C, "In `open`"; D, the
standing merge and the safe read): the one rule that the server's merge, the merge under its
lock, the owner's wait, the merge agent's brief and the front of the merge line ask
(`merge.py`, `front_authority.py`).

A module of its own, apart from the merge step and its evidence (`merge_evidence.py`, which
reads the checks' rule), so that a rule the checks read may ask who holds the front of the merge
line (`moved_base.strict`, through `front_authority.py`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    feature,
    kept_read,
    merge_asked,
    merge_careful,
    merge_gap,
    owner_repair,
)
from lem.model.landing.merge_approval_keys import not_green
from lem.model.landing.review import newest
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import Merger, World
    from lem.records.record import Record

NOT_GREEN = "the request is not green, so the owner merges it"
NO_CALL = "no review that answered made the careful call for this change"
REVIEWS = "the owner said he reviews this one before the merge"
WITHOUT = "the task ran without the owner, so he reviews it before the merge"
LAND_OWNER = 'branch.land is "owner" in .lem/settings.toml: the owner merges every task'
LAND_OWN = (
    'the owner\'s own settings make each merge his: branch.land is "owner" in his home or '
    "local file, not in .lem/settings.toml"
)
# The words of the settings that make every merge the owner's, at the index of whether only the
# developer's own files say so (`merge_careful.own_land`): the project's file, or his own.
LAND_SAID = (LAND_OWNER, LAND_OWN)
CALLS = "the merge agent's read of this tip and base calls the owner"
CALLED = "an earlier read of the merge agent of this tip called the owner"
RESOLVED = (
    "the merge was the owner's before a builder resolved its conflict with the base, and the "
    "request is careful"
)
MOVED = "the criteria changed since the pull request was proposed"
OWNER: Merger = "owner"
KNOWN_NONE = merge_careful.Known()


def authority(
    record: Record,
    world: World | None = None,
    *,
    verdict: bool = True,
    known: merge_careful.Known = KNOWN_NONE,
) -> str | None:
    """Why the merge agent may not merge, or None when it may (`main:land.merger_refusal`): a
    feature, a task that runs without him (`way.autonomous`), mark or not, the owner's word
    that he reviews this one (`Task.owner_review`), the reasons it is not green read again now
    (the round's from the proposal while a round runs, `not_green`), no careful call, the
    settings, an earlier read of the tip that called him (`kept_read.called`), which no later
    read of any base undoes, a careful request whose merge was his before a builder's
    resolution of a conflict moved its proposed tip (`kept_read.before_resolution`: his
    approval on record then, or a read of the tip before it that called him), the owner's
    repair at the merge call of the proposed tip, first of all while it has not ended, when
    nothing merges the tip, and after its builder committed nothing, when the merge of the tip
    is his whatever the settings say now (`owner_repair.py`), and, with
    `verdict`, the read that counts on origin's base now (`kept_read.counts`: the read that
    covers it, else the read kept there), one read for the tip and that base, which an open
    gap round on the tip holds (`merge_gap.held`). A careful request is no reason by itself.
    Without `verdict` it is what the merge agent's brief says before it reads. With no world,
    the owner list passes what it read of the settings (`known`): who lands, and whether a part
    names the task. Who lands is `branch.land` as the team's, the local and the developer's
    home file join, and its words say whose file it is (`merge_careful.own_land`). This is the
    one place that decides whether the merge agent may merge: the server's merge, the merge
    under its lock, the owner's wait and the merge agent's brief all ask it."""
    landing = record.landing or Landing()
    last = newest(landing)
    # the read that counts with no reason of the owner's, since each such reason comes first
    read = kept_read.counts(landing, world.base_tree if world else None, owners=False)
    current_land = world.rules.land if world else known.land
    found = (
        (owner_repair.running(landing) is not None, owner_repair.HELD),
        (known.feature or bool(world and world.feature is not None), feature.OWNER),
        (merge_careful.runs_without(record), WITHOUT),
        (record.task.owner_review is not None, REVIEWS),
        (landing.proposed is None or not_green(record, world), NOT_GREEN),
        (merge_asked.contract_moved(record), MOVED),
        (last is None or last.careful is None, NO_CALL),
        (
            bool(landing.proposed and landing.proposed.who_acts == OWNER)
            if current_land is None
            else current_land == OWNER,
            LAND_SAID[merge_careful.own_land(world, known)],
        ),
        (
            kept_read.called(landing, careful=merge_careful.without_word(record))
            is not None,
            CALLED,
        ),
        (kept_read.resolved_his(record), RESOLVED),
        (owner_repair.ended(landing) is not None, owner_repair.ENDED),
        (verdict and (read is None or read.verdict != "merge"), CALLS),
        (verdict and merge_gap.held(landing, read), merge_gap.HELD),
    )
    return next((pair[1] for pair in found if pair[0]), None)
