"""The base commit and tree each open task's merge reads, and whether a part names the task (a
feature, which the owner merges), read from the task itself and the tasks it names, whatever
their status (`app/tasks/parts.py`); and the task that holds the front of the merge line, read
from the records given (`model/landing/merge_front.py`), a release stop counted before any
command writes it."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.app.owner import releases
from lem.app.tasks import parts
from lem.model.landing import (
    destination,
    merge_approval_given,
    merge_front,
)
from lem.model.owner.looks import MergeBasis

if TYPE_CHECKING:
    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.settings.team import Branch

type Head = tuple[str | None, str | None]


@dataclass(frozen=True, kw_only=True, slots=True)
class Bases:
    """The branch settings in force, whether only the developer's own files make the merge the
    owner's (`own_land`), whether a merge of his gets the explainer page (`explainer`,
    `branch.explainer`), the last fetched commit and tree of each destination that open tasks
    need, and the tasks a part names."""

    settings: Branch | None = None
    own_land: bool = False
    explainer: bool = True
    refs: dict[str, Head] = field(default_factory=dict)
    features: frozenset[str] = frozenset()
    front: str | None = None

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
            explainer=self.explainer,
        )


def gathered(
    here: Here,
    branch: Branch | None,
    records: tuple[Record, ...],
    *,
    own_land: bool = False,
    explainer: bool = True,
) -> Bases:
    """Read each needed destination once for merge reviews and standing approvals, with the
    branch settings, `own_land` and `branch.explainer` of `settings.load.Loaded`."""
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
        explainer=explainer,
        refs={ref: read_base(here, ref) for ref in refs if ref},
        features=frozenset(features),
        front=merge_front.front(releases.with_stops(records)),
    )


def needs_base(record: Record) -> bool:
    """An open task with a merge review or an approval reads its destination."""
    landing = record.landing
    return bool(
        record.task.status == "open"
        and landing
        and (landing.reads or merge_approval_given.given(landing))
    )


def read_base(here: Here, ref: str) -> Head:
    """Origin's last fetched commit and its tree."""
    checkout, git = here.where.checkout, here.ports.git
    head = git.remote_head(checkout, ref)
    return head, git.tree(checkout, head) if head else None
