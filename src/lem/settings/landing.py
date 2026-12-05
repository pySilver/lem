"""What a landing reads of the settings: the team's file of the main checkout (`load.team_of`),
and who merges as that file and the developer's own two files join (`land.owner_said`).

The merge is the owner's when the team's file or one of his own files says `branch.land =
"owner"`; his own files can say only that and `branch.explainer = false` of `[branch]`
(`personal.OwnBranch`). Each landing step reads them again, so a line he writes counts from the
next step, the merge under its lock too.
"""

import os
from typing import TYPE_CHECKING

from lem.kernel import paths
from lem.records.base import Frozen
from lem.settings import land, places, reading
from lem.settings.load import base_of, team_of
from lem.settings.team import Land, Team

if TYPE_CHECKING:
    from pathlib import Path


class Landing(Frozen, frozen=True, kw_only=True):
    """The team's file, the base it names, who merges, and whether only the developer's own
    files make the merge the owner's (`own_land`), which the project's file does not say."""

    team: Team
    base: str
    land: Land
    own_land: bool = False


def landing_of(checkout: Path) -> Landing:
    """The settings a landing of the main checkout `checkout` reads; refused as `team_of` and
    `base_of` are, and when one of the developer's own files does not read."""
    team = team_of(checkout)
    where = reading.Where(
        checkout=checkout, home=paths.home(os.environ), environ=os.environ
    )
    mine = land.owner_said(reading.read(where, places.OWN)) is not None
    return Landing(
        team=team,
        base=base_of(team),
        land=land.OWNER if mine else team.branch.land,
        own_land=mine and team.branch.land != land.OWNER,
    )
