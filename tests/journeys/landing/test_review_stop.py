"""The stop after review rounds that keep leaving a must-fix, on a real repository and
`LocalForge` (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, tasks 2, 4 and 5; criteria 1, 4,
6 and 7): the path of PR 242, where round 1 leaves 11 must-fix, round 2 leaves 9, the landing starts
over, and round 1 of the new landing leaves 2. The record of that round stops the task: no fix,
round or other step of its landing is due, a move but a drop is refused, and the board's list of
what waits shows the stop. The owner's "repair once more" gives one fix and one more round,
whose must-fix stops the task again at round 4. On the same path, his "merge with the findings
filed" (task 5, criterion 7) files the 2 open must-fix as backlog items, pushes them, and the
proposal says not green and names each item; his answer is his approval, which waits for the
merge agent's read, the board's server merges it in his name once that read says merge, and
both items are on `main` after it. The rule's other inputs, and the other answers, are unit
cases (`tests/unit/landing/test_review_stop.py`, `tests/unit/landing/test_stop_answer.py`,
`tests/unit/landing/test_stop_merge.py`)."""

import json
import os
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes.owner_turns import Session
from fakes.repo import run_git
from journeys.agent import ok, refused
from journeys.board import Board
from journeys.test_skeleton import (
    BRANCH,
    REVIEW,
    SLUG,
    SUBJECT,
    explained,
    made,
    under,
    upto,
)
from lem.kernel import clock

if TYPE_CHECKING:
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


def he_typed(
    world: World, monkeypatch: pytest.MonkeyPatch, words: str
) -> tuple[str, str]:
    """The owner's `words`, typed in the task's session a second after now, which the answer
    gives as the proof of his word (`--typed`;
    docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md, criterion 6)."""
    config = Path(os.environ["CLAUDE_CONFIG_DIR"])
    talk = Session(config=config, cwd=world.checkout, task=SLUG)
    talk.typed(clock.now() + timedelta(seconds=1), words)
    for name, value in talk.environ().items():
        monkeypatch.setenv(name, value)
    return ("--typed", words)


def reviewed(
    capsys: Capsys, world: World, must_fix: int, *, kind: str = "round"
) -> Envelope:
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
        "kind": kind,
        "ran": []
        if kind == "read"
        else [{"name": "claude", "why": "the project's one profile"}],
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


def still_due(capsys: Capsys, world: World) -> None:
    """A fresh session can recover Repair, and an empty commit cannot start the review."""
    resumed = ok(capsys, world, "land", "next", SLUG)
    assert resumed["result"]["step"] == "review-fix"
    assert resumed["next"]["job"] == "the fix of a review's findings"
    assert refused(capsys, world, "land", "read", SLUG)["code"] == "not-due"
    run_git(world.worktree, "commit", "--quiet", "--allow-empty", "-m", "chore: empty")
    assert due(capsys, world)["step"] == "review-fix"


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
    repaired = ok(capsys, world, *answer, *he_typed(world, monkeypatch, "repair"))
    assert repaired["say"].startswith("The owner answered repair once more at round 3")
    assert "hold" not in world.record()["task"]
    still_due(capsys, world)
    fixed(capsys, world, "the third fix")
    reviewed(capsys, world, 1)
    again = world.record()["task"]["hold"]
    assert (again["kind"], again["why"]) == ("blocked", ROUND_4)
    assert due(capsys, world)["step"] == "wait"
    # a late answer to round 3 answers nothing
    late = he_typed(world, monkeypatch, "repair")
    assert refused(capsys, world, *answer, *late)["code"] == "stale"
    assert world.record()["task"]["hold"] == again


ITEMS = (
    "docs/backlog/the-readme-misses-part-1.md",
    "docs/backlog/the-readme-misses-part-2.md",
)


def stopped_at_round_3(capsys: Capsys, world: World) -> None:
    """The path of PR 242 up to the stop: 11 and 9 must-fix, a start over, then 2."""
    upto(capsys, world, "read")
    reviewed(capsys, world, 11)
    fixed(capsys, world, "the first fix")
    reviewed(capsys, world, 9)
    why = "the owner starts the landing over"
    ok(capsys, world, "task", "move", SLUG, "ready", "--start-over", why)
    while (verb := due(capsys, world)["step"]) != "read":
        ok(capsys, world, "land", verb, SLUG)
    reviewed(capsys, world, 2, kind="read")
    assert world.record()["task"]["hold"]["why"] == WHY


def test_criterion_7_merge_with_the_findings_filed_lands_each_must_fix_as_an_item_on_main(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    stopped_at_round_3(capsys, world)
    words = he_typed(world, monkeypatch, "merge with the findings filed")
    answered = ok(
        capsys, world, "land", "answer", SLUG, "--round", "3", "merge", *words
    )
    assert answered["say"].startswith(
        "The owner answered merge with the findings filed at round 3: its 2 must-fix are "
        "backlog items on "
    )
    assert "hold" not in world.record()["task"]
    pushed = world.record()["landing"]["pushed"]
    assert world.repo.head_of(BRANCH) == pushed
    assert run_git(world.worktree, "rev-parse", "HEAD") == pushed
    # the checks and the review cover the commit of the items: make its explainer
    assert due(capsys, world)["step"] == "explainer"
    assert explained(capsys, world)["ok"] is True
    assert due(capsys, world)["step"] == "propose"
    notes = world.written("notes.md", "none\n")
    proposal = ok(
        capsys, world, "land", "propose", SLUG, "--title", SUBJECT, "--notes", notes
    )["result"]
    chose = (
        "the owner chose to merge with the 2 must-fix of review round 3 open, each filed "
        f"as a backlog item: `{ITEMS[0]}`, `{ITEMS[1]}`"
    )
    assert (proposal["green"], proposal["reasons"]) == (False, [chose])
    assert world.forge.bodies[1].startswith(f"**Not green.**\n\n- {chose}\n")
    filed = under(world.details(), "## Filed in the backlog")
    assert all(any(f"`{path}`" in line for line in filed) for path in ITEMS)
    standing = world.record()["landing"]["standing"]
    assert (standing["tip"], standing["by_act"]) == (pushed, "stop-answer")
    # his approval waits for the merge agent's read, whose brief names his answer and items
    assert due(capsys, world)["step"] == "merge-review"
    told = ok(capsys, world, "land", "merge-review", SLUG)["result"]
    brief = Path(told["brief"]).read_text()
    facts = json.loads(brief.split("```json\n")[1].split("\n```")[0])
    accepted = facts["stop_answer"]["must_fix"]
    assert [one["path"] for one in accepted] == list(ITEMS)
    # the read says merge: the board's server merges it in his name
    reply = world.written(
        "reply.md", "Verdict: merge. The two must-fix are the items he accepted.\n"
    )
    pinned = ("--tip", told["tip"], "--base", told["base"])
    words = ("--file", reply, *pinned, "--dispatch", str(told["dispatch"]))
    ok(capsys, world, "land", "merge-review", SLUG, *words)
    merge = due(capsys, world)
    assert merge["step"] == "merge"
    assert f"lem land merge {SLUG} --by owner --via server --standing" in merge["why"]
    ok(
        capsys,
        world,
        "land",
        "merge",
        SLUG,
        "--by",
        "owner",
        "--via",
        "server",
        "--standing",
        "--message",
        SUBJECT,
    )
    ok(capsys, world, "land", "merged", SLUG)
    assert world.record()["task"]["status"] == "landed"
    for path in ITEMS:
        text = run_git(world.repo.origin, "show", f"main:{path}")
        assert text.startswith("---\nworth: later\nwhere: README.md\n")
