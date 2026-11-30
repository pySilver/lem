"""The gap round on a real repository and `LocalForge` (`model/landing/merge_gap.py`): the merge
agent names a gap a builder can close, `lem land gap` writes the task's one round, starts its
builder's span and names the builder, the session waits and "Waits for you" lists nothing while
the builder works, the builder's commit moves the tip, the new round runs its checks and its review, and a
fresh merge agent's read of the new tip merges it, with no wait for the owner on the way. The
world is `tests/journeys/test_skeleton.py`'s."""

from typing import TYPE_CHECKING

from fakes.repo import run_git
from journeys.landing.test_merge import answered, due, landing, read
from journeys.test_skeleton import (
    MERGE,
    brief,
    command,
    due_read,
    made,
    proposal,
    review,
    upto,
)
from lem.model.task.span_forms import GAP_JOB

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from journeys.landing.test_merge import Capsys
    from journeys.test_skeleton import World

GAP = "No line of NOTES.md says what changed; add one that says receive."
GAP_REPLY = f"Verdict: call.\nGap: {GAP}\n\nThe change does what its criterion says.\n"
GAP_STEP = command("land", "gap", "SLUG")
BUILDER_END = command("task", "span", "SLUG", "builder", "end", "--job", GAP_JOB)
WAITING = command("waiting")


def built(world: World) -> None:
    """The builder's commit for the gap, on the task's branch."""
    (world.worktree / "CHANGES.md").write_text("The README says receive.\n")
    run_git(world.worktree, "add", "CHANGES.md")
    run_git(world.worktree, "commit", "--quiet", "--message", "docs: say what changed")


def again(capsys: Capsys, world: World) -> list[str]:
    """Each step `lem land next` names, run up to the merge agent's read of the new tip."""
    ran: list[str] = []
    while (step := due(capsys, world)["step"]) != "merge-review":
        assert len(ran) < 10, ran
        ran.append(step)
        if step == "read":
            assert due_read(capsys, world)["ok"], ran
            outcome = review(capsys, world)
        elif step == "propose":
            outcome = proposal(capsys, world)
        else:
            outcome = command("land", step, "SLUG")(capsys, world)
        assert outcome["ok"], (ran, outcome)
    return ran


def test_a_gap_goes_to_one_builder_and_a_fresh_merge_agent_merges_the_new_tip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge-review")
    first = read(capsys, world, GAP_REPLY)
    assert first["ok"], first
    assert (first["result"]["verdict"], first["result"]["gap"]) == ("call", GAP)
    slug = world.record()["task"]["slug"]
    assert (first["next"]["do"], first["next"]["command"]) == (
        "run",
        f"lem land gap {slug}",
    )
    assert GAP in first["next"]["why"]
    told = due(capsys, world)
    assert (told["step"], told["do"]) == ("gap", "run")
    proposed_tip = landing(world)["proposed"]["tip"]

    gapped = GAP_STEP(capsys, world)
    assert gapped["ok"], gapped
    review_file = str(world.task_folder / "merge-review.md")
    assert gapped["next"]["do"] == "spawn"
    assert (gapped["next"]["job"], gapped["next"]["command"]) == (
        "gap",
        f"lem land next {slug}",
    )
    assert gapped["next"]["paths"] == [review_file]
    assert GAP in gapped["next"]["why"]
    kept = landing(world)["gap_round"]
    assert (kept["tip"], kept["gap"]) == (proposed_tip, GAP)
    assert GAP_STEP(capsys, world)["refusal"]["code"] == "not-due"
    works = due(capsys, world)
    assert (works["step"], works["do"]) == ("wait", "wait")
    assert WAITING(capsys, world)["result"]["count"] == 0

    built(world)
    assert BUILDER_END(capsys, world)["ok"]
    ran = again(capsys, world)
    assert ran[0] == "start"
    assert "read" in ran
    assert landing(world)["proposed"]["tip"] != proposed_tip
    assert landing(world)["gap_round"] == kept

    assert brief(capsys, world)["ok"]
    merged = answered(capsys, world, "Verdict: merge. The new line says what changed.")
    assert merged["ok"], merged
    assert due(capsys, world)["step"] == "merge"
    assert merged["next"]["command"].startswith(f"lem land merge {slug} --by merger")
    done = MERGE(capsys, world)
    assert done["ok"], done
    assert len(world.forge.merge_calls) == 1
