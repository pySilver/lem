"""`lem land file` asks Jev about each item it is about to write with `worth: no`, before its one
commit (`app/landing/filing.py::weighed`, `model/landing/filing_jev.py`;
`docs/plans/2026-12-06-jev-worth-before-the-last-review.md`, task 1, criteria 1 to 3).

Jev is the `FakeJudge` of the test's ports: nothing is sent, and no key of the environment is
read. Each read is kept under the key of the item's `worth: no` form, which `propose` reads at
the tip, so Jev is asked once about an item across `file`, a `file` cut off before its commit,
and `propose`.
"""

import dataclasses
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.outside import FakeJudge
from fakes.ports import fake_ports
from lem.app.landing import filing as filing_act
from lem.app.landing import frame, propose_jev, propose_marks
from lem.kernel.errors import Refusal
from lem.model.landing import filing, filing_flags, filing_jev, items
from lem.model.landing import propose_jev as propose_asks
from lem.model.landing.filing_place import Shelf
from lem.records.landing.review import Counts, Finding, JevRead
from lem.store import tasks
from unit.landing.worlds import PREPARED, REVIEWED, task, world
from unit.task.spaces import SETTINGS, workspace

if TYPE_CHECKING:
    from pathlib import Path

FOLDER = "docs/backlog"
WHY = "no run of today has a write of forge.json that fails"
FORGE = Finding(
    id="r2.1",
    level="nit",
    where="src/lem/board/duties/forge_look.py:kept",
    title="a forge.json that cannot be written writes its line to serve.log at each look",
    what="each look every 180 s writes the same line to serve.log while the disk is full",
    against="under",
    why=WHY,
)
WORKSPACES = Finding(
    id="r2.2",
    level="nit",
    where="src/lem/board/duties/runner.py:cleared",
    title="a list of workspaces that cannot lose a gone folder writes its line at each tick",
    what="each tick writes the same line to serve.log while the list cannot be written",
    against="under",
    why="no run of today has a list of workspaces that Lem cannot write",
)
OFF = f"{SETTINGS}\n[jev]\nfindings = false\n"


def landing_of(
    tmp_path: Path, judge: FakeJudge, settings: str = SETTINGS
) -> frame.Context:
    """The context of `file` for a task whose second review called both defects under the
    bar, with Jev's scores `judge`."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    space = workspace(tmp_path, settings)
    review = replace(
        REVIEWED,
        findings=(FORGE, WORKSPACES),
        counts=Counts(outside=2),
        to_file=(FORGE.id, WORKSPACES.id),
    )
    record = tasks.create(
        space.state, task(**{**PREPARED, "reviews": (review,), "filed": ()})
    )
    ports = dataclasses.replace(fake_ports(git, LocalForge(remote=git)), judge=judge)
    return frame.Context(ports=ports, workspace=space, record=record, world=world())


def placed_of(context: frame.Context) -> filing.Placed:
    """The places `file` decides for the waiting defects, before Jev's read."""
    placed = filing.decide(
        context.record, context.world, Shelf(folder=FOLDER), filing_flags.Flags()
    )
    assert not isinstance(placed, Refusal), placed
    return placed


def as_the_tip_reads(text: str, path: str) -> propose_asks.Asked:
    """An item as `propose` reads it at the tip and asks Jev about it."""
    found = items.read(path, text)
    assert found is not None
    return propose_asks.item_asked(found)


def reads_of(context: frame.Context) -> tuple[JevRead, ...]:
    """Jev's reads in the task's record as it is now."""
    landing = tasks.read(context.workspace.state, context.record.task.slug).landing
    assert landing is not None
    return landing.jev


def scored(key: str, score: float) -> JevRead:
    """Jev's read of the item of `key` at `score`."""
    return JevRead(key=key, at=world().now, score=score)


def test_an_item_jev_reads_over_the_bar_is_written_worth_later_in_file_s_commit(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={FORGE.title: 0.77, WORKSPACES.title: 0.70})
    context = landing_of(tmp_path, judge)
    placed = placed_of(context)
    asked = [as_the_tip_reads(one.text, one.path) for one in placed.writes]
    context, weighed = filing_act.weighed(context, placed)
    assert [one.worth for one in weighed.filed] == ["later", "later"]
    assert [one.path for one in weighed.writes] == [one.path for one in placed.writes]
    for write in weighed.writes:
        assert write.text.startswith("---\nworth: later\n")
        assert "Decided against" not in write.text
        found = items.read(write.path, write.text)
        assert found is not None
        assert items.holds(found, filing_place_defect(write.path, placed))
    # Each read is kept under the key of the item's `worth: no` form.
    assert {(one.key, one.score) for one in reads_of(context)} == {
        (asked[0].key, 0.77),
        (asked[1].key, 0.70),
    }
    assert [defect.title for defect in judge.asked] == [FORGE.title, WORKSPACES.title]


def filing_place_defect(path: str, placed: filing.Placed) -> items.Defect:
    """The defect of the item `placed` writes at `path`."""
    return next(one.defect for one in placed.writes if one.path == path)


def test_a_file_cut_off_after_its_read_asks_jev_nothing_when_it_runs_again(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={FORGE.title: 0.77})
    context = landing_of(tmp_path, judge)
    filing_act.weighed(context, placed_of(context))
    # The run was cut off before its commit: the next run reads the record again and
    # decides the same items, in their `worth: no` form.
    again = dataclasses.replace(
        context,
        record=tasks.read(context.workspace.state, context.record.task.slug),
    )
    _, weighed = filing_act.weighed(again, placed_of(again))
    assert len(judge.asked) == 2
    assert [one.worth for one in weighed.filed] == ["later", "no"]


def test_an_item_jev_reads_under_the_bar_keeps_worth_no_and_propose_asks_nothing_more(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={FORGE.title: 0.30, WORKSPACES.title: 0.30})
    context = landing_of(tmp_path, judge)
    context, weighed = filing_act.weighed(context, placed_of(context))
    assert [one.worth for one in weighed.filed] == ["no", "no"]
    first = weighed.writes[0]
    assert first.text.startswith("---\nworth: no\n")
    assert first.text.rstrip().endswith(f"Decided against: {WHY}")
    # `propose` reads the item at the tip and finds Jev's read of `file` by its key.
    words, _ = propose_jev.read(context, (as_the_tip_reads(first.text, first.path),))
    assert propose_marks.ending(words[first.path]) == "Jev: 0.30"
    assert len(judge.asked) == 2


def test_with_jev_not_asked_an_item_keeps_worth_no_and_its_line_says_why(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(key=False)
    context = landing_of(tmp_path, judge)
    context, weighed = filing_act.weighed(context, placed_of(context))
    assert [one.worth for one in weighed.filed] == ["no", "no"]
    assert all(
        one.text.rstrip().endswith(f"Decided against: {one.written.why}")
        for one in weighed.writes
    )
    first = weighed.writes[0]
    words, _ = propose_jev.read(context, (as_the_tip_reads(first.text, first.path),))
    assert propose_marks.ending(words[first.path]) == "Jev: not asked (no key for Jev)"


def test_a_team_that_sends_no_finding_to_jev_keeps_worth_no_and_says_so(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={FORGE.title: 0.9})
    context = landing_of(tmp_path, judge, OFF)
    context, weighed = filing_act.weighed(context, placed_of(context))
    assert [one.worth for one in weighed.filed] == ["no", "no"]
    assert judge.asked == []
    assert {one.not_asked for one in reads_of(context)} == {"off in the settings"}


def test_only_an_item_to_write_with_worth_no_is_asked_and_the_bar_is_propose_s() -> (
    None
):
    over = replace(FORGE, against="over")
    record = task(
        **{
            **PREPARED,
            "reviews": (
                replace(
                    REVIEWED,
                    findings=(over, WORKSPACES),
                    counts=Counts(outside=2),
                    to_file=(over.id, WORKSPACES.id),
                ),
            ),
            "filed": (),
        }
    )
    placed = filing.decide(record, world(), Shelf(folder=FOLDER), filing_flags.Flags())
    assert not isinstance(placed, Refusal)
    asked = filing_jev.under(placed)
    assert [one.label for one in asked] == [placed.writes[1].path]
    (one,) = asked
    below = {one.key: scored(one.key, propose_asks.OVER_AT - 0.01)}
    at = {one.key: scored(one.key, propose_asks.OVER_AT)}
    assert filing_jev.over(asked, below) == frozenset()
    assert filing_jev.over(asked, at) == {one.label}
    assert filing_jev.raised(placed, frozenset()) is placed
