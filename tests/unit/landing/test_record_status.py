"""Where a landing stands, from the task's record alone: `lem land next SLUG --record`
(`app/landing/next_record.py`; criterion 8 of
`docs/plans/2026-12-12-server-wakes-only-for-a-step-that-can-run.md`, task 2).

The answer names the task's status and hold, the due step and who takes it, the base it read
them on and a newer base a later record names, the job of the task at work, and the board
server's last look that saw the task's pull request, with no fetch, no git and no call to the
forge. The step and who takes it come from the newest base on record whose tree the record
keeps, never from a wake: a wake's step can be out of date (the plan's decision 23).

The case calls the command line in this process, on a workspace in the test's own folder, with no
`git` and no `gh` on the `PATH` while the answer is read.
"""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.git import ModelGit
from fakes.records import MOMENT
from lem.app.owner import forge
from lem.app.sessions import acts, log
from lem.cli import lazy
from lem.model.landing import merge_gap
from lem.model.task import span_forms, spans
from lem.records.landing.propose import GapRound, MergeRead
from lem.store import tasks
from unit.board.duties.world import opened
from unit.landing.worlds import CHECKED
from unit.owner.looked import TIP, proposed
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.app.sessions.here import Here
    from lem.records.record import Record

SLUG = "export-notes"
READ_AT = MOMENT + timedelta(minutes=30)
GAP_AT = MOMENT + timedelta(minutes=35)
WOKEN_AT = MOMENT + timedelta(minutes=40)
ENDED_AT = MOMENT + timedelta(minutes=50)
# The last look that saw the task's pull request, and the workspace's last look after it, which
# did not list the task.
SEEN_AT = MOMENT + timedelta(minutes=55)
LOOKED_AT = MOMENT + timedelta(minutes=58)


def commits(here: Here) -> dict[str, str]:
    """Origin's commits `b2` and `d4` of `main`, each with a tree of its own."""
    git = here.ports.git
    assert isinstance(git, ModelGit)
    found: dict[str, str] = {}
    parents: tuple[str, ...] = ()
    for name in ("b2", "d4"):
        sha = git.store({"notes.md": name.encode()}, parents, name)
        found[name] = sha
        parents = (sha,)
    return found


class Answer(msgspec.Struct, frozen=True, kw_only=True):
    """The keys of the answer's `result` that the case reads."""

    status: str
    hold: str | None = None
    step: str
    actor: str | None = None
    base: dict[str, str] | None = None
    moved: dict[str, str] | None = None
    job: dict[str, str | None] | None
    looked: dict[str, str | int]


class Printed(msgspec.Struct, frozen=True, kw_only=True):
    """The envelope the command printed: its result, its line for the owner, and what comes
    next."""

    ok: bool
    result: Answer
    say: str | None = None
    following: dict[str, str] = msgspec.field(name="next")


def answer(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    paths: tuple[Path, Path],
) -> Printed:
    """`lem --repo CHECKOUT land next SLUG --record` in this process, with no `git` and no `gh`
    to run: the envelope it printed, after a check that it ended with exit 0."""
    checkout, empty = paths
    with monkeypatch.context() as patched:
        patched.setenv("PATH", str(empty))
        argv = ["--repo", str(checkout), "land", "next", SLUG, "--record"]
        code = lazy.main(argv)
    out, err = capsys.readouterr()
    assert code == 0, err
    return msgspec.json.decode(out, type=Printed)


def builder_ended(found: Record) -> Record:
    """The end of the span of the gap's builder, which committed nothing."""
    at = spans.open_at(found.task.spans, "builder", merge_gap.BUILDER)
    assert at is not None
    return spans.closed(found, at, ENDED_AT)


def test_the_answer_reads_the_step_on_the_base_whose_tree_is_on_record_and_names_a_newer_wake(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Criterion 8, in the plan's decision 23: `export-notes`, a careful change, is open on its
    tip, and the merge agent's read on `b2` named a gap that a builder closes. While the builder
    works, the answer names it as the job and the session waits. A wake of the session on `d4`
    (as Lem 0.4.31's server sent it for the gap) is on record; then the builder ends with no
    commit, so the merge is the owner's. The answer reads that step and its taker on `b2`, the
    base whose tree the record keeps, names `d4` as a newer base from the wake, sends the
    session to `lem land next`, which reads the base as it is now, and gives the last look that
    saw the pull request, not the workspace's later look."""
    here = here_of(tmp_path / "checkout")
    shas = commits(here)
    empty = tmp_path / "no-tools"
    empty.mkdir()
    paths = (here.where.checkout, empty)
    base = shas["b2"]
    git = here.ports.git
    read = MergeRead(
        tip=TIP,
        base=base,
        base_tree=git.tree(here.where.checkout, base),
        verdict="call",
        why="Verdict: call.",
        gap="a case for an empty note is missing",
        at=READ_AT,
    )
    opened(
        here,
        SLUG,
        proposed=replace(proposed(), base=base, careful=True),
        checked=replace(CHECKED, tip=TIP, base=base),
        reads=(read,),
    )
    state = here.where.state
    gap = GapRound(tip=TIP, gap=read.gap or "", at=GAP_AT)
    revision = tasks.read(state, SLUG).revision
    tasks.update(
        state, SLUG, lambda found: merge_gap.begun(found, gap_round=gap), revision
    )
    seen = forge.Seen(head=TIP, mergeable="MERGEABLE", looked=SEEN_AT)
    look = forge.Look(looked=LOOKED_AT, seen={SLUG: seen})
    (state / forge.LOOK).write_bytes(msgspec.json.encode(look))

    working = answer(capsys, monkeypatch, paths)
    at_work = working.result
    assert (at_work.status, at_work.hold) == ("open", None)
    assert at_work.job is not None
    assert (at_work.job["kind"], at_work.job["name"]) == (
        "builder",
        span_forms.GAP_JOB,
    )
    assert working.following["do"] == "wait"

    wake = acts.Wake(
        at=WOKEN_AT, session="pane-1", why="refused", head=TIP, base=shas["d4"]
    )
    log.append(here.folder(SLUG), wake)
    revision = tasks.read(state, SLUG).revision
    tasks.update(state, SLUG, builder_ended, revision)

    found = answer(capsys, monkeypatch, paths)
    stands = found.result
    assert stands.job is None
    assert (stands.step, stands.actor) == ("merge", "owner")
    assert stands.base is not None
    assert (stands.base["base"], stands.base["source"]) == (base, "merge read")
    assert stands.moved is not None
    assert (stands.moved["base"], stands.moved["source"]) == (shas["d4"], "wake")
    assert found.following["command"] == f"lem land next {SLUG}"
    looked = msgspec.convert(stands.looked["at"], datetime)
    assert (looked, stands.looked["of"]) == (SEEN_AT, "pull")
    assert found.say is not None
    assert shas["d4"][:7] in found.say
