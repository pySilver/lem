"""Which files bring `checks.setup` again after `base`'s move, the tip before the move it reads,
the setup that waits on the record, and the refusal of a setup that failed
(`model/landing/setup_due.py`; criteria 1 to 3 of
`docs/plans/2026-11-30-rebase-with-new-lock-runs-setup.md`). The step itself runs in
`tests/unit/landing/test_base_setup.py`."""

import msgspec
import pytest

from fakes.records import MOMENT
from lem.model.landing import setup_due
from lem.records.landing.record import Landing
from lem.records.landing.start import Based, Resolution
from unit.landing.releases import LandingOf043
from unit.landing.worlds import BASE, TIP, task, world

BEFORE = "2" * 40
OLD = "3" * 40
MOVED = "4" * 40


@pytest.mark.parametrize(
    "path",
    [
        "uv.lock",
        "pyproject.toml",
        "package-lock.json",
        "web/package.json",
        "services/api/Cargo.lock",
        "requirements.txt",
        "requirements-dev.txt",
        "docs/requirements.txt",
        ".tool-versions",
        "go.sum",
    ],
)
def test_a_dependency_file_counts_by_its_name_in_any_folder(path: str) -> None:
    assert setup_due.dependency(path)


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "src/lem/board/app.py",
        "uv.lock.md",
        "docs/package.json.md",
        "requirements.in",
        "my-requirements.txt",
        "Pyproject.toml",
    ],
)
def test_another_file_does_not_count(path: str) -> None:
    assert not setup_due.dependency(path)


def test_only_the_dependency_files_among_the_paths_are_brought() -> None:
    paths = ("README.md", "pyproject.toml", "src/lem/board/app.py", "uv.lock")
    assert setup_due.brought(paths) == ("pyproject.toml", "uv.lock")
    assert setup_due.brought(("README.md", "src/lem/board/app.py")) == ()


def based(tip: str, base: str) -> Based:
    """A move on record to `tip` on `base`, from `tip`, as a mark writes it."""
    return Based(tip=tip, base=base, before=tip, carried=False, at=MOMENT)


def test_the_tip_before_a_first_move_is_the_tip_base_read() -> None:
    moved = world(tip=BEFORE, base_in_tip=False)
    assert setup_due.start(Landing(), moved) == BEFORE


def test_the_tip_before_a_builders_rebase_past_a_conflict_is_the_one_it_met() -> None:
    waiting = Resolution(files=("uv.lock",), before=BEFORE, after=BEFORE, base=OLD)
    now = world(tip=MOVED)
    landing = Landing(based=based(OLD, OLD), resolution=waiting)
    assert setup_due.start(landing, now) == BEFORE


def test_the_tip_before_a_move_after_one_on_record_is_the_tip_on_record() -> None:
    # a mark of a move whose setup failed, or a stop cut, and a move on record alike: the tip
    # on record forked from the base whose setup the worktree has
    landing = Landing(based=based(BEFORE, OLD))
    assert setup_due.start(landing, world(tip=MOVED, base=BASE)) == BEFORE


def test_a_setup_that_waits_goes_on_the_record_and_leaves_it() -> None:
    record = task(based=based(BEFORE, OLD))
    waits = setup_due.waits(record, OLD)
    assert waits.landing is not None
    assert waits.landing.setup_due == OLD
    assert waits.landing.based == based(BEFORE, OLD)
    passed = setup_due.waits(waits, None)
    assert passed.landing == record.landing


def test_the_release_before_reads_past_a_setup_that_waits() -> None:
    landing = Landing(based=based(BEFORE, OLD), setup_due=OLD)
    written = msgspec.json.encode(landing)
    old = msgspec.json.decode(written, type=LandingOf043)
    for key in msgspec.structs.fields(LandingOf043):
        assert getattr(old, key.name) == getattr(landing, key.name), key.name
    # a record of the release before has no setup that waits
    found = msgspec.json.decode(msgspec.json.encode(old), type=Landing)
    assert found.setup_due is None
    assert found.based == landing.based


def test_a_merge_this_run_made_is_unmarked_and_a_rebase_is_marked() -> None:
    now = world(tip=BEFORE, base_in_tip=False)
    assert setup_due.unmarked(Landing(), now, MOVED)
    assert setup_due.unmarked(Landing(based=based(TIP, OLD)), now, MOVED)
    assert not setup_due.unmarked(Landing(based=based(BEFORE, OLD)), now, MOVED)
    # no move this run: nothing to mark
    assert not setup_due.unmarked(Landing(), world(tip=MOVED), MOVED)


def test_a_failed_setup_names_the_files_the_command_its_exit_and_its_log() -> None:
    record = task()
    said = setup_due.Failed(
        command="uv sync --locked",
        exit=1,
        log="/state/tasks/fix-the-login/setup.log",
        where="/repo/.lem/worktrees/fix the login",
    )
    found = setup_due.failed(record, world(), ("pyproject.toml", "uv.lock"), said)
    assert found.code == "setup"
    assert found.why == (
        "origin/main brought in changed dependency file(s) (pyproject.toml, uv.lock), so "
        "Lem ran checks.setup again in the worktree /repo/.lem/worktrees/fix the login, and "
        "`uv sync --locked` failed (exit 1; its output is in "
        "/state/tasks/fix-the-login/setup.log): the checks cannot run in the old environment"
    )
    slug = record.task.slug
    assert found.fix == (
        "repair the command in .lem/settings.toml of the main checkout, or the environment "
        "in the worktree '/repo/.lem/worktrees/fix the login'; then lem land base "
        f"{slug} runs again, and runs the setup again"
    )
    assert "in the new worktree" not in found.why
