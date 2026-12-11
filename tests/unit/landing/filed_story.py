"""The story of pull request 118 (2026-11-30) over git held in memory: the review reads the change
at one tip, `file` commits the backlog item of a defect the review saw outside it, the owner
approves that filed tip, and origin's base moves by a docs commit the change does not touch, once
or more before a new proposal. Each move is the real `base` step, and each run of the checks
after it is the record it leaves, a `Checked` of the rebased tip with no items after it; the
proposal is the real one with its judgment of the read and the owner's approval.

A builder's commit by hand after the owner's approval (`hand`) is the story of criterion 4."""

import dataclasses
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import base, frame, item_carry, propose_onto
from lem.model.landing import merge_texts, proposal_carry, propose
from lem.records.landing.merge import Refused
from lem.records.landing.propose import MergeRead, Standing
from lem.records.landing.record import Landing
from lem.records.landing.review import Filed
from unit.landing.merges import opened
from unit.landing.worlds import (
    BASED,
    BRANCH,
    CHECKED,
    MOMENT,
    PROPOSED,
    REVIEWED,
    world,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.app.landing.frame import Change
    from lem.model.landing.world import World
    from lem.records.landing.propose import Proposed
    from lem.records.record import Record
    from lem.store.places import Workspace

ITEM = "docs/backlog/a-defect-the-review-saw-outside.md"
HAND = "src/form.py"
# What `file` records of the review's one defect outside the change: an item, in its commit.
FILED = Filed(finding="r1.1", disposition="item", path=ITEM, worth="no")


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Here(frame.Context):
    """A landing's context in a test's folder, whose writes are kept in order."""

    place: Path
    written: list[Record] = dataclasses.field(default_factory=list)

    @property
    def folder(self) -> Path:
        return self.place / "task"

    @property
    def worktree(self) -> Path:
        return self.place / "worktree"

    def write(self, record: Record, change: Change) -> Record:
        made = replace(change(record), revision=record.revision + 1)
        self.written.append(made)
        return made

    @property
    def git(self) -> ModelGit:
        return cast("ModelGit", self.ports.git)

    def last(self) -> Landing:
        """The landing as the last write left it."""
        return self.written[-1].landing or Landing()


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Story:
    """Where the story stands: the context of the step next, the reviewed tip, the tip the
    owner approved, and the tip each rebase made."""

    context: Here
    reviewed: str
    approved: str
    rebased: tuple[str, ...] = ()

    @property
    def git(self) -> ModelGit:
        return self.context.git

    @property
    def record(self) -> Record:
        return self.context.record


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Proposal:
    """The proposal after the last rebase and its run: the record and the world it was made
    on, the proposal with its judgment, the merge read it carried, if any, and the fact that
    only `propose` asks git (`propose_onto.approved`)."""

    record: Record
    world: World
    proposed: Proposed
    read: MergeRead | None
    onto: bool = False


def seen(git: ModelGit, where: Path, record: Record, now: World) -> World:
    """The world `now` with git's proofs of the items Lem filed, as every step gathers them
    (`app/landing/world.py::gather`)."""
    landing = record.landing
    checked = landing.checked if landing else None
    found = item_carry.gathered(git, where, checked, now)
    return item_carry.proposed(git, where, landing, found)


def committed(git: ModelGit, where: Path, path: str, body: bytes, title: str) -> str:
    """Write `path` in the worktree and commit it."""
    (where / path).parent.mkdir(parents=True, exist_ok=True)
    (where / path).write_bytes(body)
    made = git.commit(where, title, (path,))
    assert isinstance(made, str)
    return made


def moved_base(git: ModelGit, where: Path, line: str) -> str:
    """Origin's base after a teammate's docs commit the change does not touch, fetched."""
    git.outside_commit("main", {"docs/rulings.md": line.encode()})
    git.fetch(where)
    onto = git.tip(where, "origin/main")
    assert onto is not None
    return onto


def approved(folder: Path, *, hand: bool = False, keys: bool = False) -> Story:
    """The task after the review of its change, the commit of `file` and the owner's approval
    of that filed tip, refused because origin's base moved; with `hand`, a builder's commit by
    hand after his approval; with `keys`, a proposal and an approval that hold the keys of
    the reasons (none), as this release writes them."""
    git = ModelGit.init(folder / "checkout", {"README.md": b"the board\n"})
    first = git.tip(git.checkout, "main")
    assert first is not None
    where = folder / "worktree"
    git.worktree_add(git.checkout, where, BRANCH, "main")
    reviewed = committed(git, where, "form.txt", b"form\n", "the form")
    item = b"---\nworth: no\n---\n# A defect\n"
    filed = committed(git, where, ITEM, item, "docs(backlog): what review round 1 saw")
    tip = committed(git, where, HAND, b"x = 1\n", "by hand") if hand else filed
    onto = moved_base(git, where, "a ruling\n")
    (folder / "task").mkdir()
    record = refused_for_the_base(reviewed, filed, first, keys=keys)
    context = Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=cast("Workspace", None),
        record=record,
        world=seen(git, where, record, world(base=onto, tip=tip, base_in_tip=False)),
        place=folder,
    )
    return Story(context=context, reviewed=reviewed, approved=filed)


def refused_for_the_base(
    reviewed: str, tip: str, first: str, *, keys: bool = False
) -> Record:
    """The record `file` and the owner's merge leave: the checks and the review of `reviewed`
    on `first`, the item `file` committed after them in `items_after`, the proposal of `tip`
    and the merge agent's read of it, and the owner's merge of `tip` refused because the base
    moved, kept as his approval."""
    proposed = replace(PROPOSED, tip=tip, base=first, green=False, who_acts="owner")
    if keys:
        proposed = replace(proposed, reason_keys=())
    digest = merge_texts.digest_of(proposed.reasons, proposed.contract)
    read = MergeRead(
        tip=tip, base=first, base_tree=CHECKED.tree, verdict="call", at=MOMENT
    )
    return opened(
        based=replace(BASED, tip=reviewed, base=first, before=reviewed),
        checked=replace(CHECKED, tip=reviewed, base=first, items_after=(ITEM,)),
        reviews=(replace(REVIEWED, tip=reviewed),),
        filed=(FILED,),
        proposed=proposed,
        pushed=tip,
        reads=(read,),
        phase="preparing",
        standing=Standing(
            tip=tip,
            reasons_digest=digest,
            by_act="board",
            at=MOMENT,
            reason_keys=proposed.reason_keys,
        ),
        refused=Refused(
            tip=tip, source="lem", kind="base", line="moved", by="owner", at=MOMENT
        ),
    )


def rebased(story: Story) -> Story:
    """The story after `base` rebased the tip onto origin's base and recorded it, and the run
    of the checks on the rebased tip wrote its `Checked`, with no items after it."""
    found, after = base.rebased(story.context)
    moved = cast("Here", found)
    base.recorded(moved, after)
    record = moved.written[-1]
    landing = record.landing
    assert landing is not None
    checked = replace(
        CHECKED, tip=after.tip, tree=after.tree, base=moved.world.base, items_after=()
    )
    record = replace(record, landing=replace(landing, checked=checked))
    context = dataclasses.replace(moved, record=record)
    return dataclasses.replace(
        story, context=context, rebased=(*story.rebased, after.tip)
    )


def moved_again(story: Story) -> Story:
    """The story after origin's base moved once more, by another docs commit, during the run
    on the rebased tip."""
    context = story.context
    onto = moved_base(story.git, context.worktree, "another ruling\n")
    now = world(base=onto, tip=story.rebased[-1], base_in_tip=False)
    now = seen(story.git, context.worktree, story.record, now)
    return dataclasses.replace(story, context=dataclasses.replace(context, world=now))


def proposal(story: Story) -> Proposal:
    """The new proposal after the last rebase and its run, judged as `propose` judges it,
    with git's merge of the tip he approved onto the base now, which `propose` asks."""
    context, tip = story.context, story.rebased[-1]
    now = world(
        base=context.world.base, tip=tip, tree=story.git.tree(context.worktree, tip)
    )
    now = seen(story.git, context.worktree, story.record, now)
    landing = story.record.landing
    assert landing is not None
    onto = propose_onto.approved(story.git, context.worktree, landing, now)
    made = propose.made(story.record, now, ())
    judged, read = proposal_carry.judged(story.record, now, made, onto=onto)
    return Proposal(
        record=story.record, world=now, proposed=judged, read=read, onto=onto
    )


def told(
    folder: Path, moves: int, *, hand: bool = False, keys: bool = False
) -> Proposal:
    """The proposal after `moves` moves of origin's base, each rebased and run."""
    story = rebased(approved(folder, hand=hand, keys=keys))
    for _ in range(moves - 1):
        story = rebased(moved_again(story))
    return proposal(story)
