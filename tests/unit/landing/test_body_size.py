"""The size of the pull request's body before each send of it (criteria 5 and 6 of
`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, task 2).

`lem land propose` (`app/landing/propose.py:act`, with the facts only git shows given as the
gates read them) runs on a made-up record whose review lists 1,667 lowered bars in 168 files, the
counts of `main` at 2c698fcc4 from the plan of tests-cut-to-breaks-worth-catching, once with
every reason held and once with none held (each file at the head, not green; decision 4 of the
task's log): its body reaches the forge under GitHub's limit of 65,536 characters, and the pull
request opens. A body
over the limit is refused before the push and the forge's call, at the proposal and at the merge's
edit of the text (`app/landing/merge_text.py:edited`), and the refusal gives the body's size, the
limit and its largest part.

The sizes of the made-up record: the length of a test's name (63.5 characters on average, 1,674
functions) and of a test file's path (36.8 characters on average, 162 files) were measured with
`git grep` and `git ls-tree` on 2c698fcc4 on 2026-12-11; the length of each builder's reason and
each review's sentence is an unmeasured estimate.
"""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import frame, merge_text, pr_text, propose_onto, propose_seen
from lem.app.landing import propose as land_propose
from lem.app.landing.propose_picture import Picture
from lem.app.landing.pull_identity import seen
from lem.kernel.errors import Refusal
from lem.model.landing.propose_facts import Facts
from lem.model.task import merge_mark
from lem.records.landing.record import Landing
from lem.records.landing.review import Finding, Named
from lem.store import tasks
from unit.landing.merges import facing, opened
from unit.landing.worlds import BRANCH, MOMENT, PREPARED, REVIEWED, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing import propose
    from lem.records.record import Record

LIMIT = 65_536
TITLE = "test: the suite cut to the breaks worth catching"
# The builder's reason and the review's sentence: unmeasured estimates of their length.
REASON = "the owner ruled the suite cut to the breaks worth catching."
WHY = "the case guards no topic and no two-release rule, so it may go"
WHY_NOT = "the case guards a topic of the owner's, and nothing else checks it"


def lowered(files: int, bars: int, *, holds: bool = True) -> tuple[Named, ...]:
    """`bars` lowered bars spread over `files` test files, as many in each as they come to,
    each a deleted test whose reason the review holds, or with `holds` false holds none of."""
    paths = [f"tests/unit/landing/test_area_nr_{one:03d}.py" for one in range(files)]
    return tuple(
        Named(
            name=paths[one % files],
            what=f"`test_a_case_of_the_old_suite_that_checks_one_rule_number_{one:05d}` "
            "deleted",
            reason=REASON,
            holds=holds,
            why=WHY if holds else WHY_NOT,
        )
        for one in range(bars)
    )


def cut(files: int, bars: int) -> Record:
    """A task whose checks passed and whose one review lists the lowered bars."""
    review = replace(REVIEWED, lowered=lowered(files, bars))
    return task(**{**PREPARED, "reviews": (review,)})


def cut_not_held(files: int, bars: int) -> Record:
    """A task whose checks passed and whose one review holds none of the lowered bars: one
    must-fix for each file, in the form of step 7 of the review's prompt (task 3)."""
    found = lowered(files, bars, holds=False)
    paths = sorted({one.name for one in found})
    must = tuple(
        Finding(
            id=f"m1.{place}",
            level="must-fix",
            where=path,
            title=f"lowered bar in {path}",
            what="the review does not hold the reason of its deleted tests",
            against="over",
        )
        for place, path in enumerate(paths, start=1)
    )
    review = replace(
        REVIEWED,
        lowered=found,
        must=must,
        counts=replace(REVIEWED.counts, must_fix=len(must)),
    )
    return task(**{**PREPARED, "reviews": (review,)})


@dataclass(frozen=True)
class Proposing:
    """One `lem land propose` ready to run: its context, the forge and each body it made."""

    context: frame.Context
    forge: LocalForge
    bodies: list[str]


def proposing(
    tmp_path: Path, made: Record, monkeypatch: pytest.MonkeyPatch
) -> Proposing:
    """`lem land propose` of the record `made`, its tip on origin, with the facts only git
    shows given as the gates read them, the picture of its explainer page made, and each body
    of the pull request it builds kept."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    space = workspace(tmp_path)
    record = tasks.create(space.state, made)
    monkeypatch.setattr(
        propose_seen, "gathered", lambda _context, _notes: Facts(notes="none\n")
    )
    monkeypatch.setattr(propose_onto, "seen", lambda _context: False)
    path = tmp_path / "explainer.png"
    path.write_bytes(b"png")
    page = f".lem/state/tasks/{record.task.slug}/explainer/{TIP}/explainer.html"
    picture = Picture(path=path, tip=TIP, round=1, page=page)
    monkeypatch.setattr(land_propose, "picture_ready", lambda _context: picture)
    bodies: list[str] = []
    built = pr_text.body

    def body(record: Record, proposal: propose.Proposal, facts: Facts) -> str:
        bodies.append(built(record, proposal, facts))
        return bodies[-1]

    monkeypatch.setattr(pr_text, "body", body)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=world(remote=TIP, remote_in_tip=True),
    )
    return Proposing(context=context, forge=forge, bodies=bodies)


def numbers(said: str) -> set[int]:
    """Each number a sentence says, written with or without its thousands' commas."""
    return {int(one.replace(",", "")) for one in re.findall(r"\d[\d,]*\d|\d", said)}


def test_a_body_of_1667_lowered_bars_in_168_files_is_under_the_limit_and_opens(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = proposing(tmp_path, cut(168, 1667), monkeypatch)
    land_propose.act(run.context, title=TITLE, notes="notes.md")
    (pull,) = run.forge.pulls.values()
    assert len(pull.body) < LIMIT
    # each file with a removed test is named in the body
    names = {one.name for one in lowered(168, 1667)}
    assert len(names) == 168
    assert all(name in pull.body for name in names)


def test_a_body_of_1667_bars_in_168_files_none_held_opens_not_green_with_each_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the case of the task's outcome: the review holds no reason, so each file is at the head
    run = proposing(tmp_path, cut_not_held(168, 1667), monkeypatch)
    land_propose.act(run.context, title=TITLE, notes="notes.md")
    (pull,) = run.forge.pulls.values()
    assert len(pull.body) < LIMIT
    names = {one.name for one in lowered(168, 1667)}
    assert all(name in pull.body for name in names)
    # not green, and the head's reasons name each file
    kept = tasks.read(run.context.workspace.state, run.context.record.task.slug)
    proposed = (kept.landing or Landing()).proposed
    assert proposed is not None
    assert proposed.green is False
    assert all(any(name in one for one in proposed.reasons) for name in names)


def test_a_body_over_the_limit_is_refused_before_the_push_and_the_send(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = proposing(tmp_path, cut(300, 300), monkeypatch)
    for _ in range(2):
        with pytest.raises(Refusal) as refused:
            land_propose.act(run.context, title=TITLE, notes="notes.md")
        # the body's size, the limit, and its largest part: the bar
        size = len(run.bodies[-1])
        assert size > LIMIT
        assert {size, LIMIT} <= numbers(refused.value.why)
        assert "the bar" in refused.value.why
        # nothing went to GitHub, and the push was not recorded
        assert (run.forge.pulls, run.forge.bodies) == ({}, {})
        kept = tasks.read(run.context.workspace.state, run.context.record.task.slug)
        assert (kept.landing or Landing()).pushed is None


def test_the_merge_s_edit_of_a_text_over_the_limit_is_refused_before_the_send(
    tmp_path: Path,
) -> None:
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    text = "\n".join(
        f"- a line the owner wrote on the pull request, number {one:05d}"
        for one in range(1300)
    )
    pull = forge.open_pull(BRANCH, "main", "Fix", text)
    assert len(text) > LIMIT
    # a task that ran without the owner: the merge's edit adds the line that he reviews it
    made = opened()
    alone = replace(
        made.task, autonomous=True, mode="alone", mode_since=made.task.opened
    )
    record = merge_mark.autonomous(replace(made, task=alone), MOMENT)
    space = workspace(tmp_path)
    record = tasks.create(space.state, record)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=facing(pull=seen(pull)),
    )
    with pytest.raises(Refusal) as refused:
        merge_text.edited(context, record)
    assert refused.value.code == "text"
    assert LIMIT in numbers(refused.value.why)
    assert "the text on GitHub" in refused.value.why
    assert (forge.edits, forge.pulls[pull.number].body) == ([], text)


def test_the_merge_s_edit_refused_over_the_limit_leaves_its_text_waiting(
    tmp_path: Path,
) -> None:
    # must-fix 1 of the review: the merge's call to the owner waits while a newer text waits
    # (`model/owner/merge_calls.calling`), so a refused edit leaves `text_waits` on record
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    text = "\n".join(
        f"- a line the owner wrote on the pull request, number {one:05d}"
        for one in range(1300)
    )
    pull = forge.open_pull(BRANCH, "main", "Fix", text)
    made = opened()
    alone = replace(
        made.task, autonomous=True, mode="alone", mode_since=made.task.opened
    )
    space = workspace(tmp_path)
    record = tasks.create(
        space.state, merge_mark.autonomous(replace(made, task=alone), MOMENT)
    )
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=facing(pull=seen(pull)),
    )
    with pytest.raises(Refusal):
        merge_text.edited(context, record)
    kept = tasks.read(space.state, record.task.slug).landing or Landing()
    assert kept.proposed is not None
    assert kept.proposed.text_waits is not None
    assert forge.edits == []
