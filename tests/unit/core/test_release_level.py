"""Criterion 2 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: the version
comparison and the marketplace's tag are the cases of the release level, which only step 2 of "A
release" in AGENTS.md runs, after the version changes; neither a full run nor a landing runs it.
The level of a scratch checkout passes at the installed release and fails at another, naming
both numbers."""

import json
import shutil
from typing import TYPE_CHECKING

import levels
from unit.core.scratch import (
    CARDS,
    ROOT,
    TESTS,
    assert_results,
    choice_of,
    run_entry,
    scratch,
)

if TYPE_CHECKING:
    from pathlib import Path

# The two cases of the release level.
VERSION_CASE = "test_the_package_and_the_running_release_are_the_plugins_version"
MARKETPLACE_CASE = "test_the_marketplace_clones_the_release_tag_over_https"
# A release that is not the one installed in the checkout's .venv.
OTHER_RELEASE = "0.0.1"


def plugin_files(work: Path, version: str | None = None) -> None:
    """The checkout's own `.claude-plugin/` files in the scratch `work`, with `version` in the
    plugin's manifest and in the marketplace entry, whose ref is its tag, when one is given."""
    folder = work / ".claude-plugin"
    shutil.copytree(ROOT / ".claude-plugin", folder)
    if version is None:
        return
    plugin = json.loads((folder / "plugin.json").read_text())
    plugin["version"] = version
    (folder / "plugin.json").write_text(json.dumps(plugin))
    marketplace = json.loads((folder / "marketplace.json").read_text())
    for entry in marketplace["plugins"]:
        entry["version"] = version
        entry["source"]["ref"] = f"v{version}"
    (folder / "marketplace.json").write_text(json.dumps(marketplace))


def release_scratch(work: Path, version: str | None = None) -> None:
    """A scratch checkout whose release level holds the checkout's own two cases of it, with
    the checkout's `.claude-plugin/` files at `version` when one is given."""
    tests = scratch(work, "release")
    shutil.copy(TESTS / "release" / "test_version.py", tests / "release")
    plugin_files(work, version)


def test_the_release_level_runs_alone_and_neither_a_full_run_nor_a_landing_runs_it(
    tmp_path: Path,
) -> None:
    # The version comparison runs only in step 2 of "A release", after the version changes, so
    # neither the full run of step 1 nor a task's landing holds it.
    folder = str(TESTS / "release")
    assert "release" in levels.LEVELS
    assert levels.selection(TESTS, "release", []) == [folder]
    assert "release" not in [name for name, _ in levels.full_levels(TESTS)]
    for level in ("full", "landing"):
        assert folder not in levels.selection(TESTS, level, [])
    changed = choice_of(tmp_path, "tests/release/test_version.py", *CARDS)
    assert "release" not in changed.names
    unread = levels.chosen(levels.Diff(why="it could not read the base"), ROOT)
    assert "release" not in unread.names


def test_the_release_level_passes_at_the_installed_release(tmp_path: Path) -> None:
    release_scratch(tmp_path)
    assert_results(
        run_entry(tmp_path, "--level", "release"),
        0,
        "collected 2",
        f"ok   release.test_version.{VERSION_CASE}",
        f"ok   release.test_version.{MARKETPLACE_CASE}",
    )


def test_the_release_level_fails_at_another_release_and_names_both(
    tmp_path: Path,
) -> None:
    release_scratch(tmp_path, OTHER_RELEASE)
    ran = run_entry(tmp_path, "--level", "release")
    (failed,) = [line for line in ran.stdout.splitlines() if line.startswith("FAIL ")]
    assert failed.startswith(f"FAIL release.test_version.{VERSION_CASE}: "), ran.stdout
    # The result line ends with the last line of pytest's diff; the case's detail lines below it
    # name both numbers.
    installed = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    said = f"assert '{installed['version']}' == '{OTHER_RELEASE}'"
    assert said in ran.stdout, ran.stdout
    assert ran.returncode == 1
