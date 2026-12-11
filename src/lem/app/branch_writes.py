"""The protected list, read again just before each of Lem's pushes: the sync's and the split's of
a feature (`app/tasks/sync_push.py`, `app/tasks/split_branch.py`) and the landing's
(`app/landing/propose_push.py`).

A step reads the settings at its start, and its checks, a commit hook or the wait for a lock can
outlast that read; the owner who protects a branch meanwhile still finds it untouched. The read
is the text of the main checkout's team file that counts (`settings/base.py`), so a file that
does not read refuses the push too. An edit that comes after this read, while git asks origin
and pushes, counts from the next push.
"""

from typing import TYPE_CHECKING

from lem.model.landing import invariants
from lem.model.landing.world import Rules
from lem.settings.load import base_of, team_of

if TYPE_CHECKING:
    from pathlib import Path


def check(checkout: Path, branch: str, does: str) -> None:
    """Refuse the act `does` (pushes, deletes, merges) on `branch` when the base or the
    protected list of the main checkout `checkout` forbids it now."""
    team = team_of(checkout)
    rules = Rules(base=base_of(team), protected=team.branch.protected)
    refusal = invariants.protected(branch, rules, does)
    if refusal is not None:
        raise refusal
