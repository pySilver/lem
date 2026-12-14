"""`lem land file`: each defect a review saw outside the change, and each should of the change
it called over the bar, gets its place (`land.cmd_file` on `main`).

In a clean worktree only: each finding whose item left the tip that `--fixed` or `--seen`
names is recorded as seen first, with no file and no question to Jev
(`app/landing/filing_fixed.py`); the places are decided (`model.landing.filing`), Jev is asked
whether a defect about to get a file of its own is one an item holds already, of the tip or of
another open task's branch (`app/landing/backlog_elsewhere.py`), and nothing is written when it
names one. Jev is then asked once about the defect of each item planned with `worth: no`: one it
reads over the bar is written `worth: later` (`model/landing/filing_jev.py`), so that no commit
after the review changes its worth, and every other one is not written and is a line under "Seen,
not filed" with Jev's word. Then each item is written and committed
(`app/landing/filing_commits.py`), and the record names each place and the items in
`items_after`. The checks and review cover
the new tip only while Git proves that its later commits add those items alone. A run cut off
after a commit finds each item again by its defect.
"""

import dataclasses
from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import (
    backlog,
    backlog_elsewhere,
    changes,
    filing_commits,
    judge_same,
    propose_items,
    propose_jev,
    propose_seen,
)
from lem.app.landing.filing_fixed import marked
from lem.kernel.errors import Refusal
from lem.model.landing import filing, filing_flags, filing_jev
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.model.landing.filing_place import Shelf
    from lem.records.landing.review import Filed
    from lem.records.record import Record


def clean_or_refused(context: frame.Context) -> None:
    """Refuse a worktree with a change nobody committed."""
    if context.world.clean:
        return
    slug = context.record.task.slug
    raise Refusal(
        "dirty",
        f"the worktree of {slug} has a change nobody committed",
        f"a builder commits it or removes it, then lem land file {slug} runs again",
    )


def filed(
    record: Record, *, places: tuple[Filed, ...], written: tuple[str, ...]
) -> Record:
    """The record with each place and the new item paths, with the checked tip intact."""
    landing = record.landing or Landing()
    named = {place.finding for place in places}
    kept = tuple(one for one in landing.filed if one.finding not in named)
    checked = landing.checked
    if written and checked is not None:
        after = (*checked.items_after, *written)
        checked = replace(checked, items_after=after)
    return changes.landing(record, filed=(*kept, *places), checked=checked)


def shelf_of(context: frame.Context) -> Shelf:
    """The backlog folder at the tip, the items other open tasks' branches add, and the
    items the own branch adds."""
    git = context.ports.git
    found = backlog.shelf(git, context.worktree, context.world.tip or "")
    slug = context.record.task.slug
    others = backlog_elsewhere.others(git, context.workspace, slug)
    return replace(found, elsewhere=others, own=own_of(context))


def own_of(context: frame.Context) -> frozenset[str]:
    """The path of each item the own branch adds to the backlog folder against its merge
    base with origin's base, by the rule of a proposal's (`propose_items.added`): an item
    another task landed on the base is none of them once the branch took the base."""
    git, commits = context.ports.git, propose_seen.span(context)
    changed = git.diff_stat(context.worktree, *commits).paths
    found = propose_items.added(git, context.worktree, commits, changed)
    return frozenset(one.path for one in found)


def act(context: frame.Context, *, flags: filing_flags.Flags) -> tuple[Filed, ...]:
    """Record each finding `--fixed` and `--seen` name, give each waiting defect its place,
    write and commit its items, and record them."""
    clean_or_refused(context)
    shelf = shelf_of(context)
    placed = decided(context, shelf, flags)
    record = judge_same.checked(context, placed.asks, shelf)
    context, placed = weighed(dataclasses.replace(context, record=record), placed)
    done = filing_commits.committed(context, placed.writes)
    context.write(context.record, partial(filed, places=placed.filed, written=done))
    return placed.filed


def decided(
    context: frame.Context, shelf: Shelf, flags: filing_flags.Flags
) -> filing.Placed:
    """The places of the findings `--fixed` and `--seen` record, which `decide` reads as
    given, then the place of each waiting defect; or the first refusal, raised."""
    marks = marked(context, shelf, flags)
    record = filed(context.record, places=marks, written=())
    placed = filing.decide(record, context.world, shelf, flags)
    if isinstance(placed, Refusal):
        raise placed
    return replace(placed, filed=(*marks, *placed.filed))


def weighed(
    context: frame.Context, placed: filing.Placed
) -> tuple[frame.Context, filing.Placed]:
    """Jev's read of the defect of each item planned with `worth: no`, kept in the record,
    and the places with each item Jev reads over the bar raised to `worth: later` and every
    other one dropped to its seen line with Jev's word."""
    findings = filing_jev.under(placed)
    context, reads = propose_jev.asked_once(context, findings)
    return context, filing_jev.raised(placed, findings, reads)
