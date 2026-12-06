"""The items the branch adds with `worth: no`, as the tip has them, which Jev reads: `propose`
takes them as `facts.under` (`propose_seen.py`), and the review's read asks Jev about each before
the review reads the tip (`asked`; `docs/plans/2026-12-06-jev-worth-before-the-last-review.md`,
task 2, criterion 4).

`lem land read` asks before it publishes the brief, with the reads, the cache and the send rule
of `propose` (`app/landing/propose_jev.py`). An item a builder or the polish pass filed, which
Jev reads as over the bar, stops the read once, and again while it gives no reason
(`model/landing/jev_stops.py`): its change of `worth` is then a commit the review reads, and no
commit for it comes after the last review. `propose` finds each read under the item's key and
does not ask again.
"""

from typing import TYPE_CHECKING

from lem.app.landing import backlog, propose_items, propose_jev
from lem.model.landing.propose_jev import item_asked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.items import BacklogItem
    from lem.ports.git import Git


def under_of(
    git: Git, where: Path, tip: str, added: propose_items.Heads
) -> tuple[BacklogItem, ...]:
    """Each of the items the branch adds that says `worth: no`, as the tip has it."""
    found = (
        backlog.read_at(git, where, tip, filing.path)
        for filing in added
        if filing.worth == "no"
    )
    return tuple(filter(None, found))


def under(context: Context, commits: propose_items.Span) -> tuple[BacklogItem, ...]:
    """Each item the branch adds between the two commits with `worth: no`."""
    git, where = context.ports.git, context.worktree
    changed = git.diff_stat(where, *commits).paths
    added = propose_items.added(git, where, commits, changed)
    return under_of(git, where, commits[1], added)


def asked(context: Context, commits: propose_items.Span) -> Context:
    """The context with Jev's read of each item kept, or the read's refusal."""
    findings = tuple(map(item_asked, under(context, commits)))
    return propose_jev.before_review(context, findings)
