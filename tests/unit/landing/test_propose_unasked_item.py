"""`propose` and an item the branch adds with `worth: no` that no earlier step asked Jev about
(`app/landing/propose_jev.py::read`, `model/landing/propose_jev.py::refused`;
`docs/plans/2026-12-06-jev-worth-before-the-last-review.md`, task 2, criterion 5 and plan talk
question 1).

Over the bar, `propose` refuses once, with a fix that names no commit, since none may come after
the last review; the next run passes with the item's score on its line. Under the bar it refuses
nothing. Jev is the `FakeJudge` of the test's ports. The file imports only what the base of the
task has too, so that on that base a case fails by its assertion.
"""

import dataclasses
from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.outside import FakeJudge
from fakes.ports import fake_ports
from lem.app.landing import frame, propose_jev, propose_marks
from lem.kernel.errors import Refusal
from lem.model.landing import items
from lem.model.landing import propose_jev as propose_asks
from lem.store import tasks
from unit.landing.worlds import PREPARED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

PATH = "docs/backlog/the-readme-names-no-licence.md"
TITLE = "the README names no licence"
ITEM = (
    "---\nworth: no\nwhere: README.md\nadded: 2026-12-06\n---\n"
    f"# {TITLE}\n\nREADME.md ends after one sentence; a reader finds no licence\n"
)


def asked_of(text: str) -> propose_asks.Asked:
    """The item of `text` as the tip has it, as Jev is asked about it."""
    found = items.read(PATH, text)
    assert found is not None
    return propose_asks.item_asked(found)


def context_of(tmp_path: Path, judge: FakeJudge) -> frame.Context:
    """The context of a step of a task in its landing, with Jev's scores `judge`."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    space = workspace(tmp_path)
    record = tasks.create(space.state, task(**PREPARED))
    ports = dataclasses.replace(fake_ports(git, LocalForge(remote=git)), judge=judge)
    return frame.Context(ports=ports, workspace=space, record=record, world=world())


def again(context: frame.Context) -> frame.Context:
    """The context of the next run of a step, with the record as it is now."""
    record = tasks.read(context.workspace.state, context.record.task.slug)
    return dataclasses.replace(context, record=record)


def refusal_of(error: pytest.ExceptionInfo[Refusal]) -> tuple[str, str, str]:
    """A refusal's code, why and fix."""
    return error.value.code, error.value.why, error.value.fix


def test_propose_stops_an_item_no_step_asked_about_once_and_names_no_commit(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={TITLE: 0.81})
    context = context_of(tmp_path, judge)
    bare = asked_of(ITEM)
    with pytest.raises(Refusal) as first:
        propose_jev.read(context, (bare,))
    code, why, fix = refusal_of(first)
    assert code == "jev-over"
    assert f'"{PATH}" (Jev: 0.81)' in why
    assert "commit" not in fix
    assert "lem land propose" in fix
    # The next run passes with no `Decided against:` line, the score on the item's line.
    words, _ = propose_jev.read(again(context), (bare,))
    assert propose_marks.ending(words[PATH]) == "Jev: 0.81"
    assert len(judge.asked) == 1


def test_propose_does_not_stop_an_item_no_step_asked_about_under_the_bar(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={TITLE: 0.30})
    context = context_of(tmp_path, judge)
    words, _ = propose_jev.read(context, (asked_of(ITEM),))
    assert propose_marks.ending(words[PATH]) == "Jev: 0.30"
    assert len(judge.asked) == 1
