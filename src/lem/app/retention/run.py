"""One run of retention over a state folder, for `lem prune` and the board server's hourly duty:
the store's parts (`store/retention/run.py`), with the whole wipe of each old ended task that no
live step needs (`store/retention/wipe.py`, `live_steps.py`; task 2 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`) and the cut of each young ended
task to its permitted files (task 2 of
`docs/plans/2026-12-13-landed-task-keeps-only-what-a-step-reads.md`), before the removal of the
old folders.

The run reads each task's record once (`run.found_of`), and the wipe and the cut take that one
read; each reads a task's record again only under its lock, to find it at the same revision
before any file goes, and the wipe reads every record again under the workspace lock for its
last check of a live step. Before any folder is cut or deleted, it gathers the proof that the
kept documents of every task of that read name (`named.py`), since an answer may cite another
task's files. The cut takes the young tasks that ended, whose cleanup ran and that are quiet for
an hour (`chosen.py`), and cuts each under its lock (`cut.py`). A dry run says what would go,
with no file changed.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.retention import chosen, cut, live_steps, named
from lem.store.retention import run, wipe

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.store.retention.answer import Cut, Pruned
    from lem.store.retention.files import Removal

# How long a task's folder is quiet before its cut: no journal entry, no session start or act
# and no file written in it. A guess (the plan's decision "One hour of quiet", 2026-12-13): the
# prune's own period, so a cut comes one to two hours after the last activity, and a session or
# a late agent that still works on the task after its cleanup finds its files.
QUIET = timedelta(hours=1)


def pruned(state: Path, keep: int, source: str, now: datetime, *, dry: bool) -> Pruned:
    """Run retention over `state` with `keep` days, the number's source named, at `now`:
    delete whole each old ended task that no live step needs, cut each young ended one that is
    quiet, and remove the old folders. The last check of a live step lists the worktrees with
    the git of the state folder's main checkout."""
    removal, begun = run.started(state, keep, source, now, dry=dry)
    found = run.found_of(removal, begun.before)
    proof = named.named_of(removal.top, found.records)
    wiped = old_wiped(removal, begun, found, now)
    return run.finished(
        removal, replace(wiped, cut=young_cut(removal, found, proof, now))
    )


def old_wiped(
    removal: Removal, begun: Pruned, found: run.Found, now: datetime
) -> Pruned:
    """Count the tasks of `found` by their call, and delete whole each old one that no live
    step needs: first on `found`, then at its last check under the workspace lock."""
    going, kept = live_steps.first(found)
    counts = replace(run.counted(begun, found.calls), needed=kept)
    return wipe.wiped(removal, counts, going, live_steps.last(removal.top, None), now)


def young_cut(
    removal: Removal, found: run.Found, proof: named.Named, now: datetime
) -> Cut:
    """Cut each young ended task of `found` that is quiet for QUIET before `now`, `proof`
    being the paths of each folder that a kept document names."""
    quiet = now - QUIET
    return cut.cut_of(removal, chosen.chosen(found, quiet), proof, quiet)
