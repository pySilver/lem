"""The row of a browser, required for the picture of each pull request's explainer (task 1 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, and the task's decision of 2026-12-08 that
names no browser): it passes with Google Chrome or Chromium in the Mac's folder of apps, or with
the newest Chromium of Playwright's cache, and names the program it found with its version; with
none, it is missing with Google Chrome's install page and cask. Each on a machine of its own,
never the owner's."""

from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.browser import CACHE, CHROME, CHROMIUM, NAME, browser_row
from lem.cli.doctor.row import reported
from lem.cli.doctor.rows import gathered
from unit.settings.doctor.stage import Stage, named, script

if TYPE_CHECKING:
    from pathlib import Path

# Playwright's Chromium as `playwright install chromium` 1.5x keeps it on an Apple silicon Mac.
TESTING = "chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"


@pytest.fixture
def stage(tmp_path: Path) -> Stage:
    """A machine of its own for each case."""
    return Stage(tmp_path)


def cached(stage: Stage, release: str, program: str = TESTING) -> Path:
    """A Chromium of Playwright's cache in the stage's home, which prints its version."""
    path = stage.home / CACHE / release / program
    script(path, f"Google Chrome for Testing {release}")
    return path


def test_no_browser_is_a_missing_required_row_with_its_install_page(
    stage: Stage,
) -> None:
    row = named(gathered(stage.look()), NAME)
    assert (row.need, row.found) == ("required", False)
    assert row.detail == (
        f"no browser at {stage.apps / CHROME}, {stage.apps / CHROMIUM} or "
        f"{stage.home / CACHE}"
    )
    assert row.used_for == "the picture of each pull request's explainer"
    assert row.guide == "https://www.google.com/chrome/"
    assert row.cask == "google-chrome"
    assert "no proposal goes" in (row.without_it or "")
    report = reported((row,))
    assert not report.ok
    assert report.brew == ("brew install --cask google-chrome",)


def test_chrome_in_the_apps_folder_is_named_with_its_version(stage: Stage) -> None:
    script(stage.apps / CHROME, "Google Chrome 157.0.8103.51")
    cached(stage, "chromium-1255")
    row = browser_row(stage.look())
    assert (row.found, row.detail) == (
        True,
        f"Google Chrome 157.0.8103.51 at {stage.apps / CHROME}",
    )
    assert (row.guide, row.cask) == (None, None)
    assert reported((row,)).ok
    assert reported((row,)).brew == ()


def test_chromium_in_the_apps_folder_passes_with_no_chrome(stage: Stage) -> None:
    script(stage.apps / CHROMIUM, "Chromium 145.0.7632.0")
    row = browser_row(stage.look())
    assert (row.found, row.detail) == (
        True,
        f"Chromium 145.0.7632.0 at {stage.apps / CHROMIUM}",
    )


def test_the_newest_chromium_of_playwrights_cache_passes_with_no_app(
    stage: Stage,
) -> None:
    cached(stage, "chromium-1228")
    newest = cached(stage, "chromium-1255")
    cached(stage, "chromium_headless_shell-1260", "chrome-mac/headless_shell")
    row = browser_row(stage.look())
    assert (row.found, row.detail) == (
        True,
        f"Google Chrome for Testing chromium-1255 at {newest}",
    )
    assert reported((row,)).brew == ()


def test_the_cache_that_playwrights_variable_names_is_read(
    stage: Stage, tmp_path: Path
) -> None:
    elsewhere = tmp_path / "pw-browsers"
    program = elsewhere / "chromium-1200" / "chrome-mac" / "Chromium.app"
    script(program / "Contents" / "MacOS" / "Chromium", "Chromium 1200")
    look = stage.look(PLAYWRIGHT_BROWSERS_PATH=str(elsewhere))
    row = browser_row(look)
    assert row.found
    assert (
        row.detail == f"Chromium 1200 at {program / 'Contents' / 'MacOS' / 'Chromium'}"
    )
