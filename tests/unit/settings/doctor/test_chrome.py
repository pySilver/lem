"""The row of Google Chrome, required for the picture of each pull request's explainer (task 1 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, question 15 of its plan talk): found at the
path the picture takes it from, with the version it prints, or missing with its install page;
each on a machine of its own, never the owner's."""

from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.chrome import NAME, PROGRAM, chrome_row
from lem.cli.doctor.row import reported
from lem.cli.doctor.rows import gathered
from unit.settings.doctor.stage import Stage, named, script

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def stage(tmp_path: Path) -> Stage:
    """A machine of its own for each case."""
    return Stage(tmp_path)


def test_no_chrome_is_a_missing_required_row_with_its_install_page(
    stage: Stage,
) -> None:
    row = named(gathered(stage.look()), NAME)
    assert (row.need, row.found) == ("required", False)
    assert row.detail == f"no program at {stage.apps / PROGRAM}"
    assert row.used_for == "the picture of each pull request's explainer"
    assert row.guide == "https://www.google.com/chrome/"
    assert row.cask == "google-chrome"
    assert "no proposal goes" in (row.without_it or "")
    report = reported((row,))
    assert not report.ok
    assert report.brew == ("brew install --cask google-chrome",)


def test_chrome_in_the_apps_folder_is_found_with_its_version(stage: Stage) -> None:
    script(stage.apps / PROGRAM, "Google Chrome 157.0.8103.51")
    row = chrome_row(stage.look())
    assert (row.found, row.detail) == (True, "Google Chrome 157.0.8103.51")
    assert reported((row,)).ok
