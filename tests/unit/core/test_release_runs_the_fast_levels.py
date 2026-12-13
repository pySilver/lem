"""Criterion 1 of docs/plans/2026-12-13-release-level-runs-the-fast-levels-after-the-version-edit.md:
after the version edit, `--level release` with no paths runs the release checks, then the fast
levels in their order, stops at the first level that fails and exits 1, so that the release
session sees the red, among it the release-before cases of the contract level that hold the
two-release rule, before step 3 commits, tags and pushes."""

from typing import TYPE_CHECKING

from unit.core.scratch import EACH_LEVEL, full_scratch, ran_levels, recorded, run_merged

if TYPE_CHECKING:
    from pathlib import Path

# A contract case that fails, as a release-before case fails when the release before does not
# read what the new version writes.
FAILING = "def test_fail():\n    raise AssertionError('contract fails')\n"


def test_the_release_level_runs_the_fast_levels_after_its_checks_and_stops_at_a_red_one(
    tmp_path: Path,
) -> None:
    full_scratch(
        tmp_path,
        {
            **EACH_LEVEL,
            "release/test_release.py": recorded("release", 1),
            "contract/test_broken.py": FAILING,
        },
        gate=recorded("gates", 1),
    )
    ran = run_merged(tmp_path, "--level", "release")
    assert ran.returncode == 1, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == [
        "release",
        "gates",
        "unit",
        "model",
        "histories",
        "contract",
    ]
    parts = ran.stdout.splitlines()[-1].split("; ")
    assert "failed: contract.test_broken.test_fail" in parts, ran.stdout
    assert parts[-1] == "did not run: hooks", ran.stdout
