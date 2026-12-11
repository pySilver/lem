"""The removal of old builds of `main` at the end of each move (the plan
fresh-lem-after-each-merge, "How it holds the load"): the build `current` names never goes, the
three newest whole builds stay, a whole build past them goes once its mark is older than 48
hours, and a folder with no mark, which a stopped move left, goes at once."""

import os
from typing import TYPE_CHECKING

from lem.app.main_build import old

if TYPE_CHECKING:
    from pathlib import Path

NOW = 2_000_000_000.0
HOUR = 3600.0


def test_old_builds_go_but_never_the_one_current_names_nor_the_three_newest(
    tmp_path: Path,
) -> None:
    builds = tmp_path / "main" / "builds"
    ages = {
        "newest": 1,
        "second": 2,
        "third": 3,
        "fourth-of-ten-hours": 10,
        "past-two-days": 50,
        "current": 100,
    }
    for name, hours in ages.items():
        mark = builds / name / "built"
        mark.parent.mkdir(parents=True)
        mark.write_text(f"{name}\n", encoding="utf-8")
        at = NOW - hours * HOUR
        os.utime(mark, (at, at))
    (builds / "cut-by-a-stop").mkdir()
    due = old.due(builds, builds / "current", NOW)
    assert sorted(one.name for one in due) == ["cut-by-a-stop", "past-two-days"]
