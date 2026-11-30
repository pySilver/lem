"""A stop of `base`'s rebase in built files alone (`model/landing/rebuild.py`, `rebuild_said.py`,
and the rebuilds `base_kept.py` records; criteria 1 to 4 of
`docs/plans/2026-11-30-built-file-conflict-runs-its-build.md`): which commands a stop runs, what
they may change, the words of a rebuild that failed and of a conflict a builder resolves, and the
record of each rebuild, which the release before reads."""

import msgspec
from msgspec.structs import replace

from lem.app.landing.rebuild_stop import Run
from lem.model.landing import base, base_kept, base_stops, rebuild, rebuild_said
from lem.model.landing.rebuild import Ran
from lem.model.landing.world import Rules
from lem.ports.git_facts import Pending
from lem.records.landing.record import Landing
from lem.records.landing.start import Based, Rebuilt, Resolution
from unit.landing.test_base import MOVED, NEW, aborted
from unit.landing.worlds import BASE, BASED, MOMENT, OTHER, PREPARED, TIP, task, world

BUILD = "npm --prefix tools/board-kit run build"
APP = "skills/lem/assets/vendor/board-app.js"
MAP = f"{APP}.map"
CARD = "tools/board-kit/controllers/card.js"
BUILT = {APP: BUILD, MAP: BUILD, "dist/site.css": "make css"}
REBUILT = Rebuilt(path=APP, command=BUILD)


def test_a_stop_in_built_files_alone_runs_each_command_once_and_a_mixed_one_runs_none() -> (
    None
):
    assert rebuild.commands_of((APP,), BUILT) == (BUILD,)
    assert rebuild.commands_of((APP, MAP), BUILT) == (BUILD,)
    assert rebuild.commands_of(("dist/site.css", APP), BUILT) == ("make css", BUILD)
    # criterion 2: a source file beside the built one goes to a builder, and no command runs
    assert rebuild.commands_of((APP, CARD), BUILT) is None
    assert rebuild.commands_of((), BUILT) is None
    # criterion 4: only the rules the landing read name a built file
    assert rebuild.commands_of((APP,), {}) is None


def test_a_rebuild_may_change_each_path_named_with_a_command_that_ran() -> None:
    may = rebuild.allowed(BUILT, (BUILD,))
    assert may == {APP, MAP}
    changed = {APP, MAP, "tools/board-kit/package-lock.json", "build-report.txt"}
    assert rebuild.outside(changed, may) == (
        "build-report.txt",
        "tools/board-kit/package-lock.json",
    )
    assert rebuild.outside({APP}, may) == ()


def test_what_the_commands_changed_is_read_from_the_worktree_the_index_and_untracked_files() -> (
    None
):
    before = Pending(
        unstaged=(APP,),
        staged={APP: "unmerged", "src/form.js": "a"},
        untracked=("notes.txt",),
    )
    after = Pending(
        unstaged=(APP, "src/card.js"),
        staged={APP: "unmerged", "src/form.js": "b", "src/new.js": "c"},
        untracked=("build-report.txt",),
    )
    run = Run(ran=(Ran(command=BUILD, exit=0),), before=before, after=after)
    # a rewrite in the worktree, a source the command staged, a new staged file, a new
    # untracked file, and an untracked file it removed
    assert run.changed == {
        "src/card.js",
        "src/form.js",
        "src/new.js",
        "build-report.txt",
        "notes.txt",
    }
    assert run.made == {"build-report.txt"}
    assert run.gone == {"notes.txt"}
    same = Run(ran=run.ran, before=before, after=before)
    assert same.changed == set()


def test_a_failed_rebuild_says_why_in_the_order_it_met_the_reasons() -> None:
    ran = (Ran(command=BUILD, exit=0),)
    assert rebuild_said.failure(ran, (), (), 300) == ""
    assert rebuild_said.failure((Ran(command=BUILD, exit=1),), (APP,), (), 300) == (
        f"Lem ran `{BUILD}` for the built file(s), and it failed (exit 1)"
    )
    assert rebuild_said.failure((Ran(command=BUILD, exit=None),), (), (), 300) == (
        f"Lem ran `{BUILD}` for the built file(s), and stopped it at its time limit of "
        "300 seconds"
    )
    assert rebuild_said.failure(ran, (APP,), ("x",), 300) == (
        f"Lem ran `{BUILD}` for the built file(s), and it left {APP} missing"
    )
    lock = "tools/board-kit/package-lock.json"
    assert rebuild_said.failure(ran, (), (lock,), 300) == (
        f"Lem ran `{BUILD}` for the built file(s), and it changed {lock}, which the "
        "settings do not name as built by a command that ran"
    )


def test_the_conflict_of_a_failed_rebuild_names_why_and_the_file_of_its_output() -> (
    None
):
    rules = Rules(base="main", commands=("true",), built=BUILT)
    refusal = base_stops.conflict(
        task(**PREPARED), world(rules=rules), (APP,), aborted()
    )
    said = f"Lem ran `{BUILD}` for the built file(s), and it failed (exit 1)"
    found = rebuild_said.failed(refusal, said, "/state/tasks/fix-the-login/rebuild.log")
    assert found.code == "conflict"
    assert found.why == (
        f"the rebase onto origin/main stopped on these file(s): {APP}; it was undone. "
        f"{said}; its output is in /state/tasks/fix-the-login/rebuild.log"
    )
    assert found.fix == refusal.fix


def test_a_conflict_with_a_built_file_names_its_command_for_the_builder() -> None:
    rules = Rules(base="main", commands=("true",), built=BUILT)
    found = base_stops.conflict(
        task(**PREPARED), world(rules=rules), (APP, CARD), aborted()
    )
    assert found.why == (
        f"the rebase onto origin/main stopped on these file(s): {APP}, {CARD}; it was undone"
    )
    assert found.fix.endswith(
        "then lem land base fix-the-login runs again. The builder writes each built file "
        f"with its command, never by hand: {APP} by `{BUILD}`"
    )
    plain = base_stops.conflict(
        task(**PREPARED), world(rules=rules), (CARD,), aborted()
    )
    assert plain.fix.endswith("then lem land base fix-the-login runs again")


def test_a_rebuild_is_noted_on_the_mark_and_dropped_with_it() -> None:
    record = task(**PREPARED)
    marked = base_kept.marked(record, world(tip=NEW), BASE)
    noted = base_kept.noted(marked, (REBUILT,))
    assert noted.landing is not None
    assert noted.landing.based is not None
    assert noted.landing.based.rebuilt == (REBUILT,)
    later = Rebuilt(path=APP, command="make app")
    again = base_kept.noted(noted, (later, Rebuilt(path=MAP, command=BUILD)))
    assert again.landing is not None
    assert again.landing.based is not None
    assert again.landing.based.rebuilt == (later, Rebuilt(path=MAP, command=BUILD))
    # an undone rebase, and a new mark after a manual abort, drop what the mark held
    assert record.landing is not None
    undone = base_kept.unmarked(again, record.landing.based)
    assert undone.landing is not None
    assert undone.landing.based == BASED
    fresh = base_kept.marked(again, world(tip=NEW), BASE)
    assert fresh.landing is not None
    assert fresh.landing.based is not None
    assert fresh.landing.based.rebuilt == ()
    assert base_kept.noted(task(), (REBUILT,)) == task()


def test_the_record_of_a_rebase_with_a_rebuild_keeps_it_as_its_resolution() -> None:
    record = task(**PREPARED)
    moved = Based(
        tip=NEW,
        base=OTHER,
        before=TIP,
        carried=False,
        at=MOMENT,
        rebuilt=(REBUILT,),
    )
    done = base_kept.kept(record, moved, None)
    assert done.landing is not None
    assert done.landing.resolution == Resolution(
        files=(APP,), before=TIP, after=NEW, base=OTHER
    )
    assert done.landing.rebuilt == (REBUILT,)
    # a later rebase adds up, with the latest command for each path
    later = (Rebuilt(path=APP, command="make app"), Rebuilt(path=MAP, command=BUILD))
    second = base_kept.kept(done, replace(moved, tip=TIP, rebuilt=later), None)
    assert second.landing is not None
    assert second.landing.rebuilt == later
    # a move with no rebuild keeps the list, and the resolution as it was
    plain = base_kept.kept(second, replace(BASED, tip=TIP, base=OTHER), None)
    assert plain.landing is not None
    assert plain.landing.rebuilt == later
    assert plain.landing.resolution == second.landing.resolution


def test_a_rebuild_after_a_conflict_that_waits_keeps_its_files() -> None:
    waiting = base_kept.conflicted(task(**PREPARED), world(), (CARD,))
    moved = Based(
        tip=NEW, base=OTHER, before=TIP, carried=False, at=MOMENT, rebuilt=(REBUILT,)
    )
    done = base_kept.kept(waiting, moved, None, ("other.txt",))
    assert done.landing is not None
    assert done.landing.resolution == Resolution(
        files=("other.txt", APP, CARD), before=TIP, after=NEW, base=OTHER
    )


def test_a_rebuild_after_a_builders_rebase_keeps_the_tip_the_waiting_conflict_met() -> (
    None
):
    # the conflict met TIP; a builder rebased to MOVED, and Lem's rebase of MOVED onto a base
    # that moved again rebuilt APP: the resolution starts at TIP, the tip the review read
    waiting = base_kept.conflicted(task(**PREPARED), world(), (CARD,))
    moved = Based(
        tip=NEW, base=OTHER, before=MOVED, carried=False, at=MOMENT, rebuilt=(REBUILT,)
    )
    done = base_kept.kept(waiting, moved, None)
    assert done.landing is not None
    assert done.landing.resolution == Resolution(
        files=(APP, CARD), before=TIP, after=NEW, base=OTHER
    )


def test_a_path_a_command_wrote_beside_the_files_of_the_stop_is_kept_as_beside() -> (
    None
):
    # criterion 5: the pull request says "a conflict with the base" only of a file of a stop
    made = rebuild.rebuilt_of((MAP, APP), BUILT, (APP,))
    beside = Rebuilt(path=MAP, command=BUILD, beside=True)
    assert made == (REBUILT, beside)
    # a path that was a file of a stop at one rebuild stays one, with the latest command
    later = Rebuilt(path=APP, command="make app", beside=True)
    assert rebuild.summed(made, (later,)) == (
        Rebuilt(path=APP, command="make app"),
        beside,
    )
    conflicted = Rebuilt(path=MAP, command=BUILD)
    assert rebuild.summed((beside,), (conflicted,)) == (conflicted,)
    assert rebuild.summed((beside,), (beside,)) == (beside,)


def test_the_move_records_what_lem_rebuilt_in_it() -> None:
    after = base.After(tip=NEW, tree=NEW, ahead=1, rebuilt=(REBUILT,))
    assert base.judged(world(), after).rebuilt == (REBUILT,)


def test_the_release_before_reads_a_rebuild_and_this_one_reads_its_records() -> None:
    old = msgspec.json.encode(Landing(based=BASED, resolution=None))
    found = msgspec.json.decode(old, type=Landing)
    assert (found.rebuilt, found.based) == ((), BASED)
    written = Landing(
        based=replace(BASED, rebuilt=(REBUILT,)),
        rebuilt=(REBUILT,),
    )
    new = msgspec.json.decode(msgspec.json.encode(written))
    before = msgspec.json.decode(old)
    assert set(before) <= set(new)
    assert set(before["based"]) <= set(new["based"])
    assert new["rebuilt"] == [{"path": APP, "command": BUILD}]
    assert new["based"]["rebuilt"] == new["rebuilt"]
    # an empty list is left out of the file, as the release before writes it
    assert "rebuilt" not in before
    assert "rebuilt" not in before["based"]
