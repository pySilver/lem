"""Criterion 4 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: the model level
runs on pytest-xdist's workers of its own, alone, in a full run and in a landing, since all three
start a level's child with `levels.parallel`; a run that writes inline snapshots keeps one
process."""

import pytest

import levels

WORKERS = ["-p", "xdist", "--numprocesses", str(levels.WORKERS)]


@pytest.mark.parametrize("level", ["unit", "model", "journeys"])
def test_the_model_level_takes_workers_as_unit_and_journeys_do(level: str) -> None:
    assert levels.parallel(level, snapshots=False) == WORKERS


@pytest.mark.parametrize("level", ["unit", "model", "journeys"])
def test_a_run_that_writes_snapshots_keeps_one_process(level: str) -> None:
    assert not levels.parallel(level, snapshots=True)


@pytest.mark.parametrize(
    "level", ["gates", "histories", "contract", "hooks", "browser"]
)
def test_the_other_levels_keep_one_process(level: str) -> None:
    assert not levels.parallel(level, snapshots=False)
