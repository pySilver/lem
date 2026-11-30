"""`base` runs `checks.setup` again in the worktree after a move that brought in a changed
dependency file, and no setup after one that brought in none (`app/landing/base_setup.py`;
criteria 1 to 3 of `docs/plans/2026-11-30-rebase-with-new-lock-runs-setup.md`), over `ModelGit`
with real shell commands in the worktree. The setup is a command that copies the worktree's
`uv.lock` into a mark file outside it, since a real `uv sync --locked` needs the network."""

import dataclasses
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import base
from lem.app.tasks import setup
from lem.kernel.errors import Refusal
from lem.model.landing.feature_seen import Feature
from lem.model.landing.world import Rules
from lem.records.landing.start import Resolution
from lem.store.places import Workspace
from unit.landing.test_base_rebuild import Here
from unit.landing.worlds import BRANCH, STARTED, task, world

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app import wiring
    from lem.records.record import Record

FILES = {
    "README.md": b"the board\n",
    "pyproject.toml": b"dependencies = []\n",
    "uv.lock": b"lock 1\n",
    "src/lem/board/app.py": b"app 1\n",
    "src/lem/form.py": b"form 1\n",
}
OURS = {"src/lem/form.py": b"form 2\n"}
# A commit on origin's main that adds python-multipart, and one of a README and code alone.
PACKAGE = {
    "pyproject.toml": b'dependencies = ["python-multipart"]\n',
    "uv.lock": b"lock 1\npython-multipart\n",
}
CODE = {"README.md": b"the board, again\n", "src/lem/board/app.py": b"app 2\n"}


def mark_of(folder: Path) -> Path:
    """The file the setup's command writes, outside the worktree, so that it stays clean."""
    return folder / "installed"


def landing(
    folder: Path,
    theirs: Mapping[str, bytes],
    setup_line: tuple[str, ...] | None = None,
    ours: Mapping[str, bytes] = OURS,
) -> Here:
    """A task with a commit of its own of `ours` whose worktree was made from origin's main,
    then a teammate's commit of `theirs` on origin's main, landing with the base's settings
    naming `setup_line` (by default, a copy of the worktree's lock file into the mark)."""
    git = ModelGit.init(folder / "checkout", dict(FILES))
    where = folder / "worktree"
    git.worktree_add(git.checkout, where, BRANCH, "main")
    for path, body in ours.items():
        (where / path).write_bytes(body)
    tip = git.commit(where, "the form", tuple(ours))
    assert isinstance(tip, str), tip
    git.outside_commit("main", dict(theirs))
    git.fetch(where)
    onto = git.tip(where, "origin/main")
    assert onto is not None
    line = setup_line or (f"cat uv.lock >> {mark_of(folder)}",)
    rules = Rules(base="main", commands=("true",), setup=line)
    (folder / "task").mkdir()
    state = folder / "state"
    return Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=Workspace(checkout=git.checkout, lem=folder / ".lem", state=state),
        record=task(started=STARTED),
        world=world(base=onto, tip=tip, base_in_tip=False, rules=rules),
        place=folder,
    )


def again(context: Here, record: Record | None = None) -> Here:
    """The context of the next `base`: the record as the last write left it, and the world
    with the worktree's tip, which holds origin's base."""
    tip = context.git.tip(context.worktree, "HEAD")
    moved = replace(context.world, tip=tip, base_in_tip=True)
    found = record or (context.written[-1] if context.written else context.record)
    return dataclasses.replace(context, record=found, world=moved)


def moved_on(context: Here, theirs: Mapping[str, bytes]) -> Here:
    """The context of the next `base` after a teammate's commit of `theirs` on origin's main:
    the record as the last write left it, and the world with the worktree's tip, which does
    not hold origin's base now."""
    git, where = context.git, context.worktree
    git.outside_commit("main", dict(theirs))
    git.fetch(where)
    onto = git.tip(where, "origin/main")
    assert onto is not None
    tip = git.tip(where, "HEAD")
    moved = replace(context.world, base=onto, tip=tip, base_in_tip=False)
    return dataclasses.replace(context, record=context.written[-1], world=moved)


def featured(context: Here) -> Here:
    """The context of a feature's landing, which merges origin's base into its branch."""
    return dataclasses.replace(context, world=replace(context.world, feature=Feature()))


def refused(context: Here) -> Refusal:
    """The refusal of `base`."""
    with pytest.raises(Refusal) as raised:
        base.act(context)
    return raised.value


def test_a_rebase_onto_a_base_that_changed_the_lock_file_runs_the_setup_on_it(
    tmp_path: Path,
) -> None:
    context = landing(tmp_path, PACKAGE)
    based = base.act(context)
    # the setup ran in the worktree after the rebase: it read the new lock file
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    log = context.folder / setup.LOG
    assert log.read_text() == f"$ cat uv.lock >> {mark_of(tmp_path)}\n"
    assert based.base == context.world.base
    assert context.git.clean(context.worktree)
    # the next run of base has nothing to move and runs no setup again
    base.act(again(context))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]


def test_a_rebase_onto_a_base_that_changed_no_dependency_file_runs_no_setup(
    tmp_path: Path,
) -> None:
    context = landing(tmp_path, CODE)
    based = base.act(context)
    assert based.base == context.world.base
    assert (
        context.git.show(context.worktree, based.tip, "README.md") == CODE["README.md"]
    )
    assert not mark_of(tmp_path).exists()
    assert not (context.folder / setup.LOG).exists()


def test_a_failed_setup_refuses_and_the_next_base_runs_it_again(tmp_path: Path) -> None:
    fixed = tmp_path / "fixed"
    line = f"test -f {fixed} || exit 1; cat uv.lock >> {mark_of(tmp_path)}"
    context = landing(tmp_path, PACKAGE, (line,))
    found = refused(context)
    log = context.folder / setup.LOG
    assert found.code == "setup"
    assert f"`{line}` failed (exit 1; its output is in {log})" in found.why
    assert "(pyproject.toml, uv.lock)" in found.why
    assert found.fix.endswith(
        f"then lem land base {context.record.task.slug} runs again, and runs the setup again"
    )
    # the record holds only the mark of the rebase, so the move is not on record
    mark = context.last().based
    assert mark is not None
    assert (mark.tip, mark.before) == (context.world.tip, context.world.tip)
    # a second run before the fix refuses again; after it, the setup runs on the new lock
    retry = again(context)
    assert refused(retry).code == "setup"
    fixed.touch()
    based = base.act(again(retry))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    assert based.base == context.world.base


def test_a_builders_rebase_past_a_conflict_runs_the_setup_at_the_next_base(
    tmp_path: Path,
) -> None:
    context = landing(tmp_path, PACKAGE)
    git, where, tip = context.git, context.worktree, context.world.tip
    assert tip is not None
    # a conflict met at `tip` waits for a builder, who rebased the branch himself
    waiting = Resolution(files=("src/lem/form.py",), before=tip, after=tip, base=tip)
    made = git.rebase(where, context.world.base, reapply=False)
    assert isinstance(made, str), made
    record = task(started=STARTED, resolution=waiting)
    base.act(again(context, record))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    kept = context.last().resolution
    assert kept is not None
    assert (kept.before, kept.after) == (tip, made)


def test_a_features_merge_of_the_base_runs_the_setup_and_again_after_a_failure(
    tmp_path: Path,
) -> None:
    fixed = tmp_path / "fixed"
    line = f"test -f {fixed} || exit 1; cat uv.lock >> {mark_of(tmp_path)}"
    context = featured(landing(tmp_path, PACKAGE, (line,)))
    assert refused(context).code == "setup"
    # the merge wrote no mark of its own; the setup marked the tip before it
    mark = context.last().based
    assert mark is not None
    assert (mark.tip, mark.before) == (context.world.tip, context.world.tip)
    fixed.touch()
    based = base.act(again(context))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    assert based.base == context.world.base
    assert len(context.git.objects[based.tip].parents) == 2


def test_a_move_with_no_setup_in_the_settings_runs_nothing_and_writes_no_log(
    tmp_path: Path,
) -> None:
    context = landing(tmp_path, PACKAGE)
    rules = replace(context.world.rules, setup=())
    context = dataclasses.replace(context, world=replace(context.world, rules=rules))
    base.act(context)
    assert not (context.folder / setup.LOG).exists()
    assert context.last().based is not None


@pytest.mark.parametrize(
    "feature", [None, Feature()], ids=["rebase", "feature's merge"]
)
def test_a_failed_setup_runs_again_after_origins_base_moved_on_before_the_next_base(
    tmp_path: Path, feature: Feature | None
) -> None:
    fixed = tmp_path / "fixed"
    line = f"test -f {fixed} || exit 1; cat uv.lock >> {mark_of(tmp_path)}"
    context = landing(tmp_path, PACKAGE, (line,))
    context = dataclasses.replace(
        context, world=replace(context.world, feature=feature)
    )
    assert refused(context).code == "setup"
    # a teammate's commit of a README and code alone lands on origin's main before the retry:
    # the next move brings in no dependency file, and the setup that failed runs again
    moved = moved_on(context, CODE)
    found = refused(moved)
    assert found.code == "setup"
    assert "(pyproject.toml, uv.lock)" in found.why
    # the run after the fix moves nothing, and still runs the setup that failed twice
    fixed.touch()
    based = base.act(again(moved))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    assert based.base == moved.world.base
    # once it passed, the next run runs no setup
    mark_of(tmp_path).unlink()
    base.act(again(moved))
    assert not mark_of(tmp_path).exists()


def test_a_features_first_merge_past_a_conflict_runs_the_setup_at_the_next_base(
    tmp_path: Path,
) -> None:
    clash = {"src/lem/form.py": b"form 3\n"}
    context = featured(landing(tmp_path, {**PACKAGE, **clash}))
    assert refused(context).code == "conflict"
    # a builder resolves the file and commits the merge, as the refusal's fix says
    git, where = context.git, context.worktree
    made = git.merge_resolved(where, {"src/lem/form.py": b"form 2 and 3\n"})
    based = base.act(again(context))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    assert based.tip == made


def test_the_tasks_own_change_of_the_lock_file_brings_no_setup(tmp_path: Path) -> None:
    ours = {**OURS, "uv.lock": b"lock 1\nour package\n"}
    context = landing(tmp_path, CODE, ours=ours)
    based = base.act(context)
    assert based.base == context.world.base
    assert context.git.show(context.worktree, based.tip, "uv.lock") == ours["uv.lock"]
    assert not mark_of(tmp_path).exists()
    assert not (context.folder / setup.LOG).exists()
