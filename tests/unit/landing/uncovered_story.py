"""The story of pull request 192 (2026-12-03) over git held in memory: the review reads the change
at one tip, a builder commits after it, and no review reads that commit; the checks pass on the
last commit, which is proposed not green because no review covers it, and the merge agent's read
of it is a `call`. The owner approves it, and Lem refuses his merge for origin's base, which a
docs commit the change does not touch moved, and keeps his approval. Each move after that is the
real `base` step and each run of the checks is the record it leaves (`filed_story.rebased`); the
proposal is the real one, with the fact only `propose` asks git (`filed_story.proposal`).

A builder's repair after a red run on the new base (`repaired`) is the story of criterion 3 of
the plan of 2026-12-06."""

import dataclasses
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from msgspec.structs import replace

from fakes.git import ModelGit
from lem.model.landing import merge_approval, propose
from lem.records.landing.merge import Refused
from lem.records.landing.propose import MergeRead
from unit.landing import filed_story
from unit.landing.merges import WORD, opened
from unit.landing.test_base_rebuild import Here
from unit.landing.worlds import BASED, BRANCH, CHECKED, MOMENT, REVIEWED, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.records.landing.propose import Proposed
    from lem.records.record import Record
    from lem.store.places import Workspace

# The commit no review read, and the file a builder's repair after a red run changes.
LAST = "src/form.py"
REPAIR = "src/report.py"


def approved(folder: Path) -> filed_story.Story:
    """The task proposed not green at the commit no review read, his approval of it, and his
    merge refused because origin's base moved."""
    git = ModelGit.init(folder / "checkout", {"README.md": b"the board\n"})
    first = git.tip(git.checkout, "main")
    assert first is not None
    where = folder / "worktree"
    git.worktree_add(git.checkout, where, BRANCH, "main")
    reviewed = filed_story.committed(git, where, "form.txt", b"form\n", "the form")
    tip = filed_story.committed(git, where, LAST, b"rows = []\n", "the form's rows")
    before = world(base=first, tip=tip, tree=git.tree(where, tip))
    record = checked(reviewed, tip, first)
    record = refused(record, propose.made(record, before, ()))
    onto = filed_story.moved_base(git, where, "a ruling\n")
    (folder / "task").mkdir()
    now = world(base=onto, tip=tip, base_in_tip=False)
    context = Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=cast("Workspace", None),
        record=record,
        world=filed_story.seen(git, where, record, now),
        place=folder,
    )
    return filed_story.Story(context=context, reviewed=reviewed, approved=tip)


def checked(reviewed: str, tip: str, first: str) -> Record:
    """The record before the proposal: the review of `reviewed`, the checks of `tip` on
    `first`, and the merge agent's read of `tip`, a call."""
    read = MergeRead(
        tip=tip, base=first, base_tree=CHECKED.tree, verdict="call", at=MOMENT
    )
    return opened(
        based=replace(BASED, tip=reviewed, base=first, before=reviewed),
        checked=replace(CHECKED, tip=tip, base=first),
        reviews=(replace(REVIEWED, tip=reviewed),),
        filed=(filed_story.FILED,),
        pushed=tip,
        reads=(read,),
    )


def refused(record: Record, proposed: Proposed) -> Record:
    """The record with the proposal `proposed`, his approval of it, and his merge refused
    for the moved base."""
    assert not proposed.green
    standing = merge_approval.granted(
        proposed, ("board", WORD), MOMENT, review_seen=None
    )
    landing = record.landing
    assert landing is not None
    moved = Refused(
        tip=proposed.tip, source="lem", kind="base", line="moved", by="owner", at=MOMENT
    )
    kept = replace(
        landing, proposed=proposed, standing=standing, refused=moved, phase="preparing"
    )
    return replace(record, landing=kept)


def told(folder: Path) -> filed_story.Proposal:
    """The proposal after one clean rebase of the commit he approved, and its run."""
    return filed_story.proposal(filed_story.rebased(approved(folder)))


def repaired(folder: Path) -> filed_story.Proposal:
    """The proposal after the run on the new base was red and a builder's repair commit,
    which no review read, passed its run."""
    story = filed_story.rebased(approved(folder))
    context = story.context
    landing = context.record.landing
    assert landing is not None and landing.checked is not None
    red = Refused(
        tip=story.rebased[-1],
        source="lem",
        kind="rule",
        line="red",
        by="owner",
        at=MOMENT,
    )
    git, where = story.git, context.worktree
    tip = filed_story.committed(git, where, REPAIR, b"total = 0\n", "fix: the red run")
    run = replace(landing.checked, tip=tip, tree=git.tree(where, tip))
    record = replace(context.record, landing=replace(landing, refused=red, checked=run))
    moved = dataclasses.replace(context, record=record)
    return filed_story.proposal(
        dataclasses.replace(story, context=moved, rebased=(*story.rebased, tip))
    )
