"""The stop after review rounds that keep leaving a must-fix, on a real repository and
`LocalForge` (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, tasks 2 and 4; criteria 1, 4 and
6): the path of PR 242, where round 1 leaves 11 must-fix, round 2 leaves 9, the landing starts
over, and round 1 of the new landing leaves 2. The record of that round stops the task: no fix,
round or other step of its landing is due, a move but a drop is refused, and the board's list of
what waits shows the stop. The owner's "repair once more" gives one fix and one more round,
whose must-fix stops the task again at round 4. The rule's other inputs, and the other answers,
are unit cases (`tests/unit/landing/test_review_stop.py`,
`tests/unit/landing/test_stop_answer.py`)."""

from typing import TYPE_CHECKING

import pytest

from fakes.repo import run_git
from journeys.agent import ok, refused
from journeys.test_hard_paths import Board
from journeys.test_skeleton import REVIEW, SLUG, made, upto

if TYPE_CHECKING:
    from pathlib import Path

    from journeys.test_skeleton import Envelope, World

type Capsys = pytest.CaptureFixture[str]

WHY = (
    "the review stopped the task at round 3, after 3 rounds in a row with a must-fix: "
    "11, 9, 2"
)
ROUND_4 = (
    "the review stopped the task at round 4, after 4 rounds in a row with a must-fix: "
    "11, 9, 2, 1"
)


def reviewed(capsys: Capsys, world: World, must_fix: int) -> Envelope:
    """The review round that is due, recorded with `must_fix` must-fix of the README."""
    told = ok(capsys, world, "land", "read", SLUG)["result"]
    must = [
        {
            "where": "README.md",
            "title": f"the README misses part {place}",
            "what": f"README.md has no part {place}",
        }
        for place in range(1, must_fix + 1)
    ]
    said = {
        **REVIEW,
        "kind": "round",
        "ran": [{"name": "claude", "why": "the project's one profile"}],
        "attempt": told["attempt"],
        "tip": told["tip"],
        "must_fix": must_fix,
        "must": must,
        "outside": [],
    }
    record = world.written(f"review-{told['attempt']}.json", said)
    return ok(capsys, world, "land", "read", SLUG, "--record", record)


def fixed(capsys: Capsys, world: World, words: str) -> None:
    """A builder's fix of the must-fix, and the checks of its tip."""
    (world.worktree / "README.md").write_text(f"The README says receive.\n\n{words}\n")
    run_git(world.worktree, "commit", "--quiet", "-am", f"fix: {words}")
    ok(capsys, world, "land", "checks", SLUG)


def due(capsys: Capsys, world: World) -> dict[str, str]:
    """What `lem land next` says is due."""
    return ok(capsys, world, "land", "next", SLUG)["result"]


def test_criterion_1_the_third_round_in_a_row_stops_the_task_after_a_start_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "read")
    reviewed(capsys, world, 11)
    assert due(capsys, world)["step"] == "read"
    fixed(capsys, world, "the first fix")
    reviewed(capsys, world, 9)
    assert due(capsys, world)["step"] != "read"
    why = "the owner starts the landing over"
    ok(capsys, world, "task", "move", SLUG, "ready", "--start-over", why)
    ran = []
    while (verb := due(capsys, world)["step"]) != "read":
        ok(capsys, world, "land", verb, SLUG)
        ran.append(verb)
    assert ran[0] == "start"

    stopped = reviewed(capsys, world, 2)
    hold = world.record()["task"]["hold"]
    assert (hold["kind"], hold["why"]) == ("blocked", WHY)
    assert f"lem land answer {SLUG} --round 3 repair|merge|drop" in hold["fix"]
    assert world.record()["task"]["status"] == "landing"
    assert stopped["say"].startswith(
        f"The landing of {SLUG} waits for the owner: {WHY}."
    )
    told = due(capsys, world)
    assert (told["step"], told["why"]) == ("wait", f"{WHY}; {hold['fix']}")
    # no fix builder's round and no other step of the landing before his answer
    assert refused(capsys, world, "land", "read", SLUG)["code"] == "not-due"
    assert refused(capsys, world, "land", "start", SLUG)["code"] == "not-due"
    moved = refused(capsys, world, "task", "move", SLUG, "planned")
    assert moved["code"] == "review-stop"
    again = ("task", "move", SLUG, "ready", "--start-over", "once more")
    assert refused(capsys, world, *again)["code"] == "review-stop"
    assert world.record()["task"]["hold"] == hold
    # the stop's command changes nothing while its hold is on the task
    ok(capsys, world, "land", "stop", SLUG)
    assert world.record()["task"]["hold"] == hold

    board = Board(world)
    waits = board.client.get(f"{board.base}/waits")
    assert waits.status_code == 200
    assert WHY in waits.text

    # criterion 6: his repair once more gives one fix and one more round, whose must-fix
    # stops the task again with the run one round longer
    answer = ("land", "answer", SLUG, "--round", "3", "repair")
    repaired = ok(capsys, world, *answer)
    assert repaired["say"].startswith("The owner answered repair once more at round 3")
    assert "hold" not in world.record()["task"]
    assert due(capsys, world)["step"] == "read"
    fixed(capsys, world, "the third fix")
    reviewed(capsys, world, 1)
    again = world.record()["task"]["hold"]
    assert (again["kind"], again["why"]) == ("blocked", ROUND_4)
    assert due(capsys, world)["step"] == "wait"
    # a late answer to round 3 answers nothing
    assert refused(capsys, world, *answer)["code"] == "stale"
    assert world.record()["task"]["hold"] == again
