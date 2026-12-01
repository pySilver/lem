"""The tip before `base`'s move that the setup reads, the setup that waits on the record, and the
refusal of a setup that failed (`model/landing/setup_due.py`). The step itself runs in
`tests/unit/landing/test_base_setup.py`."""

import msgspec

from fakes.records import MOMENT
from lem.model.landing import base, phases, setup_due
from lem.model.landing.world import Due, Held
from lem.records.landing.record import Landing
from lem.records.landing.start import Based, Resolution
from unit.landing.releases import LandingOf043
from unit.landing.worlds import BASE, PREPARED, TIP, task, world

BEFORE = "2" * 40
OLD = "3" * 40
MOVED = "4" * 40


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


def test_a_failed_setup_names_the_command_its_exit_and_its_log() -> None:
    record = task()
    said = setup_due.Failed(
        command="uv sync --locked",
        exit=1,
        log="/state/tasks/fix-the-login/setup.log",
        where="/repo/.lem/worktrees/fix the login",
    )
    found = setup_due.failed(record, world(), said)
    assert found.code == "setup"
    assert found.why == (
        "origin/main came into the worktree /repo/.lem/worktrees/fix the login, so Lem ran "
        "checks.setup there again, and `uv sync --locked` failed (exit 1; its output is in "
        "/state/tasks/fix-the-login/setup.log): the checks cannot run in the old environment"
    )
    slug = record.task.slug
    assert found.fix == (
        "repair the command in .lem/settings.toml of the main checkout, or the environment "
        "in the worktree '/repo/.lem/worktrees/fix the login'; then run lem land base "
        f"{slug} again, which runs the setup again"
    )
    assert "in the new worktree" not in found.why


def test_a_setup_that_waits_keeps_base_due_on_a_tip_that_holds_the_base() -> None:
    record = task(**{**PREPARED, "setup_due": OLD})
    assert isinstance(base.holds(record, world()), Held)
    due = Due(step="base", why="a setup of the worktree waits (`checks.setup`)")
    assert phases.preparing(record, world()) == due
    # also when origin's base went back to a commit the tip holds
    assert phases.preparing(record, world(base=OLD)) == due
    assert phases.preparing(task(**PREPARED), world()).step != "base"
