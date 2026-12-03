"""The settings a landing reads (`app/landing/world.py`): who merges comes from `branch.land` of
the team's file, and the merge agent merges where the file says nothing. No other key of
`[branch]` says who merges a careful change."""

from typing import TYPE_CHECKING

import pytest

from lem.app.landing import world as landing_world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("team", "land"),
    [
        ('[branch]\nbase = "main"\n', "agent"),
        ('[branch]\nbase = "main"\nland = "owner"\n', "owner"),
    ],
    ids=("no-line", "land-owner"),
)
def test_the_landings_rules_carry_who_merges(
    tmp_path: Path, team: str, land: str
) -> None:
    found = landing_world.rules(workspace(tmp_path, team))
    assert found.land == land
