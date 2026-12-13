"""The merge line end to end (C046 of the merged list): two tasks of one repository, each with
its pull request and the merge agent's read, then a teammate's commit on the base. The owner
approves both, in the order that the slugs do not give; each runs its checks again on the
rebased change, one at a time, and merges in the order of his approvals. His own word on the
task behind the front, while the front's run goes, is refused with `front` and merges nothing.

The ports are the skeleton's (`journeys/test_skeleton.py`): real git and `LocalForge` over the
test's origin. The clock runs two seconds ahead from the second approval on, so that the two
approvals never fall in one second of a record's moment, where the slug decides the order.
"""

import json
import os
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from fakes.owner_turns import SAID, Session
from fakes.repo import run_git
from journeys.test_skeleton import (
    JOURNEY,
    SUBJECT,
    World,
    built,
    due,
    lem,
    made,
    teammate,
)
from lem.app.landing.propose_picture import MARK, lems
from lem.cli import lazy
from lem.kernel import clock
from lem.model.landing.propose_runs import SHORT

if TYPE_CHECKING:
    import pytest

    from journeys.test_skeleton import Envelope

# The task the owner approves first; its slug sorts after the skeleton's own.
FIRST = "the-approved-first"


def proposed(
    capsys: pytest.CaptureFixture[str], task: World, *, notes: bool = False
) -> None:
    """The task's journey up to its merge: its pull request and the merge agent's read, with a
    file of its own beside the skeleton's change, so that the two merges differ; with `notes`,
    the notes of the pull request in the task's folder before its first page, where the session
    keeps them (`stages/land.md`) and the server's run of the front proposes with them again."""
    for verb, step in JOURNEY:
        if verb == "merge":
            break
        if step is teammate:
            continue
        if step is built:
            path = task.worktree / f"{task.slug}.md"
            path.write_text(task.slug)
            run_git(task.worktree, "add", path.name)
            if notes:
                (task.task_folder / "notes.md").write_text("none\n")
        envelope = step(capsys, task)
        assert envelope["ok"], envelope


def tip(task: World) -> str:
    """The proposed tip of the task's pull request."""
    return task.record()["landing"]["proposed"]["tip"]


def merge(capsys: pytest.CaptureFixture[str], task: World, *more: str) -> Envelope:
    """`lem land merge SLUG --by owner --tip TIP`: the owner's own word for the tip he saw,
    or with `--via server --standing` the server's carrying out of his approval."""
    words = ("--by", "owner", "--tip", tip(task), "--message", SUBJECT, *more)
    return lem(capsys, task.checkout, "land", "merge", task.slug, *words)


def his_merge(
    capsys: pytest.CaptureFixture[str], task: World, monkeypatch: pytest.MonkeyPatch
) -> Envelope:
    """`merge` on the owner's own word, with its proof: the sentence he typed a second after
    now in the session of `task`, given as `--typed` (`fakes.owner_turns`), and that session's
    environment for this call only."""
    talk = Session(
        config=Path(os.environ["CLAUDE_CONFIG_DIR"]), cwd=task.checkout, task=task.slug
    )
    talk.typed(clock.now() + timedelta(seconds=1), SAID)
    with monkeypatch.context() as scoped:
        for name, value in talk.environ().items():
            scoped.setenv(name, value)
        return merge(capsys, task, "--typed", SAID)


def rechecked(
    capsys: pytest.CaptureFixture[str], task: World, base: str, *, stands: bool
) -> None:
    """The task's round on the moved base, from the step after `start` to its merge on his
    standing approval, and the merge's bookkeeping. The step `explainer` copies the page of the
    tip proposed before with no builder when it `stands` for the rebased tip (the base moved in
    a file the change does not touch), and names a builder when it does not (the first task's
    merge brought the same edit of the README, so the second's change no longer holds it)."""
    before = tip(task)
    for verb, step in JOURNEY:
        if verb == "merge":
            break
        if verb is not None and due(capsys, task) == verb:
            envelope = step(capsys, task)
            assert envelope["ok"], envelope
            if verb == "explainer":
                stood = envelope["result"].get("stood")
                assert stood == (before if stands else None), envelope
    found = task.record()["landing"]
    # the pull request keeps one picture comment, of the new tip: the one of the page that
    # stands is edited in place, and a new page's picture replaces it in a new comment
    marker = MARK.format(tip=tip(task), round=found.get("round", 1))
    (picture,) = (one for one in task.forge.notes[found["pull"]["number"]] if lems(one))
    assert picture.body.startswith(marker), picture
    assert (picture.id in task.forge.comment_edits) == stands, task.forge.comment_edits
    assert (found["checked"]["outcome"], found["checked"]["base"]) == ("passed", base)
    assert due(capsys, task) == "merge"
    done = merge(capsys, task, "--via", "server", "--standing")
    assert done["ok"], done
    for verb in ("merged", "clean"):
        assert due(capsys, task) == verb
        ended = lem(capsys, task.checkout, "land", verb, task.slug)
        assert ended["ok"], ended


def test_two_approved_tasks_on_a_moved_base_merge_one_at_a_time_in_the_order_of_his_approvals(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    second = made(tmp_path, monkeypatch)
    first = replace(second, slug=FIRST, told={})
    ahead = timedelta()
    now = clock.now
    monkeypatch.setattr(clock, "now", lambda: now() + ahead)
    proposed(capsys, first)
    proposed(capsys, second)
    moved = first.repo.outside_commit("main", {"order.md": b"a teammate's base\n"})
    # his word on each, first then second, refused for the moved base and kept as his approval
    for task in (first, second):
        refused = his_merge(capsys, task, monkeypatch)
        assert refused["refusal"]["code"] == "base", refused
        assert task.record()["landing"]["standing"]["tip"] == tip(task)
        ahead = timedelta(seconds=2)
    assert (due(capsys, first), due(capsys, second)) == ("start", "wait")
    assert lem(capsys, first.checkout, "land", "start", FIRST)["ok"]
    # while the first's run holds the front, his own word on the second merges nothing
    behind = his_merge(capsys, second, monkeypatch)
    assert behind["refusal"]["code"] == "front", behind
    assert FIRST in behind["refusal"]["why"], behind
    assert second.record()["landing"].get("intent") is None
    assert not first.forge.merge_calls
    assert first.repo.head_of("main") == moved
    rechecked(capsys, first, moved, stands=True)
    numbers = {
        task.slug: task.record()["landing"]["pull"]["number"]
        for task in (first, second)
    }
    assert [number for number, _ in first.forge.merge_calls] == [numbers[FIRST]]
    after_first = first.repo.head_of("main")
    assert after_first is not None
    assert after_first != moved
    assert due(capsys, second) == "start"
    assert lem(capsys, second.checkout, "land", "start", second.slug)["ok"]
    rechecked(capsys, second, after_first, stands=False)
    merged = [number for number, _ in first.forge.merge_calls]
    assert merged == [numbers[FIRST], numbers[second.slug]]
    for task in (first, second):
        found = task.record()
        assert (found["task"]["status"], found["landing"]["merged"]["by"]) == (
            "landed",
            "owner",
        )
        assert run_git(first.repo.origin, "show", f"main:{task.slug}.md") == task.slug


def test_the_board_servers_run_takes_the_front_through_a_clean_rebase_and_merges_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Criterion 1 of `docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`: the
    owner approved the task's tip, and a teammate's commit moves the base under it. The board's
    run of the front (`lem land run SLUG --front`, the process its front duty starts) rebases
    it, runs the checks once on the new base, keeps the merge page, pushes the new tip and
    proposes it, with no stop line; the merge agent reads nothing again, the pull request says
    that Lem rebased it, and the server merges it under his approval."""
    task = made(tmp_path, monkeypatch)
    proposed(capsys, task, notes=True)
    before = tip(task)
    old = task.record()["landing"]["proposed"]["base"]
    reads = len(task.record()["landing"]["reads"])
    moved = task.repo.outside_commit("main", {"order.md": b"a teammate's base\n"})
    refused = his_merge(capsys, task, monkeypatch)
    assert refused["refusal"]["code"] == "base", refused
    assert due(capsys, task) == "start"
    # the run the board's front duty starts as a process of its own
    code = lazy.main(
        ["--repo", str(task.checkout), "land", "run", task.slug, "--front"]
    )
    told = capsys.readouterr()
    assert code == 0, told.err
    ran = json.loads(told.out)
    steps = ["start", "base", "checks", "explainer", "propose"]
    assert ran["result"]["ran"] == steps, ran
    found = task.record()
    landing = found["landing"]
    after = tip(task)
    assert after != before
    assert (landing["proposed"]["base"], landing["pushed"]) == (moved, after)
    assert (landing["checked"]["outcome"], landing["checked"]["base"]) == (
        "passed",
        moved,
    )
    number = landing["pull"]["number"]
    # the new tip is pushed to the task's own branch, which the pull request shows
    assert task.forge.fresh(task.forge.pulls[number]).head == after
    # the checks ran once in the round the run started
    began = landing["started"]["at"]
    ends = [
        one
        for one in found["journal"]
        if one.get("kind") == "check-end" and one["at"] >= began
    ]
    assert len(ends) == 1, ends
    # no fresh read of the merge agent: a read after the run is one carried over the rebase
    assert all(one.get("carried_from") for one in landing["reads"][reads:])
    # the pull request says that Lem rebased it, from the base of its proposal before onto the
    # new one: one line of its body names both
    body = task.forge.bodies[number].splitlines()
    assert any(old[:SHORT] in line and moved[:SHORT] in line for line in body), body
    assert due(capsys, task) == "merge"
    done = merge(capsys, task, "--via", "server", "--standing")
    assert done["ok"], done
    assert task.forge.merge_calls == [(number, after)]
