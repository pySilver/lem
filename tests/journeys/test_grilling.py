"""The grilling of the criteria on the standard track, end to end through the commands a task's
session, its grilling agents, its lead and the landing run: the criteria of the interview, the
grilling of two agents that start at the same moment as the skip of the personas' read, one
obstacle that the owner's page shows, his yes, the lead that reads the obstacle as a fact of the
shape, and the pull request that shows it.

The world is the one of `tests/journeys/test_standard_track.py`, on a real repository and
`LocalForge`; a `codex` program on the PATH makes the second expert's seat start here.
"""

import os
import stat
from typing import TYPE_CHECKING

from journeys.agent import NO_LOAD, ok, refused
from journeys.test_skeleton import SLUG, made
from journeys.test_standard_track import (
    CRITERIA,
    built,
    merged,
    planned,
    prepared,
    step,
)

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from journeys.test_skeleton import World

    type Capsys = pytest.CaptureFixture[str]

MEANS = "The README is also the PyPI page, so criterion 1 changes what that page shows."
FABLE = f"""obstacle: 1
place: README.md:1
means: {MEANS}

view: One word of README.md changes, with a shell check that greps for it.
"""
OBSTACLE = f"  Criterion 1, at README.md:1: {MEANS}"


def codex_on_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A `codex` program first on the PATH, so that both experts' seats start here."""
    folder = tmp_path / "bin"
    folder.mkdir()
    program = folder / "codex"
    program.write_text("#!/bin/sh\n", encoding="utf-8")
    program.chmod(program.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ.get('PATH', '')}")


def grilled_criteria(capsys: Capsys, world: World) -> dict[str, object]:
    """The interview's criteria in the task's folder, the grilling started first, then the
    read skipped; his yes refused while the agents read; one obstacle, and the end of the
    wait: what the owner's page shows."""
    ok(capsys, world, "task", "open", SLUG, "--ask", "the README says recieve; fix it")
    ok(
        capsys,
        world,
        "task",
        "read",
        SLUG,
        "--type",
        "docs",
        "--why",
        "a word of the README and its check",
        "--track",
        "full",
        "--then",
        "interview",
        "--wait",
        "interview",
    )
    ok(capsys, world, "task", "span", SLUG, "interview", "start")
    ok(capsys, world, "task", "span", SLUG, "interview", "end")
    sheet = world.task_folder / "criteria.md"
    sheet.write_text(CRITERIA + NO_LOAD)
    started = ok(capsys, world, "criteria", "grill", SLUG, "start")["result"]
    seats = [(one["number"], one["name"]) for one in started["seats"]]
    assert seats == [(1, "fable"), (2, "astra")]
    assert started["minutes"] == 8
    ok(capsys, world, "criteria", "skip", SLUG, "yes")
    waits = ok(capsys, world, "waiting")["result"]
    assert SLUG not in str(waits)
    early = refused(capsys, world, "criteria", "approve", SLUG, "--file", str(sheet))
    assert early["code"] == "grilling-open"
    refusal = refused(capsys, world, "criteria", "grill", SLUG, "start")
    assert refusal["code"] == "grilling-begun"
    answers = {"1": FABLE, "2": "no obstacle\n"}
    for number, answer in answers.items():
        path = world.written(f"{number}.md", answer)
        done = ("done", "--seat", number, "--file", path)
        ok(capsys, world, "criteria", "grill", SLUG, *done)
    waited = ok(capsys, world, "criteria", "grill", SLUG, "wait")["result"]
    assert (waited["open"], waited["passed"]) == ([], False)
    page = waited["grilled"]
    assert page["holds"] is False
    return page


def test_an_obstacle_of_the_grilling_reaches_his_page_the_lead_and_the_pull_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    codex_on_path(tmp_path, monkeypatch)
    page = grilled_criteria(capsys, world)
    assert page["checks"] == [
        "Fable (1) read the criteria against the code: 1 obstacle.",
        "Astra (2) read the criteria against the code: no obstacle.",
    ]
    assert page["block"] == (
        f"```text\nFable (1), claude/fable:high\n{OBSTACLE}\n"
        "  Guess: One word of README.md changes, with a shell check that greps for it.\n```"
    )
    waits = ok(capsys, world, "waiting")["result"]
    assert SLUG in str(waits)
    sheet = str(world.task_folder / "criteria.md")
    ok(capsys, world, "criteria", "approve", SLUG, "--file", sheet)
    plan = planned(capsys, world)
    lead = ok(capsys, world, "criteria", "grilled", SLUG, inside=True)["result"]
    assert lead["block"] == page["block"]
    assert lead["checks"] == page["checks"]
    built(capsys, world, plan)
    prepared(capsys, world)
    proposed = step(capsys, world, "propose")
    assert proposed["result"]["green"] is True, proposed
    body = world.forge.bodies[proposed["result"]["pull"]["number"]]
    lines = body.splitlines()
    assert (
        "- the criteria were grilled against the code before the owner's yes:" in lines
    )
    assert f"  {OBSTACLE}" in lines
    assert "  ```text" in lines
    merged(capsys, world)
    assert world.record()["task"]["status"] == "landed"
