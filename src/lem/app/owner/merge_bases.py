"""The base commit and tree each open task's merge reads, and whether a part names the task (a
feature, which the owner merges), read from the task itself and the tasks it names, whatever
their status (`app/tasks/parts.py`); and the task that holds the front of the merge line, read
from the records given (`model/landing/merge_front.py`)."""

import operator
import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.app.tasks import parts
from lem.model.landing import (
    destination,
    merge_approval_given,
    merge_front,
)
from lem.model.owner.looks import MergeBasis

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.sessions.here import Here
    from lem.model.landing.front_authority import Land
    from lem.records.base import Slug
    from lem.records.record import Record
    from lem.settings.team import Branch

type Head = tuple[str | None, str | None]
# A list of records the front was judged of, who lands as it was judged with, and the front it
# gave.
type Judged = tuple[tuple[Record, ...], Land, Slug | None]


@dataclass(frozen=True, kw_only=True, slots=True)
class Bases:
    """The branch settings in force, whether only the developer's own files make the merge the
    owner's (`own_land`), the last fetched commit and tree of each destination that open tasks
    need, and the tasks a part names."""

    settings: Branch | None = None
    own_land: bool = False
    refs: dict[str, Head] = field(default_factory=dict)
    features: frozenset[str] = frozenset()
    front: str | None = None

    @property
    def land(self) -> Land:
        """Who lands (`branch.land`) as the settings in force give it; None with no settings."""
        return None if self.settings is None else self.settings.land

    def for_task(self, record: Record) -> MergeBasis:
        """The recorded destination of this task, or the workspace default."""
        if self.settings is None:
            return MergeBasis()
        ref = destination.recorded(record.landing) or self.settings.base
        head, tree = self.refs.get(ref or "", (None, None))
        feature = record.task.slug in self.features
        return MergeBasis(
            base=head,
            tree=tree,
            land=self.settings.land,
            own_land=self.own_land,
            feature=feature,
            front=self.front,
        )


def gathered(
    here: Here,
    branch: Branch | None,
    records: tuple[Record, ...],
    *,
    own_land: bool = False,
    fetched: Mapping[str, str] | None = None,
) -> Bases:
    """Read each needed destination once for proposals, merge reviews and standing approvals,
    with the branch settings and `own_land` of `settings.load.Loaded`; `fetched`, origin's copy
    of a branch by its name as a read of this moment gave it, saves the read of that branch."""
    known = fetched or {}
    if branch is None:
        return Bases()
    refs = {
        destination.recorded(record.landing) or branch.base
        for record in records
        if needs_base(record)
    }
    state = here.where.state
    features = (
        record.task.slug
        for record in records
        if record.task.status == "open" and parts.named(state, record.task)
    )
    return Bases(
        settings=branch,
        own_land=own_land,
        refs={ref: read_base(here, ref, known.get(ref)) for ref in refs if ref},
        features=frozenset(features),
        front=FRONTS.of(records, branch.land),
    )


def needs_base(record: Record) -> bool:
    """An open task with a proposal, a merge review or an approval reads its destination: a
    first proposal with no read yet, or one whose read was lost, needs its base for the merge
    agent's read that is its session's step."""
    landing = record.landing
    return bool(
        record.task.status == "open"
        and landing
        and (landing.proposed or landing.reads or merge_approval_given.given(landing))
    )


def read_base(here: Here, ref: str, known: str | None = None) -> Head:
    """Origin's last fetched commit, read now unless `known` gives it, and its tree, read once
    for each commit."""
    checkout, git = here.where.checkout, here.ports.git
    head = known or git.remote_head(checkout, ref)
    if head is None:
        return None, None
    return head, TREES.of(here, head)


@dataclass
class Trees:
    """The tree of each commit read so far in this process: a commit names its tree for good,
    so a tree read once for a commit is the tree of every later read of that commit."""

    known: dict[str, str] = field(default_factory=dict)

    def of(self, here: Here, commit: str) -> str:
        """The tree of `commit`, read at its first need."""
        tree = self.known.get(commit)
        if tree is None:
            tree = here.ports.git.tree(here.where.checkout, commit)
            self.known[commit] = tree
        return tree


TREES = Trees()


@dataclass
class Fronts:
    """The front of the merge line (`merge_front.front`) of the last records each loop judged,
    kept while every record is the same object and who lands (`branch.land`) is the same: a
    record is frozen, and the board's reads of the records keep each one while its file's stamp
    stays (`survey.Parsed`), so the same objects are the same records, and the front is a
    function of the records and that setting alone, so that a `branch.land` changed to `owner`
    takes a task the merge agent cleared out of the line at the next look. The tuples are
    held, so no object of them is made again under the same identity."""

    judged: list[Judged] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def of(self, records: tuple[Record, ...], land: Land) -> Slug | None:
        """The front of `records` with who lands as `land`, judged again unless these records
        were judged with it."""
        with self.lock:
            judged = tuple(self.judged)
        kept = next((one for one in judged if judged_of(one, records, land)), None)
        if kept is not None:
            return kept[2]
        found = merge_front.front(records, land=land)
        with self.lock:
            older = self.judged[1 - FRONTS_KEPT :]
            self.judged = [*older, (records, land, found)]
        return found


def judged_of(judged: Judged, records: tuple[Record, ...], land: Land) -> bool:
    """Whether `judged` is the front of `records` with who lands as `land`."""
    held, landed, _ = judged
    return landed == land and same(held, records)


def same(kept: tuple[Record, ...], records: tuple[Record, ...]) -> bool:
    """Whether `records` are the very objects of `kept`, in the same order."""
    return len(kept) == len(records) and all(
        map(operator.is_, kept, records, strict=True)
    )


# How many judged lists the front keeps: one for each loop that reads it (the watch, the Inbox
# look, the merge duty), and one more, a guess.
FRONTS_KEPT = 4
FRONTS = Fronts()
