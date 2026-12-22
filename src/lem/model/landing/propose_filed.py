"""The refusals of `propose` for a review's finding that lost its item (`main:land.to_file`,
`settled_by_open`, `cmd_propose`): an item it was filed as, or an open item that holds it, that
a later commit removed, unless `lem land file --fixed` or `--seen` recorded its finding as fixed
in this change or set aside by the owner (`model/landing/filing_marks.py`), which makes its
place `seen`; and an over-bar finding whose open item now says `worth: no`, of the tip
or of another open task's branch, which gets an item of its own. None is lost, and none is
raised again."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing.elsewhere import filed_key, key_of
from lem.model.landing.filing_flags import NOT_BACK
from lem.model.landing.holders import Holders
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.propose_facts import Facts
    from lem.records.landing.review import Filed
    from lem.records.record import Record

HELD = frozenset(("item", "same"))


def lost(record: Record, facts: Facts) -> list[Filed]:
    """The places of findings whose item is not there (`kept`): an item of the tip not in
    the tip; an item of the task that held it (`task`) neither added by that task's branch
    nor come onto the base; never another task's item, or the own branch's, at the same
    path."""
    filed = record.landing.filed if record.landing else ()
    return [
        found
        for found in filed
        if found.disposition in HELD and found.path and not kept(found, facts)
    ]


def kept(found: Filed, facts: Facts) -> bool:
    """Whether the item of `found` is there. An item of the own tip: in the tip. An item
    another task's branch adds: still added by that task's branch, or come onto the base,
    where it landed, so the tip holds it from the merge base; a file the own branch adds at
    that path keeps it never (`Holders.now`)."""
    return Holders.proposed(facts).holds(filed_key(found))


def gone(record: Record, facts: Facts) -> Refusal | None:
    """An item a review's finding was filed as, or the open item that held it, removed
    after it was filed: its fix names the three ways on, the item back, the commit that fixed
    its defect (`--fixed`), or the owner's reason that it is under the bar (`--seen`)."""
    missing = lost(record, facts)
    if not missing:
        return None
    others = len(missing) - 1
    more = f", and {others} more" if others else ""
    first, slug = missing[0], record.task.slug
    return Refusal(
        "item-gone",
        f"the item {first.path} of the finding {first.finding} was removed after it was "
        f"filed{more}",
        f"a builder puts it back with lem land file {slug} --again {NOT_BACK}; when the change "
        f"fixed its defect, lem land file {slug} --fixed {first.finding}=COMMIT names the commit "
        f"that fixed it; when the owner says it is under the bar, lem land file {slug} "
        f"--seen {first.finding} --why REASON records his reason; then this step runs again",
    )


def held_over(record: Record) -> tuple[Filed, ...]:
    """The places of findings a review called over the bar that an open item holds."""
    landing = record.landing or Landing()
    over = {
        one.id
        for review in landing.reviews
        for one in review.findings
        if one.against == "over"
    }
    held = (found for found in landing.filed if found.disposition == "same")
    return tuple(found for found in held if found.finding in over)


def said_no(record: Record, facts: Facts) -> list[Filed]:
    """The places of over-bar findings held by an open item that says `worth: no`: an item
    of the tip as the tip says it, an item another open task's branch adds as that branch's
    tip says it, and one that task landed as the tip says it (`Holders.now`). Each is keyed
    by its task and path, so an item of one never answers for an item of the other at the
    same path."""
    refused = said_no_keys(facts)
    now = Holders.proposed(facts).now
    return [one for one in held_over(record) if now(filed_key(one)) in refused]


def said_no_keys(facts: Facts) -> set[str]:
    """The key of each item that says `worth: no`, of the tip and of other open tasks'
    branches."""
    heads = (*facts.heads, *facts.heads_elsewhere)
    return {key_of(head.task, head.path) for head in heads if head.worth == "no"}


def refuted(record: Record, facts: Facts) -> Refusal | None:
    """An over-bar finding held by an open item that says `worth: no`, at the tip or at the
    tip of the branch that adds it: it gets an item of its own, `worth: later`, that names
    the old one, which stays."""
    found = said_no(record, facts)
    if not found:
        return None
    first, slug = found[0], record.task.slug
    on_branch = filed_key(first) in facts.elsewhere
    branch = f" of the branch of task {first.task}" if on_branch else ""
    return Refusal(
        "item-refuted",
        f"the finding {first.finding} is over the bar, and the open item {first.path} that "
        f"holds it says `worth: no` at the tip{branch}",
        f"lem land file {slug} --again files it as an item of its own, `worth: later`, "
        "that names the old one; then this step runs again",
    )
