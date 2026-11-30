"""The owner's approval through a moved base and a rebase with no conflict (his ruling of
2026-11-25): it stands after the extra run, and it holds the front of the merge line while that
run goes. Three cases of 2026-11-30 broke it, each held here by the rule that broke it:

- `base` judged the carry from git's merge of the reviewed tip, so a commit `file` made after
  the review (the backlog items of its defects) made the merge differ from the rebased tip, and
  the proposal ended his approval (pull requests 118 and 123);
- the checks on the rebased tip wrote the lowered bar again without the review's word on it,
  so the reasons he saw changed in their words alone (pull request 119);
- the front read the ended judgment of the proposal before his newer word as the end of that
  word, so another task merged during the run (pull request 125 merged while 123 ran).
"""

from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import base, checks_bar, checks_verdict
from lem.model.criteria import contract
from lem.model.landing import (
    bar,
    green_checks,
    merge_front,
    merge_standing,
    proposal_carry,
    propose,
)
from lem.model.landing import base as base_rule
from lem.records.landing.checks import ChangeSize, Lowered
from lem.records.landing.merge import Refused
from lem.records.landing.propose import OwnerMerge, Standing
from unit.landing.merges import opened
from unit.landing.test_base_rebuild import Here
from unit.landing.test_carry import CARRIED, NEW
from unit.landing.test_merge_front import rechecking, task_c
from unit.landing.worlds import (
    BASED,
    BRANCH,
    CHECKED,
    MOMENT,
    PROPOSED,
    REVIEWED,
    RULES,
    world,
)

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.app import wiring
    from lem.records.record import Record
    from lem.store.places import Workspace

LATER = MOMENT + timedelta(minutes=3)
ITEM = "docs/backlog/a-defect-the-review-saw-outside.md"
STANDS = OwnerMerge(state="stands", why="the change and its reasons stay")
# The proposal of the round before his newer word, which ended his first approval.
ENDED = OwnerMerge(
    state="ended",
    why="the previous approval does not cover the change on the new base",
)
LOWERED = Lowered(
    path="tests/unit/guides/test_guides.py",
    how="1 assertion(s) fewer",
    reason="the case is removed on the owner's word.",
    reviewer="the reason holds: the owner's word says the 800 is no hard limit",
)


def reviewed_then_filed(folder: Path) -> tuple[Here, str, str]:
    """A task whose change the review read at one tip, and whose `file` then committed the
    backlog item of a defect the review saw outside it, proposed and approved by the owner at
    that second tip; origin's base then moved by a docs commit the change does not touch. Its
    context for `base`, with the reviewed and the proposed tip."""
    git = ModelGit.init(folder / "checkout", {"README.md": b"the board\n"})
    first = git.tip(git.checkout, "main")
    assert first is not None
    where = folder / "worktree"
    git.worktree_add(git.checkout, where, BRANCH, "main")
    (where / "form.txt").write_bytes(b"form\n")
    reviewed = git.commit(where, "the form", ("form.txt",))
    (where / "docs" / "backlog").mkdir(parents=True)
    (where / ITEM).write_bytes(b"---\nworth: no\n---\n# A defect\n")
    tip = git.commit(where, "docs(backlog): what review round 1 saw outside", (ITEM,))
    assert isinstance(reviewed, str)
    assert isinstance(tip, str)
    git.outside_commit("main", {"docs/rulings.md": b"a ruling\n"})
    git.fetch(where)
    onto = git.tip(where, "origin/main")
    assert onto is not None
    (folder / "task").mkdir()
    return (
        Here(
            ports=cast("wiring.Ports", SimpleNamespace(git=git)),
            workspace=cast("Workspace", None),
            record=refused_for_the_base(reviewed, tip, first),
            world=world(base=onto, tip=tip, base_in_tip=False),
            place=folder,
        ),
        reviewed,
        tip,
    )


def refused_for_the_base(reviewed: str, tip: str, first: str) -> Record:
    """The record of the task: the review of `reviewed`, the proposal of `tip` on `first`, and
    the owner's merge of `tip` refused because the base moved, kept as his approval."""
    proposed = replace(PROPOSED, tip=tip, base=first, green=False, who_acts="owner")
    digest = merge_standing.digest_of(proposed.reasons, proposed.contract)
    return opened(
        based=replace(BASED, tip=tip, base=first, before=tip),
        checked=replace(CHECKED, tip=tip, base=first),
        reviews=(replace(REVIEWED, tip=reviewed),),
        proposed=proposed,
        pushed=tip,
        reads=(),
        phase="preparing",
        standing=Standing(tip=tip, reasons_digest=digest, by_act="board", at=MOMENT),
        refused=Refused(
            tip=tip, source="lem", kind="base", line="moved", by="owner", at=MOMENT
        ),
    )


def test_his_approval_stands_over_a_clean_rebase_of_the_items_file_added_after_the_review(
    tmp_path: Path,
) -> None:
    context, _, tip = reviewed_then_filed(tmp_path)
    moved, after = base.rebased(context)
    assert after.tip != tip
    landing = moved.record.landing
    assert landing is not None
    now = world(base=context.world.base, tip=after.tip, tree=after.tree)
    rechecked = replace(
        landing,
        based=base_rule.judged(context.world, after),
        checked=replace(CHECKED, tip=after.tip, base=now.base),
    )
    record = replace(moved.record, landing=rechecked)
    made = propose.made(record, now, ())
    judged, _ = proposal_carry.judged(record, now, made)
    assert judged.owner_merge == STANDS


def landing_checks(folder: Path, monkeypatch: pytest.MonkeyPatch) -> Here:
    """The extra run of the checks on the tip a clean rebase made of the reviewed tip, the
    review carried over it, and the change's bar lowered in the same file as before, with the
    builder's same reason; git's readers of the bar and the size give that."""
    found = bar.BarRead(
        lowered=(bar.Mark(path=LOWERED.path, what=LOWERED.how, reason=LOWERED.reason),)
    )
    monkeypatch.setattr(checks_bar, "lowered_of", lambda *_: found)
    monkeypatch.setattr(checks_bar, "size_of", lambda *_: ChangeSize(files=1, lines=4))
    git = SimpleNamespace(merge_base=lambda _where, _tip, onto: onto)
    record = opened(
        based=CARRIED,
        checked=replace(CHECKED, lowered=(LOWERED,)),
        reviews=(REVIEWED,),
        phase="preparing",
    )
    return Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=cast("Workspace", None),
        record=record,
        world=world(base=CARRIED.base, tip=NEW, rules=RULES),
        place=folder,
    )


def test_the_run_after_a_clean_rebase_keeps_the_reviews_word_on_the_lowered_bar(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    context = landing_checks(tmp_path, monkeypatch)
    judgment = checks_verdict.Judgment(
        context=context, began=LATER, contract=contract.mark(context.record.task)
    )
    verdict = judgment.barred(NEW)
    seen = tuple(map(green_checks.lowered_line, (LOWERED,)))
    assert tuple(map(green_checks.lowered_line, verdict.run.lowered)) == seen


def test_his_newer_word_holds_the_front_though_the_proposal_before_it_ended_the_older() -> (
    None
):
    front = rechecking()
    landing = front.landing
    assert landing is not None and landing.proposed is not None
    ended = replace(landing.proposed, owner_merge=ENDED)
    stands = replace(landing.standing, at=LATER) if landing.standing else None
    refused = Refused(
        tip=ended.tip, source="lem", kind="base", line="moved", by="owner", at=LATER
    )
    front = replace(
        front,
        landing=replace(landing, proposed=ended, standing=stands, refused=refused),
    )
    assert merge_front.front((task_c(), front)) == "task-a"
