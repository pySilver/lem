"""What the `Forge` port gives back: the repository, a pull request as the forge reports it,
and the four outcomes of a merge call."""

from typing import Literal

from lem.model.landing.queue_evidence import Event
from lem.records.base import Frozen, Sha

type Mergeable = Literal["mergeable", "conflicting", "unknown"]
type MergeMethod = Literal["squash", "merge", "rebase"]


class Repo(Frozen, frozen=True, kw_only=True):
    """The repository on the forge: `OWNER/NAME` and its address."""

    name: str
    url: str


class Pull(Frozen, frozen=True, kw_only=True):
    """The forge's own head, destination, text, labels and merge state at each look, so edits by
    the owner stand. No record keeps `behind`. The base a merge went onto is the merge commit's
    first parent for a squash or merge, the parent before the first replayed commit for a
    rebase.
    """

    number: int
    url: str
    title: str
    body: str = ""
    state: Literal["open", "closed", "merged"]
    author: str | None = None
    head: Sha
    head_ref: str
    base: str
    mergeable: Mergeable = "unknown"
    queued: str | None = None
    dequeued: str | None = None
    queue_event: Event | None = None
    queue_entered: Event | None = None
    merge_commit: Sha | None = None
    merged_head: Sha | None = None
    base_parent: Sha | None = None
    draft: bool = False
    base_oid: Sha | None = None
    merge_status: str | None = None
    behind: bool = False
    labels: tuple[str, ...] = ()


class MergeText(Frozen, frozen=True, kw_only=True):
    """The merge commit's subject and body."""

    subject: str
    body: str


class MergeDone(Frozen, frozen=True, kw_only=True):
    """The forge merged: the merge commit, the head it merged, and the commit of the base it
    went onto (as `Pull.base_parent`)."""

    commit: Sha
    merged_head: Sha
    base_parent: Sha


class MergeTaken(Frozen, frozen=True, kw_only=True):
    """The forge took the call and has not merged yet: its own word for the wait."""

    queued: str


class MergeDenied(Frozen, frozen=True, kw_only=True):
    """The forge refused the call: a rule of the base branch, a head that moved, or a base the
    merge cannot take; its words as said."""

    kind: Literal["rule", "tip", "base"]
    said: str


class MergeBehind(Frozen, frozen=True, kw_only=True):
    """The forge refused the call because a rule of the base branch wants the head up to date
    with the base, and it is not; its words as said. Unlike `MergeDenied`, it waits for nobody:
    the task goes onto the new base and runs its checks (`phases.opened`), so the merge keeps
    no `Refused` for it, whose kinds the release before reads as a closed set."""

    said: str


type MergeOutcome = MergeDone | MergeTaken | MergeDenied | MergeBehind
