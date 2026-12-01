"""`base` runs `checks.setup` again in the worktree after each move that brings commits of
origin's base in, whatever files they change, keeps it due after a setup that failed until one
passes, and runs none when the tip holds the base already (`app/landing/base_setup.py`), over
`ModelGit` with real shell commands in the worktree. The setup is a command that copies a file
of the worktree into a mark file outside it, the environment the checks then read, since a real
`uv sync --locked` needs the network."""

import dataclasses
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import msgspec
import pytest
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import base
from lem.app.tasks import setup
from lem.kernel.errors import Refusal
from lem.model.landing.feature_seen import Feature
from lem.model.landing.world import Rules
from lem.records.base import Frozen, Sha
from lem.records.landing.start import Resolution
from lem.records.record import Record
from lem.store.places import Workspace
from unit.landing.test_base_rebuild import Here
from unit.landing.worlds import BRANCH, STARTED, task, world

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app import wiring

FILES = {
    "README.md": b"the board\n",
    "pyproject.toml": b"dependencies = []\n",
    "uv.lock": b"lock 1\n",
    "src/lem/board/app.py": b"app 1\n",
    "src/lem/form.py": b"form 1\n",
    ".claude-plugin/plugin.json": b'{"version": "0.4.5"}\n',
}
OURS = {"src/lem/form.py": b"form 2\n"}
# A commit on origin's main that adds python-multipart, and one of a README and code alone.
PACKAGE = {
    "pyproject.toml": b'dependencies = ["python-multipart"]\n',
    "uv.lock": b"lock 1\npython-multipart\n",
}
CODE = {"README.md": b"the board, again\n", "src/lem/board/app.py": b"app 2\n"}
# A release's commit, which changes only a file that no package manager knows: uv reads it as a
# cache key of the build, so the installed package says the old version until a sync.
RELEASE = {".claude-plugin/plugin.json": b'{"version": "0.4.6"}\n'}
# A commit that takes PACKAGE back.
REVERT = {"pyproject.toml": FILES["pyproject.toml"], "uv.lock": FILES["uv.lock"]}


class LandingOf045(Frozen, frozen=True, kw_only=True):
    """The setup that waits as Lem 0.4.5 reads it from a landing: the key and its type are
    the same in this release (`git diff v0.4.5 -- src/lem/records/` was empty on
    2026-12-01)."""

    setup_due: Sha | None = None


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
    then a teammate's commit of `theirs` on origin's main (none when it is empty), landing
    with the base's settings naming `setup_line` (by default, a copy of the worktree's lock
    file into the mark)."""
    git = ModelGit.init(folder / "checkout", dict(FILES))
    where = folder / "worktree"
    git.worktree_add(git.checkout, where, BRANCH, "main")
    for path, body in ours.items():
        (where / path).write_bytes(body)
    tip = git.commit(where, "the form", tuple(ours))
    assert isinstance(tip, str), tip
    if theirs:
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
        world=world(base=onto, tip=tip, base_in_tip=not theirs, rules=rules),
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


@pytest.mark.parametrize("theirs", [RELEASE, CODE], ids=["plugin.json", "code"])
def test_a_rebase_onto_a_base_that_changed_no_dependency_file_runs_the_setup(
    tmp_path: Path, theirs: Mapping[str, bytes]
) -> None:
    line = f"cat .claude-plugin/plugin.json README.md > {mark_of(tmp_path)}"
    context = landing(tmp_path, theirs, (line,))
    based = base.act(context)
    assert based.base == context.world.base
    # the environment the checks read after the move is the one of the new base
    found = {**FILES, **theirs}
    seen = found[".claude-plugin/plugin.json"] + found["README.md"]
    assert mark_of(tmp_path).read_bytes() == seen
    assert context.last().setup_due is None
    assert context.git.clean(context.worktree)


def test_a_tip_that_holds_the_base_already_runs_no_setup(tmp_path: Path) -> None:
    context = landing(tmp_path, {})
    based = base.act(context)
    assert based.base == context.world.base
    assert based.tip == context.world.tip
    assert not mark_of(tmp_path).exists()
    assert not (context.folder / setup.LOG).exists()
    assert context.last().setup_due is None


def test_a_failed_setup_refuses_and_the_next_base_runs_it_again(tmp_path: Path) -> None:
    fixed = tmp_path / "fixed"
    line = f"test -f {fixed} || exit 1; cat uv.lock >> {mark_of(tmp_path)}"
    context = landing(tmp_path, PACKAGE, (line,))
    found = refused(context)
    log = context.folder / setup.LOG
    assert found.code == "setup"
    assert f"`{line}` failed (exit 1; its output is in {log})" in found.why
    assert found.why.startswith("origin/main came into the worktree")
    assert found.fix.endswith(
        f"then run lem land base {context.record.task.slug} again, which runs the setup "
        "again"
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


def test_a_base_that_takes_the_files_back_after_a_failed_setup_still_runs_it(
    tmp_path: Path,
) -> None:
    fixed = tmp_path / "fixed"
    line = f"test -f {fixed} || exit 1; cat uv.lock >> {mark_of(tmp_path)}"
    context = landing(tmp_path, PACKAGE, (line,))
    assert refused(context).code == "setup"
    # origin's main takes the package back before the next base: the setup that failed left
    # an environment of neither lock file, so it runs again
    moved = moved_on(context, REVERT)
    assert refused(moved).code == "setup"
    fixed.touch()
    based = base.act(again(moved))
    assert mark_of(tmp_path).read_bytes() == REVERT["uv.lock"]
    assert based.base == moved.world.base
    assert context.last().setup_due is None


def test_a_record_of_045_with_a_setup_that_waits_runs_it_and_045_reads_what_this_writes(
    tmp_path: Path,
) -> None:
    fixed = tmp_path / "fixed"
    line = f"test -f {fixed} || exit 1; cat uv.lock >> {mark_of(tmp_path)}"
    context = landing(tmp_path, PACKAGE, (line,))
    git, where, tip = context.git, context.worktree, context.world.tip
    assert tip is not None
    fork = git.merge_base(where, tip, context.world.base)
    assert fork is not None
    # this release writes the setup that waits as 0.4.5 does: the commit of origin's base
    # whose setup the worktree has, which 0.4.5's reader takes
    assert refused(context).code == "setup"
    written = msgspec.json.encode(context.last())
    assert msgspec.json.decode(written, type=LandingOf045).setup_due == fork
    # a record 0.4.5 wrote: its setup waits, and the tip holds the base already (a builder
    # rebased it), so nothing moves; this release reads it and runs the setup
    made = git.rebase(where, context.world.base, reapply=False)
    assert isinstance(made, str), made
    raw = msgspec.json.decode(msgspec.json.encode(task(started=STARTED)))
    raw["landing"]["setup_due"] = fork
    record = msgspec.json.decode(msgspec.json.encode(raw), type=Record)
    assert record.landing is not None
    assert record.landing.setup_due == fork
    fixed.touch()
    base.act(again(context, record))
    assert mark_of(tmp_path).read_bytes() == PACKAGE["uv.lock"]
    assert context.last().setup_due is None
