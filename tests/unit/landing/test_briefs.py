"""The owner's words in the review agent's and the merge agent's briefs: the record's `ask`, the one
place they live, given as text, with the task's files beside them only where the folder has
them (`app/landing/review_brief.py`, `app/landing/merge_facts.py`)."""

import dataclasses
from typing import TYPE_CHECKING
from unittest.mock import Mock

import msgspec
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import frame, merge_facts, review_brief, review_facts
from lem.model.landing import careful, merge
from lem.records.approvals import Approval
from lem.records.criterion import Criterion
from lem.records.landing.checks import Lowered
from lem.records.landing.propose import GapRound
from lem.store import tasks
from unit.landing.merges import facing, opened
from unit.landing.worlds import (
    BASE,
    CHECKED,
    MOMENT,
    OPENED,
    PREPARED,
    PROPOSED,
    PULL,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

ASK = "the login page says recieve; fix the word (docs/backlog/the-word.md)"


def context_of(tmp_path: Path, landing: dict[str, object]) -> frame.Context:
    """A landing's context over a task whose ask is `ASK`, its folder with `task.md` in it,
    and ports that answer every look at git with nothing."""
    where = workspace(tmp_path)
    made = task("open", **landing)
    record = tasks.create(where.state, replace(made, task=replace(made.task, ask=ASK)))
    ports = Mock()
    ports.git.merge_base.return_value = BASE
    ports.git.diff_stat.return_value = Mock(paths=())
    found = frame.Context(ports=ports, workspace=where, record=record, world=facing())
    (found.folder / "task.md").write_text(f"# The task\n\n{ASK}\n")
    return found


def test_the_review_agent_gets_the_owners_words_from_the_record(
    tmp_path: Path,
) -> None:
    context = context_of(tmp_path, {})
    gathered = review_facts.Gathered(
        lines=1, edits=careful.Edits(), at_base=frozenset()
    )
    given = review_brief.inputs(context, gathered, ())
    shown = msgspec.json.decode(msgspec.json.encode(given))
    assert shown["ask"] == ASK
    assert shown["request"] == str(context.folder / "task.md")
    assert "words" not in shown


def test_the_merge_agent_gets_the_owners_words_from_the_record(
    tmp_path: Path,
) -> None:
    context = context_of(tmp_path, {"reads": ()})
    landing = opened().landing
    assert landing is not None
    facts = merge_facts.facts_of(context, landing, (PULL, PROPOSED))
    shown = msgspec.json.decode(msgspec.json.encode(facts))
    assert (shown["task"], shown["ask"], shown["tip"]) == (
        context.record.task.slug,
        ASK,
        TIP,
    )
    assert shown["files"] == {"request": str(context.folder / "task.md")}


def test_the_merge_agent_gets_who_merges_a_careful_change_beside_who_lands(
    tmp_path: Path,
) -> None:
    proposed = replace(PROPOSED, careful=True)
    context = context_of(tmp_path, {**OPENED, "proposed": proposed})
    ports = context.ports
    assert isinstance(ports, Mock)
    ports.git.commits.return_value = ()
    landing = context.record.landing
    assert landing is not None
    owner = merge_facts.facts_of(context, landing, (PULL, proposed))
    assert (owner.land, owner.land_careful, owner.owner_merges) == (
        "agent",
        "owner",
        merge.CAREFUL,
    )
    rules = replace(context.world.rules, careful="agent")
    agent = dataclasses.replace(context, world=replace(context.world, rules=rules))
    found = merge_facts.facts_of(agent, landing, (PULL, proposed))
    assert (found.land_careful, found.careful, found.owner_merges) == (
        "agent",
        True,
        None,
    )


# The bar of a task's landing as Lem 0.4.7 wrote it: the lowered file with the builder's reason
# and the review's sentence, and no verdict (`holds` came after it).
BAR_OF_0_4_7 = (
    b'[{"path":"tests/t.py","how":"2 assertion(s) fewer",'
    b'"reason":"the fixes do not touch it.","reviewer":"holds: the fixes do not touch it"}]'
)


def test_a_proposal_of_the_release_before_is_read_with_the_reasons_as_they_count_now(
    tmp_path: Path,
) -> None:
    # Lem 0.4.7 proposed it not green for its lowered bar and named the owner
    line = (
        "the bar is lower in `tests/t.py` (2 assertion(s) fewer). The builder: the "
        "fixes do not touch it. The review: holds: the fixes do not touch it"
    )
    before = msgspec.json.encode(
        replace(PROPOSED, green=False, reasons=(line,), who_acts="owner")
    )
    stale = msgspec.json.decode(before, type=type(PROPOSED))
    bar = msgspec.json.decode(BAR_OF_0_4_7, type=tuple[Lowered, ...])
    checked = replace(CHECKED, lowered=bar)
    old = context_of(
        tmp_path / "old", {**OPENED, "proposed": stale, "reads": (), "checked": checked}
    )
    assert isinstance(old.ports, Mock)
    old.ports.git.commits.return_value = ()
    assert old.record.landing is not None
    # its bar has no verdict: the reason still counts, and the merge stays his
    said = merge_facts.facts_of(old, old.record.landing, (PULL, stale))
    assert (said.green, said.owner_merges) == (False, merge.NOT_GREEN)
    assert said.not_green[0].startswith("the bar is lower in `tests/t.py`")
    # a review after the update holds the reason of the same bar: the same proposal is now
    # read green, and the merge agent may merge it
    held = replace(checked, lowered=(replace(bar[0], holds=True),))
    now = context_of(
        tmp_path / "now", {**OPENED, "proposed": stale, "reads": (), "checked": held}
    )
    assert isinstance(now.ports, Mock)
    now.ports.git.commits.return_value = ()
    assert now.record.landing is not None
    facts = merge_facts.facts_of(now, now.record.landing, (PULL, stale))
    assert (facts.green, facts.not_green, facts.owner_merges) == (True, (), None)


def test_the_merge_agent_gets_the_owners_words_that_approved_the_criteria(
    tmp_path: Path,
) -> None:
    context = context_of(tmp_path, {"reads": ()})
    landing = context.record.landing
    assert landing is not None
    plain = merge_facts.facts_of(context, landing, (PULL, PROPOSED))
    assert plain.owner_words is None
    task = context.record.task
    first = task.criteria.approvals[-1] if task.criteria.approvals else None
    words = "criterion 1 must also cover empty rows"
    second = Approval(
        number=2,
        at=MOMENT,
        by="owner",
        size="full",
        why="his change",
        digest="d",
        criteria=(Criterion(number=1, text="An empty row exports too."),),
        replaces=first.number if first else None,
        words=words,
    )
    approvals = (*task.criteria.approvals, second)
    record = replace(
        context.record,
        task=replace(task, criteria=replace(task.criteria, approvals=approvals)),
    )
    found = merge_facts.facts_of(
        dataclasses.replace(context, record=record), landing, (PULL, PROPOSED)
    )
    assert found.owner_words is not None
    assert (found.owner_words.words, found.owner_words.criteria) == (
        words,
        ("An empty row exports too.",),
    )
    assert found.owner_words.before == (
        tuple(one.text for one in first.criteria) if first else ()
    )


def test_the_merge_agent_gets_the_tasks_gap_round_or_null(tmp_path: Path) -> None:
    gap = "No test runs the new verb restart; add one that asserts the new pid."
    used = GapRound(tip=TIP, gap=gap, at=MOMENT)
    context = context_of(tmp_path, {"reads": (), "gap_round": used})
    landing = context.record.landing
    assert landing is not None
    facts = merge_facts.facts_of(context, landing, (PULL, PROPOSED))
    shown = msgspec.json.decode(msgspec.json.encode(facts))
    assert (shown["gap_round"]["tip"], shown["gap_round"]["gap"]) == (TIP, gap)
    none = merge_facts.facts_of(
        context, replace(landing, gap_round=None), (PULL, PROPOSED)
    )
    assert msgspec.json.decode(msgspec.json.encode(none))["gap_round"] is None


def test_the_review_reads_the_change_from_the_base_its_branch_is_on(
    tmp_path: Path,
) -> None:
    # the checks passed on the tip made on `first`; then origin's base moved to `moved`,
    # with a file of another task, and the branch stayed where it is
    git = ModelGit.init(tmp_path / "repo", {"README.md": b"# Shop\n"})
    first = git.remote["main"]
    tip = git.outside_commit("docs/fix-the-login", {"login.md": b"# Login\n"})
    moved = git.outside_commit("main", {"other.md": b"# Another task\n"})
    ports = Mock()
    ports.git = git
    context = frame.Context(
        ports=ports,
        workspace=workspace(tmp_path / "checkout"),
        record=task(**PREPARED),
        world=world(tip=tip, base=moved, base_in_tip=False),
    )
    found = review_facts.gathered(context)
    assert found.lines == 1
    given = review_brief.inputs(context, found, ())
    assert given.range == f"{first}..{tip}"
