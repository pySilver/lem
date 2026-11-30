"""The gap round on a real repository and `LocalForge` (`model/landing/merge_gap.py`): the merge
agent names a gap a builder can close, `lem land gap` writes the task's one round, starts its
builder's span and names the builder with the read's own review file, the session waits and
"Waits for you" lists nothing while the builder works, the builder's commit moves the tip, the
session runs the new round's start before it ends the builder's span, with nothing in "Waits for
you" on either side of it, the new round runs its checks and its review, and a fresh merge agent,
whose brief gives the gap round, reads the new tip and merges it, with no wait for the owner on
the way. The world is `tests/journeys/test_skeleton.py`'s, with `careful = "agent"` in its
settings: a gap goes to a builder only in a careful change there. The skeleton's task is not
careful, so the journey marks the proposal careful on the record before the merge agent's read,
as `tests/journeys/landing/test_what_merged.py` does."""

from pathlib import Path
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec.structs import replace

from fakes.repo import run_git
from journeys.landing.test_merge import answered, due, landing, read
from journeys.test_skeleton import (
    MERGE,
    SLUG,
    brief,
    command,
    due_read,
    made,
    proposal,
    review,
    upto,
)
from lem.model.task.span_forms import GAP_JOB
from lem.records.landing.record import Landing
from lem.store import places, tasks

if TYPE_CHECKING:
    import pytest

    from journeys.landing.test_merge import Capsys
    from journeys.test_skeleton import World
    from lem.records.record import Record

GAP = "No line of NOTES.md says what changed; add one that says receive."
GAP_REPLY = f"Verdict: call.\nGap: {GAP}\n\nThe change does what its criterion says.\n"
GAP_STEP = command("land", "gap", "SLUG")
BUILDER_END = command("task", "span", "SLUG", "builder", "end", "--job", GAP_JOB)
WAITING = command("waiting")


def careful_agent(world: World) -> None:
    """The settings' `careful = "agent"`, in the main checkout."""
    settings = world.checkout / ".lem" / "settings.toml"
    settings.write_text(
        settings.read_text().replace(
            'land = "agent"', 'land = "agent"\ncareful = "agent"'
        )
    )


def marked_careful(world: World) -> None:
    """The proposal on record marked careful, as a careful request of the standard track
    carries it."""
    state = places.state_of(world.checkout)

    def careful(found: Record) -> Record:
        shown = found.landing or Landing()
        proposed = shown.proposed
        assert proposed is not None
        return replace(
            found, landing=replace(shown, proposed=replace(proposed, careful=True))
        )

    tasks.update(state, SLUG, careful, tasks.read(state, SLUG).revision)


def built(world: World) -> None:
    """The builder's commit for the gap, on the task's branch."""
    (world.worktree / "CHANGES.md").write_text("The README says receive.\n")
    run_git(world.worktree, "add", "CHANGES.md")
    run_git(world.worktree, "commit", "--quiet", "--message", "docs: say what changed")


def facts_of(path: str) -> dict[str, Any]:
    """The facts of the merge agent's brief at `path`, the JSON block under its first line."""
    text = Path(path).read_text()
    block = text.split("```json\n", 1)[1].split("\n```", 1)[0]
    return msgspec.json.decode(block)


def briefed_round(capsys: Capsys, world: World, gapped_tip: str) -> None:
    """The fresh merge agent's brief of the new tip gives the gap round named at
    `gapped_tip`."""
    fresh = brief(capsys, world)
    assert fresh["ok"], fresh
    facts = facts_of(fresh["result"]["brief"])
    assert (facts["gap_round"]["tip"], facts["gap_round"]["gap"]) == (gapped_tip, GAP)
    assert facts["tip"] != gapped_tip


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
    careful_agent(world)
    upto(capsys, world, "merge-review")
    marked_careful(world)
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
    own = landing(world)["reads"][-1]["review"]
    assert own.startswith("merge-review-")
    review_file = str(world.task_folder / own)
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
    assert WAITING(capsys, world)["result"]["count"] == 0
    assert due(capsys, world)["step"] == "start"
    assert command("land", "start", "SLUG")(capsys, world)["ok"]
    assert WAITING(capsys, world)["result"]["count"] == 0
    assert BUILDER_END(capsys, world)["ok"]
    ran = again(capsys, world)
    assert "start" not in ran
    assert "read" in ran
    assert landing(world)["proposed"]["tip"] != proposed_tip
    assert landing(world)["gap_round"] == kept

    briefed_round(capsys, world, proposed_tip)
    merged = answered(capsys, world, "Verdict: merge. The new line says what changed.")
    assert merged["ok"], merged
    assert due(capsys, world)["step"] == "merge"
    assert merged["next"]["command"].startswith(f"lem land merge {slug} --by merger")
    done = MERGE(capsys, world)
    assert done["ok"], done
    assert len(world.forge.merge_calls) == 1
