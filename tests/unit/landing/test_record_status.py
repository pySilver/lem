"""Where a landing stands, from the task's record alone: `lem land next SLUG --record`
(`app/landing/next_record.py`; criterion 8 of
`docs/plans/2026-12-12-server-wakes-only-for-a-step-that-can-run.md`, task 2).

The answer names the task's status and hold, the due step and who takes it, the base it read
them on and a newer base a later record names, the job of the task at work, and the board
server's last look that saw the task's pull request, with no fetch, no git and no call to the
forge. The step and who takes it come from the newest base on record whose tree the record
keeps, never from a wake: a wake's step can be out of date (the plan's decision 23).

The cases after the first take the inputs of review 1's must-fixes: a hold that only the owner
clears names his word as needed; his stop of the checks is a wait for his next word, not a repair
of the session's; the forge's conflict at the proposed tip blocks the task and gives the session
the conflict's steps; and the refusal of the proposed tip's merge is in the answer.

The cases call the command line in this process, on a workspace in the test's own folder, with no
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
from lem.model.landing import merge_gap, review_run, review_stop
from lem.model.task import span_forms, spans
from lem.records.journal.landing import CheckEnd
from lem.records.landing.merge import Refused
from lem.records.landing.propose import GapRound, MergeRead
from lem.store import tasks
from unit.board.duties.world import looked, opened
from unit.landing.worlds import BASED, CHECKED, STARTED, task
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
    conflict: bool | None = None
    refused: dict[str, str] | None = None
    owner: bool | None = None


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


def bare(tmp_path: Path) -> tuple[Here, tuple[Path, Path]]:
    """A workspace in the test's folder, and the folder with no tools that the answer runs
    with."""
    here = here_of(tmp_path / "checkout")
    empty = tmp_path / "no-tools"
    empty.mkdir()
    return here, (here.where.checkout, empty)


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


def test_a_hold_that_only_the_owner_clears_names_his_word_as_needed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Review 1, must-fix 1: the review stopped `export-notes` at round 3, a `Blocked` hold
    that only the owner's answer clears. The answer says that a word of his is needed."""
    here, paths = bare(tmp_path)
    opened(here, SLUG, proposed=proposed())
    stop = review_run.Stop(round=3, counts=(1, 1, 1))
    hold = review_stop.hold_of(SLUG, stop, READ_AT)
    state = here.where.state
    revision = tasks.read(state, SLUG).revision
    tasks.update(
        state,
        SLUG,
        lambda found: replace(found, task=replace(found.task, hold=hold)),
        revision,
    )

    found = answer(capsys, monkeypatch, paths)

    assert (found.result.hold, found.result.owner) == ("blocked", True)


def test_the_owners_stop_of_the_checks_waits_for_his_word(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Review 1, must-fix 2: the owner said "stop the checks" on the tip of `export-notes`,
    whose landing prepares. The session waits for his next word and repairs nothing, and a
    word of his is needed."""
    here, paths = bare(tmp_path)
    made = task("landing", phase="preparing", started=STARTED, based=BASED)
    end = CheckEnd(at=READ_AT, outcome="stopped", say="the owner stopped it", tip=TIP)
    record = replace(made, task=replace(made.task, slug=SLUG), journal=(end,))
    tasks.create(here.where.state, record)

    found = answer(capsys, monkeypatch, paths)

    assert found.result.job is None
    assert (found.following["do"], found.result.owner) == ("wait", True)


def test_the_forges_conflict_at_the_proposed_tip_blocks_the_task(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Review 1, must-fix 3: the forge's last look calls the pull request of `export-notes`
    conflicting at its proposed tip. The answer names the conflict, and the session's next step
    is the conflict's, not a wait for the server's merge."""
    here, paths = bare(tmp_path)
    opened(here, SLUG, proposed=proposed())
    looked(here, SLUG, forge.CONFLICTING)

    found = answer(capsys, monkeypatch, paths)

    assert found.result.conflict is True
    assert found.following["command"] == f"lem land start {SLUG} --conflicting"


def test_the_refusal_of_the_proposed_tips_merge_is_in_the_answer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Review 1, must-fix 4: GitHub refused the merge agent's merge of the proposed tip of
    `export-notes` for a rule. The answer carries the refusal, which the session gives the
    owner by step 8 of `stages/land.md`."""
    here, paths = bare(tmp_path)
    refused = Refused(
        tip=TIP,
        source="github",
        kind="rule",
        line="a required review is missing",
        by="merger",
        at=READ_AT,
    )
    opened(here, SLUG, proposed=proposed(), refused=refused)

    found = answer(capsys, monkeypatch, paths)

    assert found.result.refused is not None
    assert (found.result.refused["source"], found.result.refused["kind"]) == (
        "github",
        "rule",
    )
