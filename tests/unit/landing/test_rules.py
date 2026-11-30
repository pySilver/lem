"""The settings a landing reads (`app/landing/world.py`): who merges a careful change comes from
`branch.careful` of the team's file, and the owner merges it where the file says nothing."""

from typing import TYPE_CHECKING

import pytest

from lem.app.landing import world as landing_world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("team", "careful", "land"),
    [
        ('[branch]\nbase = "main"\n', "owner", "agent"),
        ('[branch]\nbase = "main"\ncareful = "agent"\n', "agent", "agent"),
        (
            '[branch]\nbase = "main"\nland = "owner"\ncareful = "agent"\n',
            "agent",
            "owner",
        ),
    ],
    ids=("no-line", "agent", "land-owner"),
)
def test_the_landings_rules_carry_who_merges_a_careful_change(
    tmp_path: Path, team: str, careful: str, land: str
) -> None:
    found = landing_world.rules(workspace(tmp_path, team))
    assert (found.careful, found.land) == (careful, land)
