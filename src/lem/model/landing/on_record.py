"""The base and the tip of a landing as its record alone gives them, for `lem land next SLUG
--record`, which reads no git and calls no forge (`app/landing/next_record.py`).

- The basis is the newest base on record whose tree the record also keeps: the base and its tree
  of the last run of the checks (`Landing.checked`) or of a merge read (`Landing.reads`), whichever
  is newer. The due step and who takes it are read on it alone (`model/owner/due.py`), since a
  base with no tree gives a false actor: `mergeread.latest` with no tree takes a read of any tree.
- A newer base is a base commit that a record after the basis names with no tree: a start of the
  merge agent, a rebase, a run of the checks of Lem 0.4.31 or before, which kept no tree, or a
  wake of the session, which its caller gives (`acts.Wake`). The answer
  names it beside the basis and says that the step is as of the basis's base: a wake's step can
  be out of date (a gap wake on a new base, then the builder ends with no commit, and the merge
  becomes the owner's).
- The tip is the newest tip the record names, which a repair's new commit moves only once a step
  puts it on record.
"""

from typing import TYPE_CHECKING, Literal

from lem.records.base import Frozen, Moment, Sha
from lem.records.journal.landing import CheckEnd
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.record import Record

type Source = Literal["checks", "merge read", "merge agent", "rebase", "wake"]


class Known(Frozen, frozen=True, kw_only=True):
    """A base commit on record: the commit, its tree when the record keeps it, the record that
    names it, and when."""

    base: Sha
    tree: Sha | None = None
    source: Source
    at: Moment


def basis(landing: Landing) -> Known | None:
    """The newest base on record whose tree the record keeps: of the last run of the checks or
    of a merge read, whichever is newer; None when neither keeps one."""
    found: list[Known] = [
        Known(base=read.base, tree=read.base_tree, source="merge read", at=read.at)
        for read in landing.reads
    ]
    checked = landing.checked
    if checked is not None and checked.base_tree is not None:
        tree = checked.base_tree
        found.append(
            Known(base=checked.base, tree=tree, source="checks", at=checked.at)
        )
    return newest(found)


def named(landing: Landing) -> tuple[Known, ...]:
    """Each base commit the landing's record names with no tree: each start of the merge agent,
    the rebase on record, and the last run of the checks when it keeps no tree (a run of Lem
    0.4.31 or before)."""
    found = [
        Known(base=one.base, source="merge agent", at=one.at)
        for one in landing.dispatches
    ]
    based, checked = landing.based, landing.checked
    if based is not None:
        found.append(Known(base=based.base, source="rebase", at=based.at))
    if checked is not None and checked.base_tree is None:
        found.append(Known(base=checked.base, source="checks", at=checked.at))
    return tuple(found)


def newer(known: Known | None, others: Iterable[Known]) -> Known | None:
    """The base that the newest record after the basis `known` names, when it is another
    commit; None when no record after it names one, or the newest names the same."""
    if known is None:
        return newest(others)
    found = newest(one for one in others if one.at > known.at)
    return None if found is None or found.base == known.base else found


def newest(known: Iterable[Known]) -> Known | None:
    """The newest of `known`; the later one of two of the same moment."""
    ordered = sorted(known, key=lambda one: one.at)
    return ordered[-1] if ordered else None


def tip(record: Record) -> Sha | None:
    """The newest tip the record names: of the rebase, the polish pass, a run of the checks and
    its end, a review, or the proposal; None when it names none."""
    found: list[tuple[Moment, Sha]] = [
        (end.at, end.tip)
        for end in record.journal
        if isinstance(end, CheckEnd) and end.tip is not None
    ]
    found.extend(stepped(record.landing or Landing()))
    ordered = sorted(found, key=lambda pair: pair[0])
    return ordered[-1][1] if ordered else None


def stepped(landing: Landing) -> list[tuple[Moment, Sha]]:
    """The tip each step of the landing put on record, with its moment: the reviews, the
    rebase, the run of the checks, the proposal and the polish pass."""
    found = [(review.at, review.tip) for review in landing.reviews]
    steps = (landing.based, landing.checked, landing.proposed)
    done = [one for one in steps if one is not None]
    found.extend((one.at, one.tip) for one in done)
    polished = landing.polished
    if polished is not None:
        found.append((polished.at, polished.after or polished.before))
    return found
